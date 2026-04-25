"""
Property-Based Test for Cancellation Increments Available Seats

**Validates: Requirements 5.2**

Property 9: Cancellation Increments Available Seats
For any valid booking cancellation, the flight's available_seats must increment by exactly 1.

This test uses Hypothesis to verify that cancellation operations correctly increment the 
available_seats counter across randomized inputs.
"""

from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine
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
def test_property_cancellation_increments_seats(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 9: Cancellation Increments Available Seats
    
    For any valid booking cancellation, the flight's available_seats must increment by exactly 1.
    
    This property verifies the core correctness of the cancellation system: that each
    successful cancellation increases the available seat count by exactly one seat.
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
        
        # Record available_seats before cancellation
        db.refresh(test_flight)
        seats_before_cancel = test_flight.available_seats
        
        # Verify precondition: booking exists
        assert booking is not None, "Precondition failed: booking must exist"
        assert db.query(Booking).filter(Booking.id == booking.id).first() is not None, \
            "Precondition failed: booking must be in database"
        
        # Cancel the booking
        booking_engine.cancel_booking(booking.id)
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        seats_after_cancel = test_flight.available_seats
        
        # Assert: available_seats increased by exactly 1
        assert seats_after_cancel == seats_before_cancel + 1, \
            "Cancellation must increment available_seats by exactly 1: " \
            "expected {}, got {}".format(seats_before_cancel + 1, seats_after_cancel)
        
        # Additional verification: booking was deleted
        deleted_booking = db.query(Booking).filter(Booking.id == booking.id).first()
        assert deleted_booking is None, "Booking should be deleted after cancellation"
        
    finally:
        db.close()


@given(st.integers(min_value=1, max_value=10))
@settings(max_examples=5, deadline=None)
def test_property_multiple_cancellations_increment_correctly(num_cancellations):
    """
    Feature: flight-ticket-booking-system, Property 9: Cancellation Increments Available Seats
    
    Extended Test: Multiple Cancellations
    
    For any sequence of N cancellations on a flight with N bookings,
    available_seats must be incremented by exactly N.
    
    This verifies that the increment property holds consistently across
    multiple cancellation operations.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with enough seats for all bookings
        total_seats = num_cancellations * 6
        test_flight = Flight(
            code='CANCEL01',
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=total_seats,
            available_seats=total_seats,
            price=5000.0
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
        
        # Record available_seats after bookings
        db.refresh(test_flight)
        seats_after_bookings = test_flight.available_seats
        
        # Cancel all bookings
        for booking in bookings:
            booking_engine.cancel_booking(booking.id)
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        seats_after_cancellations = test_flight.available_seats
        
        # Assert: available_seats increased by exactly num_cancellations
        assert seats_after_cancellations == seats_after_bookings + num_cancellations, \
            "After {} cancellations, available_seats must increment by exactly {}: " \
            "expected {}, got {}".format(
                num_cancellations, 
                num_cancellations, 
                seats_after_bookings + num_cancellations, 
                seats_after_cancellations
            )
        
        # Additional verification: all seats restored to original
        assert seats_after_cancellations == total_seats, \
            "After all cancellations, available_seats should equal total_seats: " \
            "expected {}, got {}".format(total_seats, seats_after_cancellations)
        
    finally:
        db.close()


@given(flight_data(), passenger_data())
@settings(max_examples=10, deadline=None)
def test_property_cancellation_increment_idempotent_check(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 9: Cancellation Increments Available Seats
    
    Extended Test: Single Increment Per Cancellation
    
    For any single cancellation operation, available_seats must be incremented by 
    exactly 1, not 0, not 2, but exactly 1.
    
    This test explicitly verifies the "exactly 1" constraint to catch bugs
    where increment might be off by one or doubled.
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
        
        # Record available_seats before cancellation
        db.refresh(test_flight)
        seats_before_cancel = test_flight.available_seats
        
        # Cancel the booking
        booking_engine.cancel_booking(booking.id)
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        seats_after_cancel = test_flight.available_seats
        
        # Calculate the actual increment
        actual_increment = seats_after_cancel - seats_before_cancel
        
        # Assert: increment is exactly 1 (not 0, not 2, not any other value)
        assert actual_increment == 1, \
            "Cancellation must increment available_seats by exactly 1, not {}: " \
            "before={}, after={}, increment={}".format(
                actual_increment,
                seats_before_cancel,
                seats_after_cancel,
                actual_increment
            )
        
        # Additional checks to catch edge cases
        assert seats_after_cancel <= test_flight.total_seats, \
            "available_seats must never exceed total_seats: " \
            "available={}, total={}".format(seats_after_cancel, test_flight.total_seats)
        
        assert seats_after_cancel > seats_before_cancel, \
            "available_seats must increase after cancellation: " \
            "before={}, after={}".format(seats_before_cancel, seats_after_cancel)
        
    finally:
        db.close()


@given(flight_data(), st.lists(passenger_data(), min_size=2, max_size=5))
@settings(max_examples=5, deadline=None)
def test_property_partial_cancellations_increment_correctly(flight_data_dict, passengers_list):
    """
    Feature: flight-ticket-booking-system, Property 9: Cancellation Increments Available Seats
    
    Extended Test: Partial Cancellations
    
    For any flight with N bookings, cancelling M bookings (where M < N) should
    increment available_seats by exactly M, while leaving N-M bookings intact.
    
    This verifies that cancellations work correctly in mixed scenarios.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Ensure flight has enough seats
        num_passengers = len(passengers_list)
        flight_data_dict['total_seats'] = max(flight_data_dict['total_seats'], num_passengers * 6)
        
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
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make bookings for all passengers
        bookings = []
        for passenger in passengers_list:
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=passenger['passenger_name'],
                passenger_email=passenger['passenger_email']
            )
            bookings.append(booking)
        
        # Record state after all bookings
        db.refresh(test_flight)
        seats_after_bookings = test_flight.available_seats
        
        # Cancel only the first half of bookings
        num_to_cancel = len(bookings) // 2
        if num_to_cancel == 0:
            num_to_cancel = 1  # Cancel at least one
        
        for i in range(num_to_cancel):
            booking_engine.cancel_booking(bookings[i].id)
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        seats_after_partial_cancellations = test_flight.available_seats
        
        # Assert: available_seats increased by exactly num_to_cancel
        assert seats_after_partial_cancellations == seats_after_bookings + num_to_cancel, \
            "After {} partial cancellations, available_seats must increment by exactly {}: " \
            "expected {}, got {}".format(
                num_to_cancel,
                num_to_cancel,
                seats_after_bookings + num_to_cancel,
                seats_after_partial_cancellations
            )
        
        # Verify remaining bookings still exist
        remaining_bookings = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        expected_remaining = len(bookings) - num_to_cancel
        
        assert remaining_bookings == expected_remaining, \
            "Expected {} remaining bookings, got {}".format(
                expected_remaining, remaining_bookings
            )
        
    finally:
        db.close()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_cancellation_increments_seats.py
        
    Or with pytest:
        pytest test_property_cancellation_increments_seats.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
