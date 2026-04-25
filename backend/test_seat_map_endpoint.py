"""
Test suite for GET /flights/{id}/seats endpoint
Tests Requirements 7.1, 7.2, 7.3, 7.4
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from decimal import Decimal
import math

from app.main import app
from app.database import get_db
from app.models import Base, Flight, Booking

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop after"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_get_seat_map_no_bookings():
    """Test seat map for a flight with no bookings"""
    # Create a flight with 30 seats
    db = TestingSessionLocal()
    flight = Flight(
        code="TEST101",
        origin="Chennai",
        destination="Mumbai",
        departure_time=datetime(2024, 2, 1, 6, 0, 0),
        arrival_time=datetime(2024, 2, 1, 8, 30, 0),
        total_seats=30,
        available_seats=30,
        price=Decimal("4500.00")
    )
    db.add(flight)
    db.commit()
    db.refresh(flight)
    flight_id = flight.id
    db.close()
    
    # Get seat map
    response = client.get(f"/flights/{flight_id}/seats")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure (Requirement 7.1)
    assert data["flight_id"] == flight_id
    assert data["total_seats"] == 30
    assert data["available_seats"] == 30
    
    # Verify rows calculation: ceil(30 / 6) = 5 (Requirement 7.4)
    assert data["rows"] == 5
    
    # Verify columns A-F (Requirement 7.3)
    assert data["columns"] == ["A", "B", "C", "D", "E", "F"]
    
    # Verify no booked seats (Requirement 7.2)
    assert data["booked_seats"] == []


def test_get_seat_map_with_bookings():
    """Test seat map for a flight with some bookings"""
    # Create a flight with 30 seats
    db = TestingSessionLocal()
    flight = Flight(
        code="TEST102",
        origin="Delhi",
        destination="Bengaluru",
        departure_time=datetime(2024, 2, 1, 9, 0, 0),
        arrival_time=datetime(2024, 2, 1, 12, 0, 0),
        total_seats=30,
        available_seats=27,  # 3 seats booked
        price=Decimal("5200.00")
    )
    db.add(flight)
    db.commit()
    db.refresh(flight)
    
    # Create 3 bookings
    booking1 = Booking(
        flight_id=flight.id,
        passenger_name="John Doe",
        passenger_email="john@example.com",
        seat_number="1A",
        booked_at=datetime.now()
    )
    booking2 = Booking(
        flight_id=flight.id,
        passenger_name="Jane Smith",
        passenger_email="jane@example.com",
        seat_number="1B",
        booked_at=datetime.now()
    )
    booking3 = Booking(
        flight_id=flight.id,
        passenger_name="Bob Johnson",
        passenger_email="bob@example.com",
        seat_number="2C",
        booked_at=datetime.now()
    )
    db.add_all([booking1, booking2, booking3])
    db.commit()
    flight_id = flight.id
    db.close()
    
    # Get seat map
    response = client.get(f"/flights/{flight_id}/seats")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert data["flight_id"] == flight_id
    assert data["total_seats"] == 30
    assert data["available_seats"] == 27
    assert data["rows"] == 5
    assert data["columns"] == ["A", "B", "C", "D", "E", "F"]
    
    # Verify booked seats are returned (Requirement 7.2)
    assert len(data["booked_seats"]) == 3
    assert "1A" in data["booked_seats"]
    assert "1B" in data["booked_seats"]
    assert "2C" in data["booked_seats"]


def test_get_seat_map_different_seat_counts():
    """Test seat map row calculation for different seat counts"""
    test_cases = [
        (30, 5),   # ceil(30/6) = 5
        (50, 9),   # ceil(50/6) = 9
        (80, 14),  # ceil(80/6) = 14
        (100, 17), # ceil(100/6) = 17
        (120, 20), # ceil(120/6) = 20
        (150, 25), # ceil(150/6) = 25
    ]
    
    db = TestingSessionLocal()
    
    for total_seats, expected_rows in test_cases:
        flight = Flight(
            code=f"TEST{total_seats}",
            origin="Chennai",
            destination="Mumbai",
            departure_time=datetime(2024, 2, 1, 6, 0, 0),
            arrival_time=datetime(2024, 2, 1, 8, 30, 0),
            total_seats=total_seats,
            available_seats=total_seats,
            price=Decimal("4500.00")
        )
        db.add(flight)
        db.commit()
        db.refresh(flight)
        
        response = client.get(f"/flights/{flight.id}/seats")
        assert response.status_code == 200
        data = response.json()
        
        # Verify rows calculation (Requirement 7.4)
        assert data["rows"] == expected_rows, f"Expected {expected_rows} rows for {total_seats} seats, got {data['rows']}"
        assert data["rows"] == math.ceil(total_seats / 6)
    
    db.close()


def test_get_seat_map_flight_not_found():
    """Test seat map endpoint returns 404 for non-existent flight"""
    response = client.get("/flights/99999/seats")
    
    assert response.status_code == 404
    assert response.json()["detail"] == "Flight not found"


def test_get_seat_map_fully_booked():
    """Test seat map for a fully booked flight"""
    # Create a flight with 6 seats (1 row)
    db = TestingSessionLocal()
    flight = Flight(
        code="TEST103",
        origin="Mumbai",
        destination="Delhi",
        departure_time=datetime(2024, 2, 1, 10, 0, 0),
        arrival_time=datetime(2024, 2, 1, 12, 30, 0),
        total_seats=6,
        available_seats=0,  # Fully booked
        price=Decimal("3500.00")
    )
    db.add(flight)
    db.commit()
    db.refresh(flight)
    
    # Book all 6 seats
    seats = ["1A", "1B", "1C", "1D", "1E", "1F"]
    for i, seat in enumerate(seats):
        booking = Booking(
            flight_id=flight.id,
            passenger_name=f"Passenger {i+1}",
            passenger_email=f"passenger{i+1}@example.com",
            seat_number=seat,
            booked_at=datetime.now()
        )
        db.add(booking)
    db.commit()
    flight_id = flight.id
    db.close()
    
    # Get seat map
    response = client.get(f"/flights/{flight_id}/seats")
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify all seats are booked
    assert data["available_seats"] == 0
    assert len(data["booked_seats"]) == 6
    assert data["rows"] == 1
    
    # Verify all seats A-F in row 1 are booked
    for seat in seats:
        assert seat in data["booked_seats"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
