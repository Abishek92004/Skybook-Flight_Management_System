"""
Property-Based Test for Cancellation Atomicity

**Validates: Requirements 5.4**

Property 11: Cancellation Atomicity
For any cancellation attempt, either BOTH the booking record is deleted AND available_seats 
is incremented by 1, OR neither change occurs (all-or-nothing).

This test uses Hypothesis to verify the atomicity property across randomized inputs.
"""

from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine, BookingNotFoundException
from datetime import datetime, timedelta


# Custom Hypothesis strategies for generating test data
@st.composite
def flight_data(draw):
    """Generate valid flight data for testing."""
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate valid departure and arrival times
    departure = datetime(2024, 6, 1, 10, 0, 0) + timedelta(
        hours=draw(st.integers(min_value=0, max_value=100))
    )
    arrival = departure + timedelta(hours=draw(st.integers(min_value=1, max_value=10)))
    
    return {
        'code': draw(st.text(alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', min_size=5, max_size=6)),
        'origin': origin,
        'destination': destination,
        'departure_time': departure,
        'arrival_time': arrival,
        'total_seats': draw(st.integers(min_value=6, max_value=180)),
        'price': float(draw(st.integers(min_value=1000, max_value=20000)))
    }


@st.composite
def passenger_data(draw):
    """Generate valid passenger data for testing."""
    name = draw(st.text(alphabet=st.characters(whitelist_categories=('L', 'Nd', 'Zs')), min_size=1, max_size=50))
    # Generate a simple valid email
    username = draw(st.text(alphabet='abcdefghijklmnopqrstuvwxyz0123456789', min_size=3, max_size=10))
    domain = draw(st.sampled_from(['example.com', 'test.com', 'mail.com']))
    email = username + '@' + domain
    
    return {
        'passenger_name': name.strip() or 'Test User',
        'passenger_email': email
    }


@given(flight_data(), passenger_data())
@settings(max_examples=10, deadline=None)
def test_property_cancellation_atomicity_success(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 11: Cancellation Atomicity
    
    Test Case: Successful Cancellation
    
    For any valid cancellation of an existing booking,
    BOTH the booking record must be deleted AND available_seats must be incremented by 1.
    
    This verifies the positive case of atomicity: when cancellation succeeds,
    both operations complete together.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with the generated data
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=flight_data_dict['total_seats'],
            available_seats=flight_data_dict['total_seats'],
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine and book a seat first
        booking_engine = BookingEngine(db)
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        # Record state before cancellation
        db.refresh(test_flight)
        seats_before_cancel = test_flight.available_seats
        booking_count_before = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Verify booking exists
        assert db.query(Booking).filter(Booking.id == booking.id).first() is not None, \
            "Booking should exist before cancellation"
        
        # Cancel the booking
        booking_engine.cancel_booking(booking.id)
        
        # Verify atomicity: BOTH operations must have completed
        db.refresh(test_flight)
        seats_after_cancel = test_flight.available_seats
        booking_count_after = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Assert: Booking record was deleted
        deleted_booking = db.query(Booking).filter(Booking.id == booking.id).first()
        assert deleted_booking is None, \
            "Booking record should be deleted after cancellation"
        
        # Assert: Booking count decreased by 1
        assert booking_count_after == booking_count_before - 1, \
            "Booking count should decrease by 1: expected {}, got {}".format(
                booking_count_before - 1, booking_count_after
            )
        
        # Assert: Available seats was incremented by 1
        assert seats_after_cancel == seats_before_cancel + 1, \
            "Available seats should increment by 1: expected {}, got {}".format(
                seats_before_cancel + 1, seats_after_cancel
            )
        
    finally:
        db.close()


@given(st.integers(min_value=99999, max_value=999999))
@settings(max_examples=10, deadline=None)
def test_property_cancellation_atomicity_failure(nonexistent_booking_id):
    """
    Feature: flight-ticket-booking-system, Property 11: Cancellation Atomicity
    
    Test Case: Failed Cancellation (Non-existent Booking)
    
    For any cancellation attempt on a non-existent booking,
    NEITHER the booking records should change NOR available_seats should be modified.
    
    This verifies the negative case of atomicity: when cancellation fails,
    no partial changes occur.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with some bookings
        test_flight = Flight(
            code='CANCEL01',
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine and make a booking
        booking_engine = BookingEngine(db)
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name='Test Passenger',
            passenger_email='test@example.com'
        )
        
        # Record initial state
        db.refresh(test_flight)
        initial_available_seats = test_flight.available_seats
        initial_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Attempt to cancel a non-existent booking
        cancellation_failed = False
        try:
            booking_engine.cancel_booking(nonexistent_booking_id)
        except BookingNotFoundException:
            cancellation_failed = True
        
        # Assert: Cancellation should have failed
        assert cancellation_failed, \
            "Cancellation should have raised BookingNotFoundException for non-existent booking"
        
        # Verify atomicity: NEITHER operation should have completed
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        final_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Assert: No booking records were affected
        assert final_booking_count == initial_booking_count, \
            "Booking count should not change on failure: expected {}, got {}".format(
                initial_booking_count, final_booking_count
            )
        
        # Assert: Available seats was NOT changed
        assert final_available_seats == initial_available_seats, \
            "Available seats should not change on failure: expected {}, got {}".format(
                initial_available_seats, final_available_seats
            )
        
        # Assert: Original booking still exists
        original_booking = db.query(Booking).filter(Booking.id == booking.id).first()
        assert original_booking is not None, \
            "Original booking should still exist after failed cancellation attempt"
        
    finally:
        db.close()


@given(st.integers(min_value=2, max_value=10))
@settings(max_examples=5, deadline=None)
def test_property_cancellation_atomicity_multiple(num_cancellations):
    """
    Feature: flight-ticket-booking-system, Property 11: Cancellation Atomicity
    
    Test Case: Multiple Sequential Cancellations
    
    For any sequence of N cancellations on a flight with N bookings,
    all cancellations should succeed and the final state should be:
    - N booking records deleted
    - available_seats incremented by N
    
    This verifies that atomicity is maintained across multiple cancellation operations.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with enough seats
        total_seats = num_cancellations * 6
        test_flight = Flight(
            code='MULTI01',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 1, 14, 0, 0),
            arrival_time=datetime(2024, 6, 1, 17, 0, 0),
            total_seats=total_seats,
            available_seats=total_seats,
            price=6000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make num_cancellations bookings
        bookings = []
        for i in range(num_cancellations):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name='Passenger {}'.format(i+1),
                passenger_email='passenger{}@example.com'.format(i+1)
            )
            bookings.append(booking)
        
        # Record state after all bookings
        db.refresh(test_flight)
        seats_after_bookings = test_flight.available_seats
        expected_seats_after_bookings = total_seats - num_cancellations
        
        assert seats_after_bookings == expected_seats_after_bookings, \
            "After {} bookings, expected {} seats, got {}".format(
                num_cancellations, expected_seats_after_bookings, seats_after_bookings
            )
        
        # Cancel all bookings
        for booking in bookings:
            booking_engine.cancel_booking(booking.id)
        
        # Verify final state
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        final_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Assert: All bookings were deleted
        assert final_booking_count == 0, \
            "Expected 0 bookings after all cancellations, got {}".format(final_booking_count)
        
        # Assert: Available seats restored to original value
        assert final_available_seats == total_seats, \
            "Expected {} available seats after all cancellations, got {}".format(
                total_seats, final_available_seats
            )
        
        # Assert: Each individual booking was deleted
        for booking in bookings:
            db_booking = db.query(Booking).filter(Booking.id == booking.id).first()
            assert db_booking is None, \
                "Booking {} should be deleted".format(booking.id)
        
    finally:
        db.close()


@given(flight_data(), passenger_data())
@settings(max_examples=10, deadline=None)
def test_property_cancellation_atomicity_idempotency(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 11: Cancellation Atomicity
    
    Test Case: Cancellation Idempotency
    
    For any booking, attempting to cancel it twice should:
    - First cancellation: succeed and restore seat
    - Second cancellation: fail with BookingNotFoundException
    - No additional seat restoration on second attempt
    
    This verifies that cancellation is not accidentally applied multiple times.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=flight_data_dict['total_seats'],
            available_seats=flight_data_dict['total_seats'],
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine and book a seat
        booking_engine = BookingEngine(db)
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        original_seats = test_flight.available_seats
        
        # First cancellation - should succeed
        booking_engine.cancel_booking(booking.id)
        
        db.refresh(test_flight)
        seats_after_first_cancel = test_flight.available_seats
        
        # Assert: First cancellation incremented seats by 1
        assert seats_after_first_cancel == original_seats + 1, \
            "First cancellation should increment seats by 1"
        
        # Second cancellation - should fail
        second_cancel_failed = False
        try:
            booking_engine.cancel_booking(booking.id)
        except BookingNotFoundException:
            second_cancel_failed = True
        
        # Assert: Second cancellation should have failed
        assert second_cancel_failed, \
            "Second cancellation should raise BookingNotFoundException"
        
        # Verify seats were not incremented again
        db.refresh(test_flight)
        seats_after_second_cancel = test_flight.available_seats
        
        # Assert: Seats should not change on second cancellation attempt
        assert seats_after_second_cancel == seats_after_first_cancel, \
            "Seats should not change on failed second cancellation: expected {}, got {}".format(
                seats_after_first_cancel, seats_after_second_cancel
            )
        
    finally:
        db.close()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_cancellation_atomicity.py
        
    Or with pytest:
        pytest test_cancellation_atomicity.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
