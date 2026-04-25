"""
Property-Based Test for Sequential Seat Assignment

**Validates: Requirements 4.4**

Property 6: Sequential Seat Assignment
For any sequence of N bookings on a flight, the assigned seat numbers must follow 
the order: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, 2C, 2D, 2E, 2F, 3A, ... (row-major order 
with columns A-F).

This test uses Hypothesis to verify that seat assignment follows the correct sequential 
order across various numbers of bookings.
"""

from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine
from datetime import datetime


@given(st.integers(min_value=1, max_value=30))
@settings(max_examples=10, deadline=None)
def test_property_sequential_seat_assignment(num_bookings):
    """
    Feature: flight-ticket-booking-system, Property 6: Sequential Seat Assignment
    
    For any sequence of N bookings on a flight, the assigned seat numbers must 
    follow the order: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, 2C, 2D, 2E, 2F, 3A, ...
    
    This property verifies that the booking system assigns seats in the correct
    sequential row-major order with 6 columns (A-F) per row.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with enough seats for all bookings
        total_seats = max(num_bookings * 2, 30)  # Ensure enough seats
        test_flight = Flight(
            code='SEQ001',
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
        
        # Generate expected seat sequence
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        expected_seats = []
        for i in range(num_bookings):
            row = (i // 6) + 1
            col = columns[i % 6]
            expected_seats.append(f"{row}{col}")
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make bookings and collect assigned seat numbers
        actual_seats = []
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            actual_seats.append(booking.seat_number)
        
        # Assert: seats are assigned in sequential order
        assert actual_seats == expected_seats, \
            f"Seats must be assigned in sequential order.\n" \
            f"Expected: {expected_seats}\n" \
            f"Actual:   {actual_seats}\n" \
            f"Number of bookings: {num_bookings}"
        
        # Additional verification: all seats are unique
        assert len(actual_seats) == len(set(actual_seats)), \
            f"All assigned seats must be unique: {actual_seats}"
        
    finally:
        db.close()


@given(st.integers(min_value=1, max_value=5))
@settings(max_examples=5, deadline=None)
def test_property_sequential_seat_assignment_with_gaps(num_initial_bookings):
    """
    Feature: flight-ticket-booking-system, Property 6: Sequential Seat Assignment
    
    Extended Test: Sequential Assignment After Cancellations
    
    When bookings are cancelled, the next booking should fill the first available
    seat in the sequence, not necessarily the last cancelled seat.
    
    This verifies that the sequential assignment algorithm correctly handles gaps
    in the booking sequence.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code='GAP001',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make initial bookings
        bookings = []
        for i in range(num_initial_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            bookings.append(booking)
        
        # Cancel the first booking (creates a gap at the beginning)
        if num_initial_bookings > 0:
            first_booking_id = bookings[0].id
            first_seat = bookings[0].seat_number
            booking_engine.cancel_booking(first_booking_id)
            
            # Make a new booking - it should fill the gap
            new_booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name='New Passenger',
                passenger_email='new@example.com'
            )
            
            # Assert: new booking fills the first available seat (the gap)
            assert new_booking.seat_number == first_seat, \
                f"New booking should fill the first gap in sequence.\n" \
                f"Expected: {first_seat}\n" \
                f"Actual:   {new_booking.seat_number}"
        
    finally:
        db.close()


@given(st.integers(min_value=6, max_value=18))
@settings(max_examples=5, deadline=None)
def test_property_sequential_seat_assignment_row_transitions(num_bookings):
    """
    Feature: flight-ticket-booking-system, Property 6: Sequential Seat Assignment
    
    Extended Test: Row Transitions
    
    Verify that seat assignment correctly transitions from one row to the next
    after filling all 6 columns (A-F) in a row.
    
    This test specifically checks the row boundary transitions to ensure the
    algorithm correctly moves from row N column F to row N+1 column A.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code='ROW001',
            origin='Mumbai',
            destination='Hyderabad',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make bookings
        actual_seats = []
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            actual_seats.append(booking.seat_number)
        
        # Verify row transitions
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        for i, seat in enumerate(actual_seats):
            expected_row = (i // 6) + 1
            expected_col = columns[i % 6]
            expected_seat = f"{expected_row}{expected_col}"
            
            assert seat == expected_seat, \
                f"Seat at position {i} should be {expected_seat}, got {seat}"
            
            # Check row transitions specifically
            if i > 0 and i % 6 == 0:
                # This is the first seat of a new row
                prev_seat = actual_seats[i-1]
                prev_row = int(prev_seat[:-1])
                curr_row = int(seat[:-1])
                
                assert curr_row == prev_row + 1, \
                    f"Row transition failed: {prev_seat} -> {seat}. " \
                    f"Expected row {prev_row + 1}, got row {curr_row}"
                
                assert seat[-1] == 'A', \
                    f"First seat of new row should be column A, got {seat}"
        
    finally:
        db.close()


@given(st.integers(min_value=1, max_value=6))
@settings(max_examples=5, deadline=None)
def test_property_sequential_seat_assignment_first_row(num_bookings):
    """
    Feature: flight-ticket-booking-system, Property 6: Sequential Seat Assignment
    
    Extended Test: First Row Assignment
    
    Verify that the first N bookings (where N <= 6) are assigned to seats
    1A, 1B, 1C, 1D, 1E, 1F in that exact order.
    
    This test focuses on the first row to ensure the algorithm starts correctly.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code='FIRST1',
            origin='Kolkata',
            destination='Chennai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Expected first row seats
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        expected_seats = [f"1{col}" for col in columns[:num_bookings]]
        
        # Make bookings
        actual_seats = []
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            actual_seats.append(booking.seat_number)
        
        # Assert: first row seats are assigned in order
        assert actual_seats == expected_seats, \
            f"First {num_bookings} seats must be {expected_seats}, got {actual_seats}"
        
        # Verify all seats are in row 1
        for seat in actual_seats:
            assert seat.startswith('1'), \
                f"All seats should be in row 1, got {seat}"
        
    finally:
        db.close()


@given(st.integers(min_value=7, max_value=12))
@settings(max_examples=5, deadline=None)
def test_property_sequential_seat_assignment_second_row(num_bookings):
    """
    Feature: flight-ticket-booking-system, Property 6: Sequential Seat Assignment
    
    Extended Test: Second Row Assignment
    
    Verify that after filling the first row (1A-1F), bookings continue to the
    second row (2A, 2B, 2C, ...) in the correct order.
    
    This test ensures the algorithm correctly transitions to the second row.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code='SCND01',
            origin='Bengaluru',
            destination='Kolkata',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Make bookings
        actual_seats = []
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            actual_seats.append(booking.seat_number)
        
        # Verify first 6 seats are in row 1
        first_row_seats = actual_seats[:6]
        expected_first_row = ['1A', '1B', '1C', '1D', '1E', '1F']
        assert first_row_seats == expected_first_row, \
            f"First row should be {expected_first_row}, got {first_row_seats}"
        
        # Verify remaining seats are in row 2
        second_row_seats = actual_seats[6:]
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        expected_second_row = [f"2{col}" for col in columns[:len(second_row_seats)]]
        assert second_row_seats == expected_second_row, \
            f"Second row should be {expected_second_row}, got {second_row_seats}"
        
    finally:
        db.close()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_sequential_seat_assignment.py
        
    Or with pytest:
        pytest test_property_sequential_seat_assignment.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
