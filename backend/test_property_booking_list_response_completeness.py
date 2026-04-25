"""
Property-Based Test for Booking List Response Completeness

**Validates: Requirements 6.2, 6.3**

Property 13: Booking List Response Completeness
For any booking returned by GET /bookings/, the response must include passenger_name, 
passenger_email, seat_number, booked_at, and complete flight details (code, origin, 
destination, times, price).

This test uses Hypothesis to verify that the booking list endpoint returns complete
and correct data across randomized inputs.
"""

from hypothesis import given, strategies as st, settings
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.main import app
from app.database import get_db
from datetime import datetime, timedelta


# Custom Hypothesis strategies for generating test data
@st.composite
def flight_data(draw):
    """Generate valid flight data for testing."""
    cities = ['Chennai', 'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Kolkata']
    origin = draw(st.sampled_from(cities))
    # Ensure destination is different from origin
    destination = draw(st.sampled_from([c for c in cities if c != origin]))
    
    # Generate valid departure and arrival times
    departure = datetime(2024, 6, 1, 10, 0, 0) + timedelta(
        hours=draw(st.integers(min_value=0, max_value=100))
    )
    arrival = departure + timedelta(hours=draw(st.integers(min_value=1, max_value=10)))
    
    return {
        'code': draw(st.text(alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', min_size=5, max_size=6)),
        'origin': origin,
        'destination': destination,
        'departure_time': departure,
        'arrival_time': arrival,
        'total_seats': draw(st.integers(min_value=6, max_value=180)),
        'price': float(draw(st.integers(min_value=1000, max_value=20000)))
    }


@st.composite
def passenger_data(draw):
    """Generate valid passenger data for testing."""
    name = draw(st.text(alphabet=st.characters(whitelist_categories=('L', 'Nd', 'Zs')), min_size=1, max_size=50))
    # Generate a simple valid email
    username = draw(st.text(alphabet='abcdefghijklmnopqrstuvwxyz0123456789', min_size=3, max_size=10))
    domain = draw(st.sampled_from(['example.com', 'test.com', 'mail.com']))
    email = username + '@' + domain
    
    return {
        'passenger_name': name.strip() or 'Test User',
        'passenger_email': email
    }


@given(flight_data(), passenger_data())
@settings(max_examples=10, deadline=None)
def test_property_booking_list_response_completeness(flight_data_dict, passenger_data_dict):
    """
    Feature: flight-ticket-booking-system, Property 13: Booking List Response Completeness
    
    For any booking returned by GET /bookings/, the response must include passenger_name,
    passenger_email, seat_number, booked_at, and complete flight details (code, origin,
    destination, times, price).
    
    This property verifies that the booking list endpoint returns all required fields
    for each booking, ensuring API consumers receive complete information.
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
        # Create a test flight with the generated data
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=flight_data_dict['total_seats'],
            available_seats=flight_data_dict['total_seats'],
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create a booking directly in the database
        booked_at_time = datetime.utcnow()
        test_booking = Booking(
            flight_id=test_flight.id,
            passenger_name=passenger_data_dict['passenger_name'],
            passenger_email=passenger_data_dict['passenger_email'],
            seat_number='1A',  # Use a fixed seat for simplicity
            booked_at=booked_at_time
        )
        db.add(test_booking)
        db.commit()
        db.refresh(test_booking)
        
        # Call GET /bookings/ endpoint
        response = client.get("/bookings/")
        
        # Assert: Response is successful
        assert response.status_code == 200, \
            "GET /bookings/ must return HTTP 200 status"
        
        bookings = response.json()
        
        # Assert: At least one booking is returned
        assert len(bookings) > 0, \
            "GET /bookings/ must return at least one booking"
        
        # Find our test booking in the response
        booking = bookings[0]
        
        # Assert: Booking has all required passenger fields
        assert 'passenger_name' in booking, \
            "Booking response must include 'passenger_name' field"
        assert 'passenger_email' in booking, \
            "Booking response must include 'passenger_email' field"
        assert 'seat_number' in booking, \
            "Booking response must include 'seat_number' field"
        assert 'booked_at' in booking, \
            "Booking response must include 'booked_at' field"
        
        # Assert: Passenger data matches what was stored
        assert booking['passenger_name'] == passenger_data_dict['passenger_name'], \
            "passenger_name in response must match stored value: " \
            "expected '{}', got '{}'".format(
                passenger_data_dict['passenger_name'],
                booking['passenger_name']
            )
        assert booking['passenger_email'] == passenger_data_dict['passenger_email'], \
            "passenger_email in response must match stored value: " \
            "expected '{}', got '{}'".format(
                passenger_data_dict['passenger_email'],
                booking['passenger_email']
            )
        assert booking['seat_number'] == '1A', \
            "seat_number in response must match stored value"
        
        # Assert: Booking includes complete flight details
        assert 'flight' in booking, \
            "Booking response must include 'flight' field with complete flight details"
        
        flight_details = booking['flight']
        
        # Assert: Flight details include all required fields
        required_flight_fields = ['code', 'origin', 'destination', 'departure_time', 
                                  'arrival_time', 'price', 'total_seats', 'available_seats']
        for field in required_flight_fields:
            assert field in flight_details, \
                "Flight details must include '{}' field".format(field)
        
        # Assert: Flight data matches what was stored
        assert flight_details['code'] == flight_data_dict['code'], \
            "Flight code in response must match stored value: " \
            "expected '{}', got '{}'".format(
                flight_data_dict['code'],
                flight_details['code']
            )
        assert flight_details['origin'] == flight_data_dict['origin'], \
            "Flight origin in response must match stored value"
        assert flight_details['destination'] == flight_data_dict['destination'], \
            "Flight destination in response must match stored value"
        assert float(flight_details['price']) == flight_data_dict['price'], \
            "Flight price in response must match stored value: " \
            "expected {}, got {}".format(
                flight_data_dict['price'],
                flight_details['price']
            )
        
        # Assert: Times are present and properly formatted
        assert flight_details['departure_time'] is not None, \
            "Flight departure_time must be present in response"
        assert flight_details['arrival_time'] is not None, \
            "Flight arrival_time must be present in response"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(flight_data(), st.lists(passenger_data(), min_size=2, max_size=5))
@settings(max_examples=5, deadline=None)
def test_property_multiple_bookings_all_complete(flight_data_dict, passengers_list):
    """
    Feature: flight-ticket-booking-system, Property 13: Booking List Response Completeness
    
    Extended Test: Multiple Bookings Completeness
    
    For any flight with N bookings, GET /bookings/ must return N booking records,
    each with complete passenger and flight details.
    
    This verifies that the completeness property holds for all bookings in the list,
    not just a single booking.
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
        # Ensure flight has enough seats
        num_passengers = len(passengers_list)
        flight_data_dict['total_seats'] = max(flight_data_dict['total_seats'], num_passengers * 6)
        
        # Create a test flight
        test_flight = Flight(
            code=flight_data_dict['code'],
            origin=flight_data_dict['origin'],
            destination=flight_data_dict['destination'],
            departure_time=flight_data_dict['departure_time'],
            arrival_time=flight_data_dict['arrival_time'],
            total_seats=flight_data_dict['total_seats'],
            available_seats=flight_data_dict['total_seats'],
            price=flight_data_dict['price']
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create multiple bookings
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        for i, passenger in enumerate(passengers_list):
            row = (i // 6) + 1
            col = columns[i % 6]
            seat_number = "{}{}".format(row, col)
            
            booking = Booking(
                flight_id=test_flight.id,
                passenger_name=passenger['passenger_name'],
                passenger_email=passenger['passenger_email'],
                seat_number=seat_number,
                booked_at=datetime.utcnow()
            )
            db.add(booking)
        
        db.commit()
        
        # Call GET /bookings/ endpoint
        response = client.get("/bookings/")
        
        # Assert: Response is successful
        assert response.status_code == 200, \
            "GET /bookings/ must return HTTP 200 status"
        
        bookings = response.json()
        
        # Assert: Correct number of bookings returned
        assert len(bookings) == num_passengers, \
            "GET /bookings/ must return all {} bookings, got {}".format(
                num_passengers, len(bookings)
            )
        
        # Assert: Every booking has complete data
        for i, booking in enumerate(bookings):
            # Check passenger fields
            assert 'passenger_name' in booking, \
                "Booking {} must include 'passenger_name' field".format(i)
            assert 'passenger_email' in booking, \
                "Booking {} must include 'passenger_email' field".format(i)
            assert 'seat_number' in booking, \
                "Booking {} must include 'seat_number' field".format(i)
            assert 'booked_at' in booking, \
                "Booking {} must include 'booked_at' field".format(i)
            
            # Check flight details
            assert 'flight' in booking, \
                "Booking {} must include 'flight' field".format(i)
            
            flight_details = booking['flight']
            required_fields = ['code', 'origin', 'destination', 'departure_time', 
                              'arrival_time', 'price']
            for field in required_fields:
                assert field in flight_details, \
                    "Booking {} flight details must include '{}' field".format(i, field)
            
            # Verify flight data is consistent across all bookings
            assert flight_details['code'] == flight_data_dict['code'], \
                "All bookings must reference the same flight code"
            assert flight_details['origin'] == flight_data_dict['origin'], \
                "All bookings must have consistent flight origin"
            assert flight_details['destination'] == flight_data_dict['destination'], \
                "All bookings must have consistent flight destination"
        
    finally:
        db.close()
        app.dependency_overrides.clear()


@given(st.lists(st.tuples(flight_data(), passenger_data()), min_size=1, max_size=3))
@settings(max_examples=5, deadline=None)
def test_property_multiple_flights_bookings_completeness(flight_passenger_pairs):
    """
    Feature: flight-ticket-booking-system, Property 13: Booking List Response Completeness
    
    Extended Test: Multiple Flights with Bookings
    
    For any set of flights with bookings, GET /bookings/ must return all bookings
    with complete details, correctly associating each booking with its flight.
    
    This verifies that the completeness property holds across multiple flights.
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
        # Create flights and bookings
        expected_bookings = []
        
        for flight_data_dict, passenger_data_dict in flight_passenger_pairs:
            # Create flight
            test_flight = Flight(
                code=flight_data_dict['code'],
                origin=flight_data_dict['origin'],
                destination=flight_data_dict['destination'],
                departure_time=flight_data_dict['departure_time'],
                arrival_time=flight_data_dict['arrival_time'],
                total_seats=flight_data_dict['total_seats'],
                available_seats=flight_data_dict['total_seats'],
                price=flight_data_dict['price']
            )
            db.add(test_flight)
            db.commit()
            db.refresh(test_flight)
            
            # Create booking for this flight
            booking = Booking(
                flight_id=test_flight.id,
                passenger_name=passenger_data_dict['passenger_name'],
                passenger_email=passenger_data_dict['passenger_email'],
                seat_number='1A',
                booked_at=datetime.utcnow()
            )
            db.add(booking)
            db.commit()
            
            expected_bookings.append({
                'passenger_name': passenger_data_dict['passenger_name'],
                'passenger_email': passenger_data_dict['passenger_email'],
                'flight_code': flight_data_dict['code']
            })
        
        # Call GET /bookings/ endpoint
        response = client.get("/bookings/")
        
        # Assert: Response is successful
        assert response.status_code == 200, \
            "GET /bookings/ must return HTTP 200 status"
        
        bookings = response.json()
        
        # Assert: Correct number of bookings returned
        assert len(bookings) == len(expected_bookings), \
            "GET /bookings/ must return all {} bookings, got {}".format(
                len(expected_bookings), len(bookings)
            )
        
        # Assert: Each booking has complete data and correct flight association
        for booking in bookings:
            # Check all required fields are present
            assert 'passenger_name' in booking, \
                "Booking must include 'passenger_name' field"
            assert 'passenger_email' in booking, \
                "Booking must include 'passenger_email' field"
            assert 'seat_number' in booking, \
                "Booking must include 'seat_number' field"
            assert 'booked_at' in booking, \
                "Booking must include 'booked_at' field"
            assert 'flight' in booking, \
                "Booking must include 'flight' field"
            
            # Verify flight details are complete
            flight_details = booking['flight']
            required_fields = ['code', 'origin', 'destination', 'departure_time', 
                              'arrival_time', 'price', 'total_seats', 'available_seats']
            for field in required_fields:
                assert field in flight_details, \
                    "Flight details must include '{}' field".format(field)
            
            # Verify booking is associated with one of our expected flights
            flight_codes = [exp['flight_code'] for exp in expected_bookings]
            assert flight_details['code'] in flight_codes, \
                "Booking must be associated with a valid flight: " \
                "got '{}', expected one of {}".format(
                    flight_details['code'], flight_codes
                )
        
    finally:
        db.close()
        app.dependency_overrides.clear()


if __name__ == "__main__":
    """
    Run the property-based tests.
    
    Usage:
        python test_property_booking_list_response_completeness.py
        
    Or with pytest:
        pytest test_property_booking_list_response_completeness.py -v
    """
    import pytest
    import sys
    
    # Run with pytest
    sys.exit(pytest.main([__file__, '-v', '--tb=short']))
