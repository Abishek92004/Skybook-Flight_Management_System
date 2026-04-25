"""
Property-Based Test for Numeric Field Validation

**Validates: Requirements 3.2, 8.4, 8.5**

Property 4: Numeric Field Validation
For any flight creation request with non-positive total_seats or price,
or non-negative available_seats, the system must reject the request with validation errors.

This test uses Hypothesis to generate various invalid numeric values (0, negative numbers)
to verify that the Pydantic Field validators correctly reject these invalid requests.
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
def invalid_total_seats_flight_data_strategy(draw):
    """
    Generate flight data with invalid total_seats (non-positive: 0 or negative).
    
    This strategy creates flights where total_seats <= 0.
    """
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate valid datetime range
    base_date = datetime(2024, 6, 1)
    days_offset = draw(st.integers(min_value=0, max_value=30))
    departure_hour = draw(st.integers(min_value=6, max_value=22))
    departure_minute = draw(st.integers(min_value=0, max_value=59))
    
    departure_time = base_date + timedelta(days=days_offset, hours=departure_hour, minutes=departure_minute)
    
    # Arrival time is 1-6 hours after departure (valid)
    flight_duration_hours = draw(st.integers(min_value=1, max_value=6))
    arrival_time = departure_time + timedelta(hours=flight_duration_hours)
    
    # Generate unique flight code
    code_prefix = draw(st.sampled_from(['AI', 'SG', '6E', 'UK', 'G8']))
    code_number = draw(st.integers(min_value=100, max_value=999))
    code = "{0}{1}".format(code_prefix, code_number)
    
    # Generate INVALID total_seats (0 or negative)
    invalid_total_seats = draw(st.integers(min_value=-100, max_value=0))
    
    return {
        'code': code,
        'origin': origin,
        'destination': destination,
        'departure_time': departure_time.isoformat(),
        'arrival_time': arrival_time.isoformat(),
        'total_seats': invalid_total_seats,
        'price': str(draw(st.integers(min_value=2000, max_value=10000)))
    }


@st.composite
def invalid_price_flight_data_strategy(draw):
    """
    Generate flight data with invalid price (non-positive: 0 or negative).
    
    This strategy creates flights where price <= 0.
    """
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate valid datetime range
    base_date = datetime(2024, 6, 1)
    days_offset = draw(st.integers(min_value=0, max_value=30))
    departure_hour = draw(st.integers(min_value=6, max_value=22))
    departure_minute = draw(st.integers(min_value=0, max_value=59))
    
    departure_time = base_date + timedelta(days=days_offset, hours=departure_hour, minutes=departure_minute)
    
    # Arrival time is 1-6 hours after departure (valid)
    flight_duration_hours = draw(st.integers(min_value=1, max_value=6))
    arrival_time = departure_time + timedelta(hours=flight_duration_hours)
    
    # Generate unique flight code
    code_prefix = draw(st.sampled_from(['AI', 'SG', '6E', 'UK', 'G8']))
    code_number = draw(st.integers(min_value=100, max_value=999))
    code = "{0}{1}".format(code_prefix, code_number)
    
    # Generate INVALID price (0 or negative)
    invalid_price = draw(st.integers(min_value=-10000, max_value=0))
    
    return {
        'code': code,
        'origin': origin,
        'destination': destination,
        'departure_time': departure_time.isoformat(),
        'arrival_time': arrival_time.isoformat(),
        'total_seats': draw(st.integers(min_value=30, max_value=150)),
        'price': str(invalid_price)
    }


@st.composite
def both_invalid_flight_data_strategy(draw):
    """
    Generate flight data with both invalid total_seats AND invalid price.
    
    This strategy creates flights where both total_seats <= 0 and price <= 0.
    """
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate valid datetime range
    base_date = datetime(2024, 6, 1)
    days_offset = draw(st.integers(min_value=0, max_value=30))
    departure_hour = draw(st.integers(min_value=6, max_value=22))
    departure_minute = draw(st.integers(min_value=0, max_value=59))
    
    departure_time = base_date + timedelta(days=days_offset, hours=departure_hour, minutes=departure_minute)
    
    # Arrival time is 1-6 hours after departure (valid)
    flight_duration_hours = draw(st.integers(min_value=1, max_value=6))
    arrival_time = departure_time + timedelta(hours=flight_duration_hours)
    
    # Generate unique flight code
    code_prefix = draw(st.sampled_from(['AI', 'SG', '6E', 'UK', 'G8']))
    code_number = draw(st.integers(min_value=100, max_value=999))
    code = "{0}{1}".format(code_prefix, code_number)
    
    # Generate INVALID total_seats and price
    invalid_total_seats = draw(st.integers(min_value=-100, max_value=0))
    invalid_price = draw(st.integers(min_value=-10000, max_value=0))
    
    return {
        'code': code,
        'origin': origin,
        'destination': destination,
        'departure_time': departure_time.isoformat(),
        'arrival_time': arrival_time.isoformat(),
        'total_seats': invalid_total_seats,
        'price': str(invalid_price)
    }


@given(invalid_total_seats_flight_data_strategy())
@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_invalid_total_seats_rejected(flight_data):
    """
    Property 4a: Invalid Total Seats Validation
    
    For any flight creation request with non-positive total_seats (0 or negative),
    the system must reject the request with HTTP 422 status.
    
    This property ensures that:
    1. Flights with total_seats = 0 are rejected
    2. Flights with total_seats < 0 are rejected
    3. The rejection returns HTTP 422 status (validation error)
    4. The error message mentions the total_seats field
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
        # Attempt to create flight with invalid total_seats
        response = client.post("/flights/", json=flight_data)
        
        # Verify the request is rejected with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 for invalid total_seats={0}, got {1}".format(
                flight_data['total_seats'],
                response.status_code
            )
        
        # Verify the error response contains details about the validation error
        error_detail = response.json()
        assert 'detail' in error_detail, \
            "Expected 'detail' field in error response"
        
        # The error should mention total_seats or greater than
        error_message = str(error_detail['detail']).lower()
        assert any(keyword in error_message for keyword in ['total_seats', 'greater', 'positive']), \
            "Expected error message to mention total_seats validation issue. Got: {0}".format(error_detail['detail'])
        
        # Verify no flight was created in the database
        from app.models import Flight
        flight_count = db.query(Flight).filter(Flight.code == flight_data['code']).count()
        assert flight_count == 0, \
            "Flight should not be created when total_seats is invalid"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(invalid_price_flight_data_strategy())
