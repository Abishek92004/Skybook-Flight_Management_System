"""
Test for GET /flights/{id} endpoint.

Validates Requirements 2.5, 2.6:
- GET /flights/{id} returns specific flight details with HTTP 200
- Returns HTTP 404 if flight not found
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from decimal import Decimal

from app.main import app
from app.database import get_db
from app.models import Base, Flight


def test_get_flight_by_id_success():
    """
    Test that GET /flights/{id} returns the correct flight with HTTP 200.
    
    Validates Requirement 2.5: GET /flights/{id} returns specific flight details
    """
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
        # Create a sample flight
        flight = Flight(
            code="AI101",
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
        
        # Test GET /flights/{id}
        response = client.get(f"/flights/{flight.id}")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify all flight fields are returned correctly
        assert data["id"] == flight.id
        assert data["code"] == "AI101"
        assert data["origin"] == "Chennai"
        assert data["destination"] == "Mumbai"
        assert data["total_seats"] == 30
        assert data["available_seats"] == 30
        assert float(data["price"]) == 4500.00
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_flight_by_id_not_found():
    """
    Test that GET /flights/{id} returns HTTP 404 for non-existent flight.
    
    Validates Requirement 2.6: Returns HTTP 404 if flight not found
    """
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
        # Use a flight ID that doesn't exist
        non_existent_id = 99999
        response = client.get(f"/flights/{non_existent_id}")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert data["detail"] == "Flight not found"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_flight_by_id_multiple_flights():
    """
    Test that GET /flights/{id} returns the correct flight when multiple flights exist.
    """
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
        # Create multiple flights
        flight1 = Flight(
            code="AI101",
            origin="Chennai",
            destination="Mumbai",
            departure_time=datetime(2024, 2, 1, 6, 0, 0),
            arrival_time=datetime(2024, 2, 1, 8, 30, 0),
            total_seats=30,
            available_seats=25,
            price=Decimal("4500.00")
        )
        flight2 = Flight(
            code="SG202",
            origin="Delhi",
            destination="Bengaluru",
            departure_time=datetime(2024, 2, 1, 9, 0, 0),
            arrival_time=datetime(2024, 2, 1, 12, 0, 0),
            total_seats=50,
            available_seats=40,
            price=Decimal("5200.00")
        )
        
        db.add(flight1)
        db.add(flight2)
        db.commit()
        db.refresh(flight1)
        db.refresh(flight2)
        
        # Test retrieving flight1
        response1 = client.get(f"/flights/{flight1.id}")
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["code"] == "AI101"
        assert data1["available_seats"] == 25
        
        # Test retrieving flight2
        response2 = client.get(f"/flights/{flight2.id}")
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["code"] == "SG202"
        assert data2["available_seats"] == 40
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the tests.
    
    Usage:
        python test_get_flight_by_id.py
        
    Or with pytest:
        pytest test_get_flight_by_id.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
