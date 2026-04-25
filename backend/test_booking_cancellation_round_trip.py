# -*- coding: utf-8 -*-
"""
Property-Based Test for Booking-Cancellation Round Trip

**Validates: Requirements 22.11**

Property 12: Booking-Cancellation Round Trip
For any flight, booking a seat then immediately cancelling that booking must restore 
available_seats to its original value.

This test uses Hypothesis to verify the round-trip property across randomized inputs.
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
def test_property_booking_cancellation_round_trip(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 12: Booking-Cancellation Round Trip
    
    Test Case: Single Booking and Cancellation
    
    For any flight, booking a seat then immediately cancelling that booking
    must restore available_seats to its original value.
    
    This verifies the round-trip property: book → cancel → original state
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
        
        # Record original state
        original_available_seats = test_flight.available_seats
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Book a seat
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        # Verify booking decreased available seats
        db.refresh(test_flight)
        seats_after_booking = test_flight.available_seats
        assert seats_after_booking == original_available_seats - 1, \
            "Booking should decrement available_seats by 1: expected {}, got {}".format(
                original_available_seats - 1, seats_after_booking
            )
        
        # Cancel the booking
        booking_engine.cancel_booking(booking.id)
        
        # Verify round-trip property: available_seats restored to original value
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        assert final_available_seats == original_available_seats, \
            "Round-trip property violated: booking then cancelling should restore available_seats. " \
            "Expected {}, got {}".format(original_available_seats, final_available_seats)
        
        # Verify booking no longer exists
        deleted_booking = db.query(Booking).filter(Booking.id == booking.id).first()
        assert deleted_booking is None, \
            "Booking should be deleted after cancellation"
        
    finally:
        db.close()


@given(flight_data(), st.lists(passenger_data(), min_size=2, max_size=10))
@settings(max_examples=5, deadline=None)
def test_property_booking_cancellation_round_trip_multiple(flight_data_dict, passengers_list):
    """
    Feature: flight-ticket-booking-system, Property 12: Booking-Cancellation Round Trip
    
    Test Case: Multiple Bookings and Cancellations
    
    For any flight, making N bookings then cancelling all N bookings
    must restore available_seats to its original value.
    
    This verifies the round-trip property holds for multiple operations:
    book N times → cancel N times → original state
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Ensure flight has enough seats for all passengers
        num_passengers = len(passengers_list)
        total_seats = max(flight_data_dict['total_seats'], num_passengers * 6)
        
        # Create a test flight
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=total_seats,
            available_seats=total_seats,
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Record original state
        original_available_seats = test_flight.available_seats
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make multiple bookings
        bookings = []
        for passenger in passengers_list:
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=passenger['passenger_name'],
                passenger_email=passenger['passenger_email']
            )
            bookings.append(booking)
        
        # Verify all bookings decreased available seats
        db.refresh(test_flight)
        seats_after_bookings = test_flight.available_seats
        expected_seats_after_bookings = original_available_seats - num_passengers
        
        assert seats_after_bookings == expected_seats_after_bookings, \
            "After {} bookings, expected {} available seats, got {}".format(
                num_passengers, expected_seats_after_bookings, seats_after_bookings
            )
        
        # Cancel all bookings
        for booking in bookings:
            booking_engine.cancel_booking(booking.id)
        
        # Verify round-trip property: available_seats restored to original value
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        assert final_available_seats == original_available_seats, \
            "Round-trip property violated: {} bookings then {} cancellations should restore available_seats. " \
            "Expected {}, got {}".format(
                num_passengers, num_passengers, original_available_seats, final_available_seats
            )
        
        # Verify all bookings were deleted
        remaining_bookings = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        assert remaining_bookings == 0, \
            "All bookings should be deleted after cancellation, found {}".format(remaining_bookings)
        
    finally:
        db.close()


