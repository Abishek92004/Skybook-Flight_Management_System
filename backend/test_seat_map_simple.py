"""
Simple test for GET /flights/{id}/seats endpoint
"""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from decimal import Decimal
import math

from app.main import app
from app.database import get_db
from app.models import Base, Flight, Booking


def test_seat_map():
    """Test seat map endpoint"""
    # Create in-memory test database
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
        # Create a flight with 30 seats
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
        
        # Get seat map
        response = client.get("/flights/{}/seats".format(flight_id))
        
        print("Status code:", response.status_code)
        assert response.status_code == 200
        
        data = response.json()
        print("Response data:", data)
        
        # Verify response structure
        assert data["flight_id"] == flight_id
        assert data["total_seats"] == 30
        assert data["available_seats"] == 30
        assert data["rows"] == 5  # ceil(30/6) = 5
        assert data["columns"] == ["A", "B", "C", "D", "E", "F"]
        assert data["booked_seats"] == []
        
        print("Test passed: Seat map with no bookings")
        
        # Test with bookings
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
        db.add_all([booking1, booking2])
        db.commit()
        
        # Get seat map again
        response = client.get("/flights/{}/seats".format(flight_id))
        assert response.status_code == 200
        
        data = response.json()
        print("Response with bookings:", data)
        
        assert len(data["booked_seats"]) == 2
        assert "1A" in data["booked_seats"]
        assert "1B" in data["booked_seats"]
        
        print("Test passed: Seat map with bookings")
        
        # Test 404 for non-existent flight
        response = client.get("/flights/99999/seats")
        assert response.status_code == 404
        print("Test passed: 404 for non-existent flight")
        
        print("\nAll tests passed!")
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    test_seat_map()
