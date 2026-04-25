"""
Test for GET /flights/ endpoint with filtering

**Validates: Requirements 2.1, 2.2, 2.3, 2.4**

This test verifies that the GET /flights/ endpoint correctly filters flights
by origin, destination, and date.
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.models import Base, Flight
from app.main import app
from app.database import get_db


def test_get_flights_no_filter():
    """Test GET /flights/ returns all flights when no filters are provided."""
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
            available_seats=30,
            price=4500.0
        )
        flight2 = Flight(
            code='SG202',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 2, 9, 0, 0),
            arrival_time=datetime(2024, 6, 2, 12, 0, 0),
            total_seats=50,
            available_seats=50,
            price=5200.0
        )
        db.add(flight1)
        db.add(flight2)
        db.commit()
        
        # Test: Get all flights
        response = client.get("/flights/")
        assert response.status_code == 200
        flights = response.json()
        assert len(flights) == 2
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_flights_filter_by_origin():
    """Test GET /flights/ filters by origin correctly."""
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
            available_seats=30,
            price=4500.0
        )
        flight2 = Flight(
            code='SG202',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 2, 9, 0, 0),
            arrival_time=datetime(2024, 6, 2, 12, 0, 0),
            total_seats=50,
            available_seats=50,
            price=5200.0
        )
        flight3 = Flight(
            code='AI103',
            origin='Chennai',
            destination='Delhi',
            departure_time=datetime(2024, 6, 3, 14, 0, 0),
            arrival_time=datetime(2024, 6, 3, 16, 30, 0),
            total_seats=80,
            available_seats=80,
            price=6000.0
        )
        db.add(flight1)
        db.add(flight2)
        db.add(flight3)
        db.commit()
        
        # Test: Filter by origin='Chennai'
        response = client.get("/flights/?origin=Chennai")
        assert response.status_code == 200
        flights = response.json()
        assert len(flights) == 2
        assert all(f['origin'] == 'Chennai' for f in flights)
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_flights_filter_by_destination():
    """Test GET /flights/ filters by destination correctly."""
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
            available_seats=30,
            price=4500.0
        )
        flight2 = Flight(
            code='SG202',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 2, 9, 0, 0),
            arrival_time=datetime(2024, 6, 2, 12, 0, 0),
            total_seats=50,
            available_seats=50,
            price=5200.0
        )
        flight3 = Flight(
            code='AI103',
            origin='Hyderabad',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 3, 14, 0, 0),
            arrival_time=datetime(2024, 6, 3, 16, 30, 0),
            total_seats=80,
            available_seats=80,
            price=6000.0
        )
        db.add(flight1)
        db.add(flight2)
        db.add(flight3)
        db.commit()
        
        # Test: Filter by destination='Mumbai'
        response = client.get("/flights/?destination=Mumbai")
        assert response.status_code == 200
        flights = response.json()
        assert len(flights) == 2
        assert all(f['destination'] == 'Mumbai' for f in flights)
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_flights_filter_by_date():
    """Test GET /flights/ filters by date correctly."""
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
        # Create test flights on different dates
        flight1 = Flight(
            code='AI101',
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=4500.0
        )
        flight2 = Flight(
            code='SG202',
            origin='Delhi',
            destination='Bengaluru',
            departure_time=datetime(2024, 6, 2, 9, 0, 0),
            arrival_time=datetime(2024, 6, 2, 12, 0, 0),
            total_seats=50,
            available_seats=50,
            price=5200.0
        )
        flight3 = Flight(
            code='AI103',
            origin='Hyderabad',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 1, 14, 0, 0),
            arrival_time=datetime(2024, 6, 1, 16, 30, 0),
            total_seats=80,
            available_seats=80,
            price=6000.0
        )
        db.add(flight1)
        db.add(flight2)
        db.add(flight3)
        db.commit()
        
        # Test: Filter by date='2024-06-01'
        response = client.get("/flights/?date=2024-06-01")
        assert response.status_code == 200
        flights = response.json()
        assert len(flights) == 2
        # Verify all flights are on the correct date
        for flight in flights:
            departure_date = datetime.fromisoformat(flight['departure_time']).date()
            assert departure_date == datetime(2024, 6, 1).date()
        
    finally:
        db.close()
        app.dependency_overrides.clear()


def test_get_flights_filter_combined():
    """Test GET /flights/ with multiple filters combined."""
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
            available_seats=30,
            price=4500.0
        )
        flight2 = Flight(
            code='SG202',
            origin='Chennai',
            destination='Mumbai',
            departure_time=datetime(2024, 6, 2, 9, 0, 0),
            arrival_time=datetime(2024, 6, 2, 12, 0, 0),
            total_seats=50,
            available_seats=50,
            price=5200.0
        )
        flight3 = Flight(
            code='AI103',
            origin='Chennai',
            destination='Delhi',
            departure_time=datetime(2024, 6, 1, 14, 0, 0),
            arrival_time=datetime(2024, 6, 1, 16, 30, 0),
            total_seats=80,
            available_seats=80,
            price=6000.0
        )
        db.add(flight1)
        db.add(flight2)
        db.add(flight3)
        db.commit()
        
        # Test: Filter by origin='Chennai', destination='Mumbai', date='2024-06-01'
        response = client.get("/flights/?origin=Chennai&destination=Mumbai&date=2024-06-01")
        assert response.status_code == 200
        flights = response.json()
        assert len(flights) == 1
        assert flights[0]['code'] == 'AI101'
        assert flights[0]['origin'] == 'Chennai'
        assert flights[0]['destination'] == 'Mumbai'
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the tests.
    
    Usage:
        python test_get_flights_filtering.py
        
    Or with pytest:
        pytest test_get_flights_filtering.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
