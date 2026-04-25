"""
Test for POST /flights/ endpoint (Task 6.3)
Tests flight creation with validation

**Validates: Requirements 3.1, 3.3, 3.5**
"""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.models import Base, Flight
from app.main import app
from app.database import get_db


def test_create_flight_success():
    """Test creating a flight with valid data returns HTTP 200"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "TEST101",
            "origin": "Chennai",
            "destination": "Mumbai",
            "departure_time": "2024-06-01T06:00:00",
            "arrival_time": "2024-06-01T08:30:00",
            "total_seats": 30,
            "price": 4500.0
        }
        
        response = client.post("/flights/", json=flight_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == "TEST101"
        assert data["origin"] == "Chennai"
        assert data["destination"] == "Mumbai"
        assert data["total_seats"] == 30
        assert data["available_seats"] == 30  # Should be initialized to total_seats
        assert float(data["price"]) == 4500.0
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_create_flight_available_seats_initialization():
    """Test that available_seats is initialized to total_seats (Requirement 3.3)"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "TEST102",
            "origin": "Delhi",
            "destination": "Bengaluru",
            "departure_time": "2024-06-01T10:00:00",
            "arrival_time": "2024-06-01T13:00:00",
            "total_seats": 50,
            "price": 5200.0
        }
        
        response = client.post("/flights/", json=flight_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["available_seats"] == data["total_seats"]
        assert data["available_seats"] == 50
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_create_flight_invalid_time_order():
    """Test that departure_time >= arrival_time returns HTTP 422 (Requirement 3.4)"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "TEST103",
            "origin": "Chennai",
            "destination": "Mumbai",
            "departure_time": "2024-06-01T10:00:00",
            "arrival_time": "2024-06-01T08:00:00",  # Before departure
            "total_seats": 30,
            "price": 4500.0
        }
        
        response = client.post("/flights/", json=flight_data)
        
        assert response.status_code == 422  # Pydantic validation error
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_create_flight_negative_total_seats():
    """Test that negative total_seats returns HTTP 422 (Requirement 3.2)"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "TEST104",
            "origin": "Chennai",
            "destination": "Mumbai",
            "departure_time": "2024-06-01T06:00:00",
            "arrival_time": "2024-06-01T08:30:00",
            "total_seats": -10,  # Invalid
            "price": 4500.0
        }
        
        response = client.post("/flights/", json=flight_data)
        
        assert response.status_code == 422  # Pydantic validation error
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_create_flight_zero_total_seats():
    """Test that zero total_seats returns HTTP 422 (Requirement 3.2)"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "TEST105",
            "origin": "Chennai",
            "destination": "Mumbai",
            "departure_time": "2024-06-01T06:00:00",
            "arrival_time": "2024-06-01T08:30:00",
            "total_seats": 0,  # Invalid
            "price": 4500.0
        }
        
        response = client.post("/flights/", json=flight_data)
        
        assert response.status_code == 422  # Pydantic validation error
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_create_flight_negative_price():
    """Test that negative price returns HTTP 422 (Requirement 3.2)"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "TEST106",
            "origin": "Chennai",
            "destination": "Mumbai",
            "departure_time": "2024-06-01T06:00:00",
            "arrival_time": "2024-06-01T08:30:00",
            "total_seats": 30,
            "price": -1000.0  # Invalid
        }
        
        response = client.post("/flights/", json=flight_data)
        
        assert response.status_code == 422  # Pydantic validation error
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_create_flight_duplicate_code():
    """Test that duplicate flight code returns HTTP 400"""
    # Create in-memory test database with thread safety disabled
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
        flight_data = {
            "code": "DUP101",
            "origin": "Chennai",
            "destination": "Mumbai",
            "departure_time": "2024-06-01T06:00:00",
            "arrival_time": "2024-06-01T08:30:00",
            "total_seats": 30,
            "price": 4500.0
        }
        
        # Create first flight
        response1 = client.post("/flights/", json=flight_data)
        assert response1.status_code == 200
        
        # Try to create duplicate
        response2 = client.post("/flights/", json=flight_data)
        assert response2.status_code == 400  # Database constraint violation
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the tests.
    
    Usage:
        python test_create_flight.py
        
    Or with pytest:
        pytest test_create_flight.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
