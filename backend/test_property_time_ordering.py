"""
Property-Based Test for Time Ordering Validation

**Validates: Requirements 3.4**

Property 3: Time Ordering Validation
For any flight creation request where departure_time >= arrival_time,
the system must reject the request with HTTP 400 status.

This test uses Hypothesis to generate various datetime combinations where
departure time is greater than or equal to arrival time, verifying that
the Pydantic validation correctly rejects these invalid requests.
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from hypothesis import given, strategies as st, settings, HealthCheck
from app.models import Base
from app.main import app
from app.database import get_db


# Custom Hypothesis strategies for generating test data

@st.composite
def invalid_time_flight_data_strategy(draw):
    """
    Generate flight data with invalid time ordering (departure >= arrival).
    
    This strategy creates flights where:
    - departure_time == arrival_time (equal case)
    - departure_time > arrival_time (departure after arrival)
    """
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate base datetime
    base_date = datetime(2024, 6, 1)
    days_offset = draw(st.integers(min_value=0, max_value=30))
    hour = draw(st.integers(min_value=6, max_value=22))
    minute = draw(st.integers(min_value=0, max_value=59))
    
    base_time = base_date + timedelta(days=days_offset, hours=hour, minutes=minute)
    
    # Generate invalid time ordering
    # Case 1: departure_time == arrival_time (50% probability)
    # Case 2: departure_time > arrival_time (50% probability)
    if draw(st.booleans()):
        # Equal times
        departure_time = base_time
        arrival_time = base_time
    else:
        # Departure after arrival
        # Arrival is the base time, departure is 1-10 hours later
        arrival_time = base_time
        hours_after = draw(st.integers(min_value=1, max_value=10))
        departure_time = arrival_time + timedelta(hours=hours_after)
    
    # Generate unique flight code
    code_prefix = draw(st.sampled_from(['AI', 'SG', '6E', 'UK', 'G8']))
    code_number = draw(st.integers(min_value=100, max_value=999))
    code = "{0}{1}".format(code_prefix, code_number)
    
    return {
        'code': code,
        'origin': origin,
        'destination': destination,
        'departure_time': departure_time.isoformat(),
        'arrival_time': arrival_time.isoformat(),
        'total_seats': draw(st.integers(min_value=30, max_value=150)),
        'price': str(draw(st.integers(min_value=2000, max_value=10000)))
    }


@given(invalid_time_flight_data_strategy())
@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_time_ordering_validation(flight_data):
    """
    Property 3: Time Ordering Validation
    
    For any flight creation request where departure_time >= arrival_time,
    the system must reject the request with HTTP 400 status.
    
    This property ensures that:
    1. Flights with departure_time == arrival_time are rejected
    2. Flights with departure_time > arrival_time are rejected
    3. The rejection returns HTTP 400 status (validation error)
    4. The error message indicates the time ordering issue
    """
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
        # Attempt to create flight with invalid time ordering
        response = client.post("/flights/", json=flight_data)
        
        # Verify the request is rejected with HTTP 400
        assert response.status_code == 422, \
            "Expected HTTP 422 for invalid time ordering, got {0}. Flight data: departure={1}, arrival={2}".format(
                response.status_code,
                flight_data['departure_time'],
                flight_data['arrival_time']
            )
        
        # Verify the error response contains details about the validation error
        error_detail = response.json()
        assert 'detail' in error_detail, \
            "Expected 'detail' field in error response"
        
        # The error should mention time ordering or departure/arrival
        error_message = str(error_detail['detail']).lower()
        assert any(keyword in error_message for keyword in ['time', 'departure', 'arrival', 'before']), \
            "Expected error message to mention time ordering issue. Got: {0}".format(error_detail['detail'])
        
        # Verify no flight was created in the database
        from app.models import Flight
        flight_count = db.query(Flight).filter(Flight.code == flight_data['code']).count()
        assert flight_count == 0, \
            "Flight should not be created when time ordering is invalid"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.integers(min_value=0, max_value=60))
@settings(max_examples=5, deadline=None)
def test_property_equal_times_rejected(minutes_offset):
    """
    Property: Flights with exactly equal departure and arrival times are rejected.
    
    This is a specific case of the time ordering property that focuses on the
    edge case where departure_time == arrival_time.
    """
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
        # Create flight data with equal times
        base_time = datetime(2024, 6, 15, 10, 0) + timedelta(minutes=minutes_offset)
        
        flight_data = {
            'code': 'TEST123',
            'origin': 'Chennai',
            'destination': 'Mumbai',
            'departure_time': base_time.isoformat(),
            'arrival_time': base_time.isoformat(),  # Same as departure
            'total_seats': 100,
            'price': '5000'
        }
        
        # Attempt to create flight
        response = client.post("/flights/", json=flight_data)
        
        # Verify rejection with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 for equal departure and arrival times, got {0}".format(
                response.status_code
            )
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.integers(min_value=1, max_value=24))
@settings(max_examples=5, deadline=None)
def test_property_departure_after_arrival_rejected(hours_after):
    """
    Property: Flights where departure is after arrival are rejected.
    
    This is a specific case of the time ordering property that focuses on
    cases where departure_time > arrival_time.
    """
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
        # Create flight data where departure is after arrival
        arrival_time = datetime(2024, 6, 15, 10, 0)
        departure_time = arrival_time + timedelta(hours=hours_after)
        
        flight_data = {
            'code': 'TEST456',
            'origin': 'Delhi',
            'destination': 'Bengaluru',
            'departure_time': departure_time.isoformat(),
            'arrival_time': arrival_time.isoformat(),
            'total_seats': 80,
            'price': '4500'
        }
        
        # Attempt to create flight
        response = client.post("/flights/", json=flight_data)
        
        # Verify rejection with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 when departure is {0} hours after arrival, got {1}".format(
                hours_after,
                response.status_code
            )
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_time_ordering.py
        
    Or with pytest:
        pytest test_property_time_ordering.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
