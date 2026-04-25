"""
Test suite for POST /flights/{id}/book endpoint (Task 6.5)

Tests Requirements:
- 4.1: Check available_seats > 0
- 4.2: Return HTTP 422 if fully booked
- 4.6: Return HTTP 200 with booking details including assigned seat_number
- 14.2: Submit booking with passenger details
- 14.5: Display QR ticket on success
- 14.6: Display "Flight is fully booked" on HTTP 422
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

from app.main import app
from app.database import get_db
from app.models import Base, Flight, Booking

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_book_flight.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_flight():
    """Create a sample flight with 6 seats"""
    db = TestingSessionLocal()
    flight = Flight(
        code="TEST123",
        origin="New York",
        destination="Los Angeles",
        departure_time=datetime.now() + timedelta(days=1),
        arrival_time=datetime.now() + timedelta(days=1, hours=5),
        total_seats=6,
        available_seats=6,
        price=299.99
    )
    db.add(flight)
    db.commit()
    db.refresh(flight)
    flight_id = flight.id
    db.close()
    return flight_id


def test_book_flight_success(sample_flight):
    """
    Test successful booking returns HTTP 200 with booking details including seat_number
    Requirements: 4.6, 14.2, 14.5
    """
    response = client.post(
        f"/flights/{sample_flight}/book",
        json={
            "passenger_name": "John Doe",
            "passenger_email": "john@example.com"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify booking details
    assert data["passenger_name"] == "John Doe"
    assert data["passenger_email"] == "john@example.com"
    assert data["flight_id"] == sample_flight
    assert "seat_number" in data
    assert data["seat_number"] == "1A"  # First seat
    assert "id" in data
    assert "booked_at" in data
    
    # Verify flight details are included
    assert "flight" in data
    assert data["flight"]["id"] == sample_flight
    assert data["flight"]["available_seats"] == 5  # Decremented


def test_book_flight_not_found():
    """
    Test booking non-existent flight returns HTTP 404
    Requirement: 14.2
    """
    response = client.post(
        "/flights/99999/book",
        json={
            "passenger_name": "John Doe",
            "passenger_email": "john@example.com"
        }
    )
    
    assert response.status_code == 404
    assert response.json()["detail"] == "Flight not found"


def test_book_flight_fully_booked(sample_flight):
    """
    Test booking fully booked flight returns HTTP 422 with "Flight is fully booked"
    Requirements: 4.1, 4.2, 14.6
    """
    # Book all 6 seats
    for i in range(6):
        response = client.post(
            f"/flights/{sample_flight}/book",
            json={
                "passenger_name": f"Passenger {i+1}",
                "passenger_email": f"passenger{i+1}@example.com"
            }
        )
        assert response.status_code == 200
    
    # Try to book 7th seat (should fail)
    response = client.post(
        f"/flights/{sample_flight}/book",
        json={
            "passenger_name": "Extra Passenger",
            "passenger_email": "extra@example.com"
        }
    )
    
    assert response.status_code == 422
    assert response.json()["detail"] == "Flight is fully booked"


def test_book_flight_validation_error_empty_name(sample_flight):
    """
    Test booking with empty passenger name returns HTTP 400/422
    Requirement: 14.2
    """
    response = client.post(
        f"/flights/{sample_flight}/book",
        json={
            "passenger_name": "",
            "passenger_email": "john@example.com"
        }
    )
    
    # FastAPI validation returns 422 for pydantic validation errors
    assert response.status_code == 422


def test_book_flight_validation_error_invalid_email(sample_flight):
    """
    Test booking with invalid email returns HTTP 400/422
    Requirement: 14.2
    """
    response = client.post(
        f"/flights/{sample_flight}/book",
        json={
            "passenger_name": "John Doe",
            "passenger_email": "invalid-email"
        }
    )
    
    # FastAPI validation returns 422 for pydantic validation errors
    assert response.status_code == 422


def test_book_flight_sequential_seat_assignment(sample_flight):
    """
    Test that seats are assigned sequentially (1A, 1B, 1C, etc.)
    Requirement: 4.6
    """
    expected_seats = ["1A", "1B", "1C", "1D", "1E", "1F"]
    
    for i, expected_seat in enumerate(expected_seats):
        response = client.post(
            f"/flights/{sample_flight}/book",
            json={
                "passenger_name": f"Passenger {i+1}",
                "passenger_email": f"passenger{i+1}@example.com"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["seat_number"] == expected_seat


def test_book_flight_decrements_available_seats(sample_flight):
    """
    Test that available_seats is decremented after each booking
    Requirement: 4.1
    """
    # Check initial available seats
    flight_response = client.get(f"/flights/{sample_flight}")
    assert flight_response.json()["available_seats"] == 6
    
    # Book first seat
    client.post(
        f"/flights/{sample_flight}/book",
        json={
            "passenger_name": "Passenger 1",
            "passenger_email": "passenger1@example.com"
        }
    )
    
    # Check available seats decremented
    flight_response = client.get(f"/flights/{sample_flight}")
    assert flight_response.json()["available_seats"] == 5
    
    # Book second seat
    client.post(
        f"/flights/{sample_flight}/book",
        json={
            "passenger_name": "Passenger 2",
            "passenger_email": "passenger2@example.com"
        }
    )
    
    # Check available seats decremented again
    flight_response = client.get(f"/flights/{sample_flight}")
    assert flight_response.json()["available_seats"] == 4


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
