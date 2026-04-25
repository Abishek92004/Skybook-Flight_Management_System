"""
Property-Based Test for Booking Decrements Available Seats

**Validates: Requirements 4.3**

Property 5: Booking Decrements Available Seats
For any flight with available_seats > 0, successfully booking a seat must decrement 
available_seats by exactly 1.

This test uses Hypothesis to verify that booking operations correctly decrement the 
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
def test_property_booking_decrements_seats(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 5: Booking Decrements Available Seats
    
    For any flight with available_seats > 0, successfully booking a seat must 
    decrement available_seats by exactly 1.
    
    This property verifies the core correctness of the booking system: that each
    successful booking reduces the available seat count by exactly one seat.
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
        
        # Record initial available_seats
        initial_available_seats = test_flight.available_seats
        
        # Verify precondition: available_seats > 0
        assert initial_available_seats > 0, \
            "Precondition failed: flight must have available_seats > 0"
        
        # Create booking engine and book a seat
        booking_engine = BookingEngine(db)
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        # Assert: available_seats decreased by exactly 1
        assert final_available_seats == initial_available_seats - 1, \
            "Booking must decrement available_seats by exactly 1: " \
            "expected {}, got {}".format(initial_available_seats - 1, final_available_seats)
        
        # Additional verification: booking was successful
        assert booking is not None, "Booking should be created"
        assert booking.flight_id == test_flight.id, "Booking should reference correct flight"
        
    finally:
        db.close()


@given(st.integers(min_value=1, max_value=10))
@settings(max_examples=5, deadline=None)
def test_property_multiple_bookings_decrement_correctly(num_bookings):
    """
    Feature: flight-ticket-booking-system, Property 5: Booking Decrements Available Seats
    
    Extended Test: Multiple Bookings
    
    For any sequence of N bookings on a flight with sufficient seats,
    available_seats must be decremented by exactly N.
    
    This verifies that the decrement property holds consistently across
    multiple booking operations.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with enough seats for all bookings
        total_seats = num_bookings * 6
        test_flight = Flight(
            code='MULTI01',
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
        
        # Record initial available_seats
        initial_available_seats = test_flight.available_seats
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make num_bookings bookings
        for i in range(num_bookings):
            booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name='Passenger {}'.format(i+1),
                passenger_email='passenger{}@example.com'.format(i+1)
            )
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        # Assert: available_seats decreased by exactly num_bookings
        assert final_available_seats == initial_available_seats - num_bookings, \
            "After {} bookings, available_seats must decrement by exactly {}: " \
            "expected {}, got {}".format(
                num_bookings, 
                num_bookings, 
                initial_available_seats - num_bookings, 
                final_available_seats
            )
        
    finally:
        db.close()


@given(flight_data(), passenger_data())
@settings(max_examples=10, deadline=None)
def test_property_booking_decrement_idempotent_check(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 5: Booking Decrements Available Seats
    
    Extended Test: Single Decrement Per Booking
    
    For any single booking operation, available_seats must be decremented by 
    exactly 1, not 0, not 2, but exactly 1.
    
    This test explicitly verifies the "exactly 1" constraint to catch bugs
    where decrement might be off by one or doubled.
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
        
        # Record initial available_seats
        initial_available_seats = test_flight.available_seats
        
        # Create booking engine and book a seat
        booking_engine = BookingEngine(db)
        booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        # Refresh flight to get updated available_seats
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        # Calculate the actual decrement
        actual_decrement = initial_available_seats - final_available_seats
        
        # Assert: decrement is exactly 1 (not 0, not 2, not any other value)
        assert actual_decrement == 1, \
            "Booking must decrement available_seats by exactly 1, not {}: " \
            "initial={}, final={}, decrement={}".format(
                actual_decrement,
                initial_available_seats,
                final_available_seats,
                actual_decrement
            )
        
        # Additional checks to catch edge cases
        assert final_available_seats >= 0, \
            "available_seats must never be negative: got {}".format(final_available_seats)
        
        assert final_available_seats < initial_available_seats, \
            "available_seats must decrease after booking: " \
            "initial={}, final={}".format(initial_available_seats, final_available_seats)
        
    finally:
        db.close()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_booking_decrements_seats.py
        
    Or with pytest:
        pytest test_property_booking_decrements_seats.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
