"""
Property-Based Test for Booking Atomicity

**Validates: Requirements 4.7**

Property 8: Booking Atomicity
For any booking attempt, either BOTH the booking record is created AND available_seats 
is decremented by 1, OR neither change occurs (all-or-nothing).

This test uses Hypothesis to verify the atomicity property across randomized inputs.
"""

from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine, FlightFullException, FlightNotFoundException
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
def test_property_booking_atomicity_success(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 8: Booking Atomicity
    
    Test Case: Successful Booking
    
    For any valid booking attempt on a flight with available seats,
    BOTH the booking record must be created AND available_seats must be decremented by 1.
    
    This verifies the positive case of atomicity: when booking succeeds,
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
        
        # Record initial state
        initial_available_seats = test_flight.available_seats
        initial_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Create booking engine and book a seat
        booking_engine = BookingEngine(db)
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        # Verify atomicity: BOTH operations must have completed
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        final_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Assert: Booking record was created
        assert final_booking_count == initial_booking_count + 1, \
            "Booking record not created: expected {}, got {}".format(initial_booking_count + 1, final_booking_count)
        
        # Assert: Available seats was decremented by 1
        assert final_available_seats == initial_available_seats - 1, \
            "Available seats not decremented: expected {}, got {}".format(initial_available_seats - 1, final_available_seats)
        
        # Assert: The booking exists in the database
        created_booking = db.query(Booking).filter(Booking.id == booking.id).first()
        assert created_booking is not None, "Booking does not exist in database"
        
        # Assert: Booking has correct data
        assert created_booking.flight_id == test_flight.id
        assert created_booking.passenger_name == passenger_data_dict['passenger_name']
        assert created_booking.passenger_email == passenger_data_dict['passenger_email']
        assert created_booking.seat_number is not None
        
    finally:
        db.close()


@given(flight_data(), passenger_data())
@settings(max_examples=10, deadline=None)
def test_property_booking_atomicity_failure(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 8: Booking Atomicity
    
    Test Case: Failed Booking (Fully Booked Flight)
    
    For any booking attempt on a fully booked flight,
    NEITHER the booking record should be created NOR available_seats should be decremented.
    
    This verifies the negative case of atomicity: when booking fails,
    no partial changes occur.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with NO available seats
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=flight_data_dict['total_seats'],
            available_seats=0,
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Record initial state
        initial_available_seats = test_flight.available_seats
        initial_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Create booking engine and attempt to book a seat
        booking_engine = BookingEngine(db)
        
        booking_failed = False
        try:
            booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=passenger_data_dict['passenger_name'],
                passenger_email=passenger_data_dict['passenger_email']
            )
        except FlightFullException:
            booking_failed = True
        
        # Assert: Booking should have failed
        assert booking_failed, "Booking should have raised FlightFullException for fully booked flight"
        
        # Verify atomicity: NEITHER operation should have completed
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        final_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Assert: No booking record was created
        assert final_booking_count == initial_booking_count, \
            "Booking record should not be created on failure: expected {}, got {}".format(initial_booking_count, final_booking_count)
        
        # Assert: Available seats was NOT changed
        assert final_available_seats == initial_available_seats, \
            "Available seats should not change on failure: expected {}, got {}".format(initial_available_seats, final_available_seats)
        
    finally:
        db.close()


@given(st.integers(min_value=1, max_value=10))
@settings(max_examples=5, deadline=None)
def test_property_booking_atomicity_concurrent_simulation(num_bookings):
    """
    Feature: flight-ticket-booking-system, Property 8: Booking Atomicity
    
    Test Case: Multiple Sequential Bookings
    
    For any sequence of N bookings on a flight with N available seats,
    all bookings should succeed and the final state should be:
    - N booking records created
    - available_seats decremented by N
    
    This simulates concurrent bookings (though executed sequentially in test)
    and verifies that atomicity is maintained across multiple operations.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with exactly num_bookings seats
        total_seats = num_bookings * 6
        test_flight = Flight(
            code='ATOMIC01',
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
        
        # Record initial state
        initial_available_seats = test_flight.available_seats
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make num_bookings bookings
        bookings = []
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name='Passenger {}'.format(i+1),
                passenger_email='passenger{}@example.com'.format(i+1)
            )
            bookings.append(booking)
        
        # Verify final state
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        final_booking_count = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        
        # Assert: Exactly num_bookings records created
        assert final_booking_count == num_bookings, \
            "Expected {} bookings, got {}".format(num_bookings, final_booking_count)
        
        # Assert: Available seats decremented by exactly num_bookings
        assert final_available_seats == initial_available_seats - num_bookings, \
            "Expected {} available seats, got {}".format(initial_available_seats - num_bookings, final_available_seats)
        
        # Assert: All bookings exist in database
        for booking in bookings:
            db_booking = db.query(Booking).filter(Booking.id == booking.id).first()
            assert db_booking is not None, "Booking {} not found in database".format(booking.id)
        
    finally:
        db.close()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_booking_atomicity.py
        
    Or with pytest:
        pytest test_booking_atomicity.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