@given(flight_data(), st.lists(passenger_data(), min_size=3, max_size=8))
@settings(max_examples=5, deadline=None)
def test_property_booking_cancellation_round_trip_partial(flight_data_dict, passengers_list):
    """
    Feature: flight-ticket-booking-system, Property 12: Booking-Cancellation Round Trip
    
    Test Case: Partial Cancellations
    
    For any flight, making N bookings then cancelling M bookings (where M < N)
    should result in available_seats = original - (N - M).
    
    This verifies the round-trip property holds for partial cancellations:
    book N times → cancel M times → original - (N - M) seats
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Ensure flight has enough seats for all passengers
        num_passengers = len(passengers_list)
        total_seats = max(flight_data_dict['total_seats'], num_passengers * 6)
        
        # Create a test flight
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=total_seats,
            available_seats=total_seats,
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Record original state
        original_available_seats = test_flight.available_seats
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make multiple bookings
        bookings = []
        for passenger in passengers_list:
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=passenger['passenger_name'],
                passenger_email=passenger['passenger_email']
            )
            bookings.append(booking)
        
        # Cancel only half of the bookings (rounded down)
        num_to_cancel = num_passengers // 2
        for i in range(num_to_cancel):
            booking_engine.cancel_booking(bookings[i].id)
        
        # Verify partial round-trip property
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        # Expected: original - (total_bookings - cancelled_bookings)
        expected_seats = original_available_seats - (num_passengers - num_to_cancel)
        
        assert final_available_seats == expected_seats, \
            "Partial round-trip property violated: {} bookings then {} cancellations. " \
            "Expected {} available seats, got {}".format(
                num_passengers, num_to_cancel, expected_seats, final_available_seats
            )
        
        # Verify correct number of bookings remain
        remaining_bookings = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        expected_remaining = num_passengers - num_to_cancel
        
        assert remaining_bookings == expected_remaining, \
            "Expected {} remaining bookings, found {}".format(expected_remaining, remaining_bookings)
        
    finally:
        db.close()


@given(flight_data(), passenger_data())
@settings(max_examples=100, deadline=None)
def test_property_booking_cancellation_round_trip_with_existing_bookings(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 12: Booking-Cancellation Round Trip
    
    Test Case: Round Trip with Pre-existing Bookings
    
    For any flight with existing bookings, adding a new booking then cancelling it
    should restore available_seats to the value before the new booking.
    
    This verifies the round-trip property holds even when the flight already has bookings.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Ensure flight has enough seats
        total_seats = max(flight_data_dict['total_seats'], 12)
        
        # Create a test flight
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=total_seats,
            available_seats=total_seats,
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Create some pre-existing bookings
        existing_bookings = []
        for i in range(3):
            existing_booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name='Existing Passenger {}'.format(i+1),
                passenger_email='existing{}@example.com'.format(i+1)
            )
            existing_bookings.append(existing_booking)
        
        # Record state after existing bookings
        db.refresh(test_flight)
        seats_before_new_booking = test_flight.available_seats
        
        # Make a new booking
        new_booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email']
        )
        
        # Verify new booking decreased available seats
        db.refresh(test_flight)
        seats_after_new_booking = test_flight.available_seats
        assert seats_after_new_booking == seats_before_new_booking - 1, \
            "New booking should decrement available_seats by 1"
        
        # Cancel only the new booking
        booking_engine.cancel_booking(new_booking.id)
        
        # Verify round-trip property: available_seats restored to value before new booking
        db.refresh(test_flight)
        final_available_seats = test_flight.available_seats
        
        assert final_available_seats == seats_before_new_booking, \
            "Round-trip property violated with existing bookings: " \
            "booking then cancelling should restore available_seats. " \
            "Expected {}, got {}".format(seats_before_new_booking, final_available_seats)
        
        # Verify existing bookings are still there
        remaining_bookings = db.query(Booking).filter(
            Booking.flight_id == test_flight.id
        ).count()
        assert remaining_bookings == 3, \
            "Existing bookings should remain, expected 3, found {}".format(remaining_bookings)
        
        # Verify the new booking was deleted
        deleted_booking = db.query(Booking).filter(Booking.id == new_booking.id).first()
        assert deleted_booking is None, \
            "New booking should be deleted after cancellation"
        
    finally:
        db.close()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_booking_cancellation_round_trip.py
        
    Or with pytest:
        pytest test_booking_cancellation_round_trip.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
