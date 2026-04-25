"""
Test for GET /bookings/ endpoint

**Validates: Requirements 6.1, 6.2, 6.3**

This test verifies that the GET /bookings/ endpoint correctly returns all bookings
with complete flight details including passenger_name, passenger_email, seat_number,
booked_at, and complete flight information.
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.models import Base, Flight, Booking
from app.main import app
from app.database import get_db


def test_get_bookings_empty():
    """Test GET /bookings/ returns empty list when no bookings exist."""
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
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
        # Test: Get all bookings (should be empty)
        response = client.get("/bookings/")
        assert response.status_code == 200
        bookings = response.json()
        assert len(bookings) == 0
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_bookings_with_flight_details():
    """Test GET /bookings/ returns bookings with complete flight details."""
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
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
        # Create test flight
        flight = Flight(
            code='AI101',
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=28,
            price=4500.0
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        
        # Create test bookings
        booking1 = Booking(
            flight_id=flight.id,
            passenger_name='Rajesh Kumar',
            passenger_email='rajesh@example.com',
            seat_number='1A',
            booked_at=datetime(2024, 5, 15, 10, 30, 0)
        )
        booking2 = Booking(
            flight_id=flight.id,
            passenger_name='Priya Sharma',
            passenger_email='priya@example.com',
            seat_number='1B',
            booked_at=datetime(2024, 5, 15, 11, 0, 0)
        )
        db.add(booking1)
        db.add(booking2)
        db.commit()
        
        # Test: Get all bookings
        response = client.get("/bookings/")
        assert response.status_code == 200
        bookings = response.json()
        assert len(bookings) == 2
        
        # Verify first booking has all required fields
        booking = bookings[0]
        assert 'id' in booking
        assert 'flight_id' in booking
        assert 'passenger_name' in booking
        assert 'passenger_email' in booking
        assert 'seat_number' in booking
        assert 'booked_at' in booking
        assert 'flight' in booking
        
        # Verify passenger details
        assert booking['passenger_name'] == 'Rajesh Kumar'
        assert booking['passenger_email'] == 'rajesh@example.com'
        assert booking['seat_number'] == '1A'
        
        # Verify complete flight details are included
        flight_data = booking['flight']
        assert flight_data['code'] == 'AI101'
        assert flight_data['origin'] == 'Chennai'
        assert flight_data['destination'] == 'Mumbai'
        assert 'departure_time' in flight_data
        assert 'arrival_time' in flight_data
        assert flight_data['total_seats'] == 30
        assert flight_data['available_seats'] == 28
        assert float(flight_data['price']) == 4500.0
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_bookings_multiple_flights():
    """Test GET /bookings/ returns bookings from multiple flights."""
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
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
        # Create test flights
        flight1 = Flight(
            code='AI101',
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=29,
            price=4500.0
        )
        flight2 = Flight(
            code='SG202',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 2, 9, 0, 0),
            arrival_time=datetime(2024, 6, 2, 12, 0, 0),
            total_seats=50,
            available_seats=48,
            price=5200.0
        )
        db.add(flight1)
        db.add(flight2)
        db.commit()
        db.refresh(flight1)
        db.refresh(flight2)
        
        # Create bookings for both flights
        booking1 = Booking(
            flight_id=flight1.id,
            passenger_name='Rajesh Kumar',
            passenger_email='rajesh@example.com',
            seat_number='1A',
            booked_at=datetime(2024, 5, 15, 10, 30, 0)
        )
        booking2 = Booking(
            flight_id=flight2.id,
            passenger_name='Priya Sharma',
            passenger_email='priya@example.com',
            seat_number='1A',
            booked_at=datetime(2024, 5, 16, 14, 0, 0)
        )
        booking3 = Booking(
            flight_id=flight2.id,
            passenger_name='Amit Patel',
            passenger_email='amit@example.com',
            seat_number='1B',
            booked_at=datetime(2024, 5, 16, 14, 15, 0)
        )
        db.add(booking1)
        db.add(booking2)
        db.add(booking3)
        db.commit()
        
        # Test: Get all bookings
        response = client.get("/bookings/")
        assert response.status_code == 200
        bookings = response.json()
        assert len(bookings) == 3
        
        # Verify bookings have correct flight associations
        flight_codes = [b['flight']['code'] for b in bookings]
        assert 'AI101' in flight_codes
        assert 'SG202' in flight_codes
        
        # Verify each booking has complete flight details
        for booking in bookings:
            assert 'passenger_name' in booking
            assert 'passenger_email' in booking
            assert 'seat_number' in booking
            assert 'booked_at' in booking
            assert 'flight' in booking
            assert 'code' in booking['flight']
            assert 'origin' in booking['flight']
            assert 'destination' in booking['flight']
            assert 'price' in booking['flight']
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the tests.
    
    Usage:
        python test_get_bookings.py
        
    Or with pytest:
        pytest test_get_bookings.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