@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_invalid_price_rejected(flight_data):
    """
    Property 4b: Invalid Price Validation
    
    For any flight creation request with non-positive price (0 or negative),
    the system must reject the request with HTTP 422 status.
    
    This property ensures that:
    1. Flights with price = 0 are rejected
    2. Flights with price < 0 are rejected
    3. The rejection returns HTTP 422 status (validation error)
    4. The error message mentions the price field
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
        # Attempt to create flight with invalid price
        response = client.post("/flights/", json=flight_data)
        
        # Verify the request is rejected with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 for invalid price={0}, got {1}".format(
                flight_data['price'],
                response.status_code
            )
        
        # Verify the error response contains details about the validation error
        error_detail = response.json()
        assert 'detail' in error_detail, \
            "Expected 'detail' field in error response"
        
        # The error should mention price or greater than
        error_message = str(error_detail['detail']).lower()
        assert any(keyword in error_message for keyword in ['price', 'greater', 'positive']), \
            "Expected error message to mention price validation issue. Got: {0}".format(error_detail['detail'])
        
        # Verify no flight was created in the database
        from app.models import Flight
        flight_count = db.query(Flight).filter(Flight.code == flight_data['code']).count()
        assert flight_count == 0, \
            "Flight should not be created when price is invalid"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(both_invalid_flight_data_strategy())
@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_multiple_invalid_fields_rejected(flight_data):
    """
    Property 4c: Multiple Invalid Fields Validation
    
    For any flight creation request with multiple invalid numeric fields
    (both total_seats and price non-positive), the system must reject
    the request with HTTP 422 status.
    
    This property ensures that:
    1. Flights with multiple invalid fields are rejected
    2. The rejection returns HTTP 422 status (validation error)
    3. The error response contains validation details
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
        # Attempt to create flight with multiple invalid fields
        response = client.post("/flights/", json=flight_data)
        
        # Verify the request is rejected with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 for invalid total_seats={0} and price={1}, got {2}".format(
                flight_data['total_seats'],
                flight_data['price'],
                response.status_code
            )
        
        # Verify the error response contains details about the validation error
        error_detail = response.json()
        assert 'detail' in error_detail, \
            "Expected 'detail' field in error response"
        
        # Verify no flight was created in the database
        from app.models import Flight
        flight_count = db.query(Flight).filter(Flight.code == flight_data['code']).count()
        assert flight_count == 0, \
            "Flight should not be created when multiple fields are invalid"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.integers(min_value=-50, max_value=0))
@settings(max_examples=5, deadline=None)
def test_property_zero_total_seats_rejected(total_seats):
    """
    Property: Flights with zero or negative total_seats are rejected.
    
    This is a focused test on the edge case of zero and negative seat counts.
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
        # Create flight data with zero or negative total_seats
        departure_time = datetime(2024, 6, 15, 10, 0)
        arrival_time = departure_time + timedelta(hours=2)
        
        flight_data = {
            'code': 'TEST123',
            'origin': 'Chennai',
            'destination': 'Mumbai',
            'departure_time': departure_time.isoformat(),
            'arrival_time': arrival_time.isoformat(),
            'total_seats': total_seats,
            'price': '5000'
        }
        
        # Attempt to create flight
        response = client.post("/flights/", json=flight_data)
        
        # Verify rejection with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 for total_seats={0}, got {1}".format(
                total_seats,
                response.status_code
            )
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.integers(min_value=-5000, max_value=0))
@settings(max_examples=5, deadline=None)
def test_property_zero_price_rejected(price):
    """
    Property: Flights with zero or negative price are rejected.
    
    This is a focused test on the edge case of zero and negative prices.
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
        # Create flight data with zero or negative price
        departure_time = datetime(2024, 6, 15, 10, 0)
        arrival_time = departure_time + timedelta(hours=2)
        
        flight_data = {
            'code': 'TEST456',
            'origin': 'Delhi',
            'destination': 'Bengaluru',
            'departure_time': departure_time.isoformat(),
            'arrival_time': arrival_time.isoformat(),
            'total_seats': 100,
            'price': str(price)
        }
        
        # Attempt to create flight
        response = client.post("/flights/", json=flight_data)
        
        # Verify rejection with HTTP 422
        assert response.status_code == 422, \
            "Expected HTTP 422 for price={0}, got {1}".format(
                price,
                response.status_code
            )
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_numeric_validation.py
        
    Or with pytest:
        pytest test_property_numeric_validation.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
