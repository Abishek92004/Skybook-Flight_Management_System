"""
Property-Based Test for Seat Map Accuracy

**Validates: Requirements 7.2**

Property 14: Seat Map Accuracy
For any flight, the seat map returned by GET /flights/{id}/seats must accurately 
reflect which seats are booked (present in bookings table) and which are available 
(not in bookings table).

This test uses Hypothesis to verify that the seat map endpoint correctly reports 
booked vs available seats across randomized booking scenarios.
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from hypothesis import given, strategies as st, settings, HealthCheck
from app.models import Base, Flight, Booking
from app.main import app
from app.database import get_db
from app.booking_engine import BookingEngine


# Custom Hypothesis strategies for generating test data

@st.composite
def flight_with_bookings_strategy(draw):
    """
    Generate a flight with a random number of bookings.
    
    Returns a tuple of (flight_data, num_bookings) where num_bookings
    is guaranteed to be <= total_seats.
    """
    # Generate total seats (must be multiple of 6 for clean seat layout)
    total_seats = draw(st.integers(min_value=6, max_value=60))
    
    # Generate number of bookings (0 to total_seats)
    num_bookings = draw(st.integers(min_value=0, max_value=total_seats))
    
    flight_data = {
        'code': draw(st.text(alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', min_size=5, max_size=6)),
        'origin': draw(st.sampled_from(['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata'])),
        'destination': draw(st.sampled_from(['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata'])),
        'departure_time': datetime(2024, 6, 1, 10, 0, 0),
        'arrival_time': datetime(2024, 6, 1, 12, 0, 0),
        'total_seats': total_seats,
        'price': 5000.0
    }
    
    # Ensure origin != destination
    while flight_data['origin'] == flight_data['destination']:
        flight_data['destination'] = draw(st.sampled_from(['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']))
    
    return (flight_data, num_bookings)


@given(flight_with_bookings_strategy())
@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_seat_map_accuracy(flight_and_bookings):
    """
    Feature: flight-ticket-booking-system, Property 14: Seat Map Accuracy
    
    For any flight, the seat map returned by GET /flights/{id}/seats must 
    accurately reflect which seats are booked (present in bookings table) 
    and which are available (not in bookings table).
    
    This property verifies that:
    1. All seats in booked_seats array correspond to actual bookings in the database
    2. No booked seat appears as available
    3. The count of booked seats matches the number of bookings
    4. available_seats + len(booked_seats) == total_seats
    """
    flight_data, num_bookings = flight_and_bookings
    
    # Create in-memory test database for this example
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    # Override the get_db dependency
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    
    try:
        # Create flight
        flight = Flight(
            code=flight_data['code'],
            origin=flight_data['origin'],
            destination=flight_data['destination'],
            departure_time=flight_data['departure_time'],
            arrival_time=flight_data['arrival_time'],
            total_seats=flight_data['total_seats'],
            available_seats=flight_data['total_seats'],
            price=flight_data['price']
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        
        # Make bookings using BookingEngine
        booking_engine = BookingEngine(db)
        actual_booked_seats = []
        
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            actual_booked_seats.append(booking.seat_number)
        
        # Get seat map from API
        response = client.get(f"/flights/{flight.id}/seats")
        assert response.status_code == 200
        
        seat_map = response.json()
        
        # Verify seat map structure
        assert 'flight_id' in seat_map
        assert 'total_seats' in seat_map
        assert 'available_seats' in seat_map
        assert 'rows' in seat_map
        assert 'columns' in seat_map
        assert 'booked_seats' in seat_map
        
        # Property 1: All seats in booked_seats array must match actual bookings
        reported_booked_seats = set(seat_map['booked_seats'])
        expected_booked_seats = set(actual_booked_seats)
        
        assert reported_booked_seats == expected_booked_seats, \
            f"Seat map booked_seats must match actual bookings.\n" \
            f"Expected: {sorted(expected_booked_seats)}\n" \
            f"Reported: {sorted(reported_booked_seats)}\n" \
            f"Missing: {expected_booked_seats - reported_booked_seats}\n" \
            f"Extra: {reported_booked_seats - expected_booked_seats}"
        
        # Property 2: Count of booked seats must match number of bookings
        assert len(seat_map['booked_seats']) == num_bookings, \
            f"Number of booked seats must equal number of bookings: " \
            f"expected {num_bookings}, got {len(seat_map['booked_seats'])}"
        
        # Property 3: available_seats + booked_seats count must equal total_seats
        assert seat_map['available_seats'] + len(seat_map['booked_seats']) == seat_map['total_seats'], \
            f"available_seats + booked_seats must equal total_seats: " \
            f"{seat_map['available_seats']} + {len(seat_map['booked_seats'])} != {seat_map['total_seats']}"
        
        # Property 4: All booked seats must be valid seat numbers
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        max_row = (seat_map['total_seats'] + 5) // 6  # Ceiling division
        
        for seat in seat_map['booked_seats']:
            # Validate seat format: {row}{column}
            assert len(seat) >= 2, f"Invalid seat format: {seat}"
            
            row_str = seat[:-1]
            col = seat[-1]
            
            assert row_str.isdigit(), f"Invalid row in seat: {seat}"
            row = int(row_str)
            
            assert 1 <= row <= max_row, \
                f"Seat row {row} out of range [1, {max_row}] for seat {seat}"
            
            assert col in columns, \
                f"Seat column {col} not in valid columns {columns} for seat {seat}"
        
        # Property 5: No duplicate seats in booked_seats
        assert len(seat_map['booked_seats']) == len(set(seat_map['booked_seats'])), \
            f"Booked seats must be unique, found duplicates: {seat_map['booked_seats']}"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.integers(min_value=6, max_value=30))
@settings(max_examples=3, deadline=None)
def test_property_seat_map_accuracy_empty_flight(total_seats):
    """
    Feature: flight-ticket-booking-system, Property 14: Seat Map Accuracy
    
    Extended Test: Empty Flight (No Bookings)
    
    For a flight with no bookings, the seat map must show:
    - booked_seats as an empty list
    - available_seats equal to total_seats
    """
    # Create in-memory test database for this example
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    # Override the get_db dependency
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    
    try:
        # Create flight with no bookings (use unique code based on total_seats)
        import random
        unique_code = f'EMPTY{total_seats}{random.randint(1000, 9999)}'
        
        flight = Flight(
            code=unique_code,
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=total_seats,
            available_seats=total_seats,
            price=5000.0
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        
        # Get seat map from API
        response = client.get(f"/flights/{flight.id}/seats")
        assert response.status_code == 200
        
        seat_map = response.json()
        
        # Verify empty flight properties
        assert seat_map['booked_seats'] == [], \
            f"Empty flight must have no booked seats, got {seat_map['booked_seats']}"
        
        assert seat_map['available_seats'] == total_seats, \
            f"Empty flight must have all seats available: " \
            f"expected {total_seats}, got {seat_map['available_seats']}"
        
        assert seat_map['total_seats'] == total_seats, \
            f"Total seats must match: expected {total_seats}, got {seat_map['total_seats']}"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.integers(min_value=6, max_value=30))
@settings(max_examples=3, deadline=None)
def test_property_seat_map_accuracy_fully_booked(total_seats):
    """
    Feature: flight-ticket-booking-system, Property 14: Seat Map Accuracy
    
    Extended Test: Fully Booked Flight
    
    For a flight with all seats booked, the seat map must show:
    - booked_seats containing all seat numbers
    - available_seats equal to 0
    - len(booked_seats) equal to total_seats
    """
    # Create in-memory test database for this example
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    # Override the get_db dependency
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    
    try:
        # Create flight (use unique code based on total_seats)
        import random
        unique_code = f'FULL{total_seats}{random.randint(1000, 9999)}'
        
        flight = Flight(
            code=unique_code,
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=total_seats,
            available_seats=total_seats,
            price=5000.0
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        
        # Book all seats
        booking_engine = BookingEngine(db)
        all_booked_seats = []
        
        for i in range(total_seats):
            booking = booking_engine.book_seat(
                flight_id=flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            all_booked_seats.append(booking.seat_number)
        
        # Get seat map from API
        response = client.get(f"/flights/{flight.id}/seats")
        assert response.status_code == 200
        
        seat_map = response.json()
        
        # Verify fully booked flight properties
        assert seat_map['available_seats'] == 0, \
            f"Fully booked flight must have 0 available seats, got {seat_map['available_seats']}"
        
        assert len(seat_map['booked_seats']) == total_seats, \
            f"Fully booked flight must have all seats booked: " \
            f"expected {total_seats}, got {len(seat_map['booked_seats'])}"
        
        assert set(seat_map['booked_seats']) == set(all_booked_seats), \
            f"Booked seats must match all bookings"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(flight_with_bookings_strategy())
@settings(max_examples=3, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_seat_map_accuracy_after_cancellation(flight_and_bookings):
    """
    Feature: flight-ticket-booking-system, Property 14: Seat Map Accuracy
    
    Extended Test: Seat Map After Cancellation
    
    When a booking is cancelled, the seat map must immediately reflect the change:
    - The cancelled seat must not appear in booked_seats
    - available_seats must increase by 1
    """
    flight_data, num_bookings = flight_and_bookings
    
    # Skip if no bookings to cancel
    if num_bookings == 0:
        return
    
    # Create in-memory test database for this example
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    # Override the get_db dependency
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    
    try:
        # Create flight
        flight = Flight(
            code=flight_data['code'],
            origin=flight_data['origin'],
            destination=flight_data['destination'],
            departure_time=flight_data['departure_time'],
            arrival_time=flight_data['arrival_time'],
            total_seats=flight_data['total_seats'],
            available_seats=flight_data['total_seats'],
            price=flight_data['price']
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        
        # Make bookings
        booking_engine = BookingEngine(db)
        bookings = []
        
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=flight.id,
                passenger_name=f'Passenger {i+1}',
                passenger_email=f'passenger{i+1}@example.com'
            )
            bookings.append(booking)
        
        # Get seat map before cancellation
        response_before = client.get(f"/flights/{flight.id}/seats")
        seat_map_before = response_before.json()
        
        # Cancel the first booking
        cancelled_booking = bookings[0]
        cancelled_seat = cancelled_booking.seat_number
        booking_engine.cancel_booking(cancelled_booking.id)
        
        # Get seat map after cancellation
        response_after = client.get(f"/flights/{flight.id}/seats")
        seat_map_after = response_after.json()
        
        # Verify the cancelled seat is no longer in booked_seats
        assert cancelled_seat not in seat_map_after['booked_seats'], \
            f"Cancelled seat {cancelled_seat} must not appear in booked_seats after cancellation"
        
        # Verify available_seats increased by 1
        assert seat_map_after['available_seats'] == seat_map_before['available_seats'] + 1, \
            f"available_seats must increase by 1 after cancellation: " \
            f"before={seat_map_before['available_seats']}, after={seat_map_after['available_seats']}"
        
        # Verify booked_seats count decreased by 1
        assert len(seat_map_after['booked_seats']) == len(seat_map_before['booked_seats']) - 1, \
            f"Number of booked seats must decrease by 1 after cancellation"
        
        # Verify the invariant still holds
        assert seat_map_after['available_seats'] + len(seat_map_after['booked_seats']) == seat_map_after['total_seats'], \
            f"Invariant violated after cancellation: available + booked != total"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_seat_map_accuracy.py
        
    Or with pytest:
        pytest test_property_seat_map_accuracy.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
