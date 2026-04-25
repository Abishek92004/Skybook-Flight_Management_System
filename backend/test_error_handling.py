"""
Test comprehensive error handling for the Flight Ticket Booking System.

Tests verify that custom exceptions are properly handled with appropriate HTTP status codes
and error messages.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import Flight, Booking
from datetime import datetime


# Create in-memory test database
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Override the database dependency
app.dependency_overrides[get_db] = override_get_db

# Create test client
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop after"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_flight_not_found_returns_404():
    """Test that requesting a non-existent flight returns HTTP 404"""
    response = client.get("/flights/99999")
    assert response.status_code == 404
    assert "detail" in response.json()
    assert "not found" in response.json()["detail"].lower()


def test_booking_not_found_returns_404():
    """Test that cancelling a non-existent booking returns HTTP 404"""
    response = client.delete("/bookings/99999")
    assert response.status_code == 404
    assert "detail" in response.json()
    assert "not found" in response.json()["detail"].lower()


def test_flight_full_returns_422():
    """Test that booking a fully booked flight returns HTTP 422"""
    # Create a flight with only 1 seat
    flight_data = {
        "code": "FULL01",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": 1,
        "price": 5000.0
    }
    flight_response = client.post("/flights/", json=flight_data)
    assert flight_response.status_code == 200
    flight = flight_response.json()
    
    # Book the only seat
    booking_data = {
        "passenger_name": "First Passenger",
        "passenger_email": "first@example.com"
    }
    first_booking = client.post(f"/flights/{flight['id']}/book", json=booking_data)
    assert first_booking.status_code == 200
    
    # Try to book again (should fail with 422)
    second_booking_data = {
        "passenger_name": "Second Passenger",
        "passenger_email": "second@example.com"
    }
    response = client.post(f"/flights/{flight['id']}/book", json=second_booking_data)
    assert response.status_code == 422
    assert response.json()["detail"] == "Flight is fully booked"


def test_validation_error_returns_400():
    """Test that invalid data returns HTTP 400 with validation errors"""
    # Try to create a flight with invalid data (negative total_seats)
    invalid_flight = {
        "code": "INV01",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": -10,  # Invalid: negative seats
        "price": 5000.0
    }
    response = client.post("/flights/", json=invalid_flight)
    assert response.status_code == 400 or response.status_code == 422  # Pydantic validation


def test_invalid_email_format_returns_400():
    """Test that booking with invalid email format returns HTTP 400"""
    # Create a flight
    flight_data = {
        "code": "TEST01",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": 30,
        "price": 5000.0
    }
    flight_response = client.post("/flights/", json=flight_data)
    flight = flight_response.json()
    
    # Try to book with invalid email
    invalid_booking = {
        "passenger_name": "Test User",
        "passenger_email": "not-an-email"  # Invalid email format
    }
    response = client.post(f"/flights/{flight['id']}/book", json=invalid_booking)
    assert response.status_code == 400 or response.status_code == 422  # Pydantic validation


def test_empty_passenger_name_returns_400():
    """Test that booking with empty passenger name returns HTTP 400"""
    # Create a flight
    flight_data = {
        "code": "TEST02",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": 30,
        "price": 5000.0
    }
    flight_response = client.post("/flights/", json=flight_data)
    flight = flight_response.json()
    
    # Try to book with empty name
    invalid_booking = {
        "passenger_name": "",  # Empty name
        "passenger_email": "test@example.com"
    }
    response = client.post(f"/flights/{flight['id']}/book", json=invalid_booking)
    assert response.status_code == 400 or response.status_code == 422  # Pydantic validation


def test_successful_booking_returns_200():
    """Test that a valid booking returns HTTP 200 with booking details"""
    # Create a flight
    flight_data = {
        "code": "SUCCESS01",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": 30,
        "price": 5000.0
    }
    flight_response = client.post("/flights/", json=flight_data)
    flight = flight_response.json()
    
    # Book a seat
    booking_data = {
        "passenger_name": "John Doe",
        "passenger_email": "john@example.com"
    }
    response = client.post(f"/flights/{flight['id']}/book", json=booking_data)
    assert response.status_code == 200
    booking = response.json()
    assert booking["passenger_name"] == "John Doe"
    assert booking["passenger_email"] == "john@example.com"
    assert "seat_number" in booking
    assert "id" in booking


def test_successful_cancellation_returns_200():
    """Test that cancelling a valid booking returns HTTP 200"""
    # Create a flight
    flight_data = {
        "code": "CANCEL01",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": 30,
        "price": 5000.0
    }
    flight_response = client.post("/flights/", json=flight_data)
    flight = flight_response.json()
    
    # Book a seat
    booking_data = {
        "passenger_name": "Jane Doe",
        "passenger_email": "jane@example.com"
    }
    booking_response = client.post(f"/flights/{flight['id']}/book", json=booking_data)
    booking = booking_response.json()
    
    # Cancel the booking
    response = client.delete(f"/bookings/{booking['id']}")
    assert response.status_code == 200
    assert "message" in response.json()


def test_transaction_rollback_on_error():
    """Test that database transaction is rolled back on error"""
    # Create a flight
    flight_data = {
        "code": "ROLLBACK01",
        "origin": "Chennai",
        "destination": "Mumbai",
        "departure_time": "2024-06-01T10:00:00",
        "arrival_time": "2024-06-01T12:00:00",
        "total_seats": 1,
        "price": 5000.0
    }
    flight_response = client.post("/flights/", json=flight_data)
    flight = flight_response.json()
    initial_available_seats = flight["available_seats"]
    
    # Book the only seat
    booking_data = {
        "passenger_name": "First Passenger",
        "passenger_email": "first@example.com"
    }
    client.post(f"/flights/{flight['id']}/book", json=booking_data)
    
    # Try to book again (should fail)
    second_booking_data = {
        "passenger_name": "Second Passenger",
        "passenger_email": "second@example.com"
    }
    response = client.post(f"/flights/{flight['id']}/book", json=second_booking_data)
    assert response.status_code == 422
    
    # Verify that available_seats is still 0 (not negative)
    updated_flight = client.get(f"/flights/{flight['id']}").json()
    assert updated_flight["available_seats"] == 0
    assert updated_flight["available_seats"] >= 0  # Never negative


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
