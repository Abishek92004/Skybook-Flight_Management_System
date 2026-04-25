"""
Property-Based Test for Flight Query Filtering

**Validates: Requirements 2.2, 2.3, 2.4**

Property 1: Flight Query Filtering Correctness
For any flight database and any combination of origin, destination, and date filters,
all returned flights must match ALL provided filter criteria.

This test uses Hypothesis to generate random flight databases and filter combinations
to verify the filtering logic works correctly across all possible inputs.
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from hypothesis import given, strategies as st, settings, HealthCheck
from app.models import Base, Flight
from app.main import app
from app.database import get_db


# Custom Hypothesis strategies for generating test data

@st.composite
def flight_data_strategy(draw):
    """Generate valid flight data for testing."""
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate dates within a reasonable range
    base_date = datetime(2024, 6, 1)
    days_offset = draw(st.integers(min_value=0, max_value=30))
    departure_hour = draw(st.integers(min_value=6, max_value=22))
    departure_minute = draw(st.integers(min_value=0, max_value=59))
    
    departure_time = base_date + timedelta(days=days_offset, hours=departure_hour, minutes=departure_minute)
    
    # Arrival time is 1-6 hours after departure
    flight_duration_hours = draw(st.integers(min_value=1, max_value=6))
    arrival_time = departure_time + timedelta(hours=flight_duration_hours)
    
    # Generate unique flight code
    code_prefix = draw(st.sampled_from(['AI', 'SG', '6E', 'UK', 'G8']))
    code_number = draw(st.integers(min_value=100, max_value=999))
    code = "{0}{1}".format(code_prefix, code_number)
    
    return {
        'code': code,
        'origin': origin,
        'destination': destination,
        'departure_time': departure_time,
        'arrival_time': arrival_time,
        'total_seats': draw(st.integers(min_value=30, max_value=150)),
        'price': float(draw(st.integers(min_value=2000, max_value=10000)))
    }


@st.composite
def flight_database_strategy(draw):
    """Generate a list of flights to populate the database."""
    num_flights = draw(st.integers(min_value=3, max_value=10))
    flights = []
    used_codes = set()
    
    for _ in range(num_flights):
        flight = draw(flight_data_strategy())
        # Ensure unique flight codes
        while flight['code'] in used_codes:
            code_prefix = draw(st.sampled_from(['AI', 'SG', '6E', 'UK', 'G8']))
            code_number = draw(st.integers(min_value=100, max_value=999))
            flight['code'] = "{0}{1}".format(code_prefix, code_number)
        used_codes.add(flight['code'])
        flights.append(flight)
    
    return flights


@st.composite
def filter_params_strategy(draw, flights):
    """Generate filter parameters based on existing flights."""
    # Randomly decide which filters to apply
    use_origin = draw(st.booleans())
    use_destination = draw(st.booleans())
    use_date = draw(st.booleans())
    
    # If no filters selected, select at least one
    if not (use_origin or use_destination or use_date):
        filter_type = draw(st.sampled_from(['origin', 'destination', 'date']))
        if filter_type == 'origin':
            use_origin = True
        elif filter_type == 'destination':
            use_destination = True
        else:
            use_date = True
    
    filters = {}
    
    if use_origin:
        # Pick an origin from existing flights
        origins = [f['origin'] for f in flights]
        filters['origin'] = draw(st.sampled_from(origins))
    
    if use_destination:
        # Pick a destination from existing flights
        destinations = [f['destination'] for f in flights]
        filters['destination'] = draw(st.sampled_from(destinations))
    
    if use_date:
        # Pick a date from existing flights
        dates = [f['departure_time'].date() for f in flights]
        filters['date'] = draw(st.sampled_from(dates)).strftime('%Y-%m-%d')
    
    return filters


@given(flight_database_strategy())
@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_flight_filtering_correctness(flights_data):
    """
    Property 1: Flight Query Filtering Correctness
    
    For any flight database and any combination of origin, destination, and date filters,
    all returned flights must match ALL provided filter criteria.
    
    This property ensures that:
    1. When origin filter is provided, all returned flights have matching origin
    2. When destination filter is provided, all returned flights have matching destination
    3. When date filter is provided, all returned flights depart on that date
    4. When multiple filters are provided, all returned flights match ALL filters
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
        # Populate database with generated flights
        for flight_data in flights_data:
            flight = Flight(
                code=flight_data['code'],
                origin=flight_data['origin'],
                destination=flight_data['destination'],
                departure_time=flight_data['departure_time'],
                arrival_time=flight_data['arrival_time'],
                total_seats=flight_data['total_seats'],
                available_seats=flight_data['total_seats'],
                price=flight_data['price']
            )
            db.add(flight)
        db.commit()
        
        # Generate filter parameters based on the flights we created
        from hypothesis import assume
        filters = st.composite(lambda draw: filter_params_strategy(draw, flights_data))()
        
        # Build query string
        query_params = []
        if 'origin' in filters:
            query_params.append("origin={0}".format(filters['origin']))
        if 'destination' in filters:
            query_params.append("destination={0}".format(filters['destination']))
        if 'date' in filters:
            query_params.append("date={0}".format(filters['date']))
        
        query_string = "&".join(query_params) if query_params else ""
        
        # Make API request
        response = client.get("/flights/?{0}".format(query_string))
        assert response.status_code == 200
        
        returned_flights = response.json()
        
        # Verify all returned flights match the filter criteria
        for flight in returned_flights:
            # Check origin filter
            if 'origin' in filters:
                assert flight['origin'] == filters['origin'], \
                    "Flight {0} has origin {1}, expected {2}".format(
                        flight['code'], flight['origin'], filters['origin'])
            
            # Check destination filter
            if 'destination' in filters:
                assert flight['destination'] == filters['destination'], \
                    "Flight {0} has destination {1}, expected {2}".format(
                        flight['code'], flight['destination'], filters['destination'])
            
            # Check date filter
            if 'date' in filters:
                flight_date = datetime.fromisoformat(flight['departure_time']).date()
                expected_date = datetime.strptime(filters['date'], '%Y-%m-%d').date()
                assert flight_date == expected_date, \
                    "Flight {0} departs on {1}, expected {2}".format(
                        flight['code'], flight_date, expected_date)
        
        # Additional verification: ensure we're not missing any flights that should match
        # Count how many flights in the database should match the filters
        expected_count = 0
        for flight_data in flights_data:
            matches = True
            
            if 'origin' in filters and flight_data['origin'] != filters['origin']:
                matches = False
            if 'destination' in filters and flight_data['destination'] != filters['destination']:
                matches = False
            if 'date' in filters:
                flight_date = flight_data['departure_time'].date()
                expected_date = datetime.strptime(filters['date'], '%Y-%m-%d').date()
                if flight_date != expected_date:
                    matches = False
            
            if matches:
                expected_count += 1
        
        # Verify the count matches
        assert len(returned_flights) == expected_count, \
            "Expected {0} flights matching filters, but got {1}".format(
                expected_count, len(returned_flights))
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(flight_database_strategy())
@settings(max_examples=3, deadline=None, suppress_health_check=[HealthCheck.large_base_example])
def test_property_no_filter_returns_all_flights(flights_data):
    """
    Property: When no filters are provided, all flights should be returned.
    
    This is a special case of the filtering property that verifies the default behavior.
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
        # Populate database with generated flights
        for flight_data in flights_data:
            flight = Flight(
                code=flight_data['code'],
                origin=flight_data['origin'],
                destination=flight_data['destination'],
                departure_time=flight_data['departure_time'],
                arrival_time=flight_data['arrival_time'],
                total_seats=flight_data['total_seats'],
                available_seats=flight_data['total_seats'],
                price=flight_data['price']
            )
            db.add(flight)
        db.commit()
        
        # Make API request without filters
        response = client.get("/flights/")
        assert response.status_code == 200
        
        returned_flights = response.json()
        
        # Verify all flights are returned
        assert len(returned_flights) == len(flights_data), \
            "Expected {0} flights, but got {1}".format(
                len(flights_data), len(returned_flights))
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_flight_filtering.py
        
    Or with pytest:
        pytest test_property_flight_filtering.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
