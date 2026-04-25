"""
Test fully booked scenario for POST /flights/{id}/book endpoint
"""
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.main import app
from app.database import get_db
from app.models import Flight

client = TestClient(app)

# Create a test flight with only 2 seats
db = next(get_db())
test_flight = Flight(
    code="TEST_FULL",
    origin="Test City A",
    destination="Test City B",
    departure_time=datetime.now() + timedelta(days=1),
    arrival_time=datetime.now() + timedelta(days=1, hours=2),
    total_seats=2,
    available_seats=2,
    price=100.00
)
db.add(test_flight)
db.commit()
db.refresh(test_flight)
flight_id = test_flight.id

print(f"Created test flight with ID: {flight_id}, total_seats: 2")

# Book first seat
print("\n=== Booking seat 1 ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Passenger 1",
        "passenger_email": "passenger1@example.com"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Seat assigned: {data['seat_number']}")
    print(f"Available seats: {data['flight']['available_seats']}")
    print("✓ Booking 1 successful")
else:
    print(f"Error: {response.json()}")
    exit(1)

# Book second seat
print("\n=== Booking seat 2 ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Passenger 2",
        "passenger_email": "passenger2@example.com"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Seat assigned: {data['seat_number']}")
    print(f"Available seats: {data['flight']['available_seats']}")
    print("✓ Booking 2 successful")
else:
    print(f"Error: {response.json()}")
    exit(1)

# Try to book third seat (should fail with 422)
print("\n=== Attempting to book seat 3 (should fail) ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Passenger 3",
        "passenger_email": "passenger3@example.com"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 422:
    error_detail = response.json()['detail']
    print(f"Error message: {error_detail}")
    if error_detail == "Flight is fully booked":
        print("✓ Correct error message returned")
        print("✓ Test passed - HTTP 422 with 'Flight is fully booked'")
    else:
        print(f"✗ Wrong error message. Expected 'Flight is fully booked', got '{error_detail}'")
        exit(1)
else:
    print(f"✗ Wrong status code. Expected 422, got {response.status_code}")
    print(f"Response: {response.json()}")
    exit(1)

# Clean up - delete the test flight
db.delete(test_flight)
db.commit()
db.close()

print("\n" + "="*50)
print("Fully booked test passed! ✓")
print("="*50)
