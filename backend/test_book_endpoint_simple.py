"""
Simple manual test for POST /flights/{id}/book endpoint
"""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from app.models import Base, Flight, Booking
from app.main import app
from app.database import get_db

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

# Create a test flight
flight = Flight(
    code="TEST123",
    origin="New York",
    destination="Los Angeles",
    departure_time=datetime.now() + timedelta(days=1),
    arrival_time=datetime.now() + timedelta(days=1, hours=5),
    total_seats=6,
    available_seats=6,
    price=299.99
)
db.add(flight)
db.commit()
db.refresh(flight)
flight_id = flight.id

print(f"Created test flight with ID: {flight_id}")

# Test 1: Successful booking
print("\n=== Test 1: Successful booking ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "John Doe",
        "passenger_email": "john@example.com"
    }
)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert data["seat_number"] == "1A", f"Expected seat 1A, got {data['seat_number']}"
print("✓ Test 1 passed")

# Test 2: Book another seat
print("\n=== Test 2: Book second seat ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Jane Smith",
        "passenger_email": "jane@example.com"
    }
)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 200
data = response.json()
assert data["seat_number"] == "1B", f"Expected seat 1B, got {data['seat_number']}"
print("✓ Test 2 passed")

# Test 3: Book all remaining seats
print("\n=== Test 3: Book remaining seats ===")
for i in range(4):  # Book seats 1C, 1D, 1E, 1F
    response = client.post(
        f"/flights/{flight_id}/book",
        json={
            "passenger_name": f"Passenger {i+3}",
            "passenger_email": f"passenger{i+3}@example.com"
        }
    )
    assert response.status_code == 200
    print(f"Booked seat: {response.json()['seat_number']}")
print("✓ Test 3 passed")

# Test 4: Try to book when fully booked (should return 422)
print("\n=== Test 4: Fully booked flight ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Extra Passenger",
        "passenger_email": "extra@example.com"
    }
)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
assert response.json()["detail"] == "Flight is fully booked"
print("✓ Test 4 passed")

# Test 5: Non-existent flight (should return 404)
print("\n=== Test 5: Non-existent flight ===")
response = client.post(
    "/flights/99999/book",
    json={
        "passenger_name": "John Doe",
        "passenger_email": "john@example.com"
    }
)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 404, f"Expected 404, got {response.status_code}"
assert response.json()["detail"] == "Flight not found"
print("✓ Test 5 passed")

# Test 6: Invalid email (should return 422)
print("\n=== Test 6: Invalid email validation ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "John Doe",
        "passenger_email": "invalid-email"
    }
)
print(f"Status Code: {response.status_code}")
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
print("✓ Test 6 passed")

print("\n" + "="*50)
print("All tests passed! ✓")
print("="*50)
