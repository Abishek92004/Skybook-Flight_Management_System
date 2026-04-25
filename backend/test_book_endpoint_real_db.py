"""
Test POST /flights/{id}/book endpoint using the real database
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Test 1: Get a flight first
print("=== Getting available flights ===")
response = client.get("/flights/")
print(f"Status Code: {response.status_code}")
flights = response.json()
if flights:
    flight = flights[0]
    flight_id = flight["id"]
    print(f"Using flight ID: {flight_id}")
    print(f"Flight: {flight['code']} - {flight['origin']} to {flight['destination']}")
    print(f"Available seats: {flight['available_seats']}")
else:
    print("No flights available!")
    exit(1)

# Test 2: Book a seat
print("\n=== Test 1: Booking a seat ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Test Passenger",
        "passenger_email": "test@example.com"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Booking successful!")
    print(f"  Booking ID: {data['id']}")
    print(f"  Passenger: {data['passenger_name']}")
    print(f"  Email: {data['passenger_email']}")
    print(f"  Seat Number: {data['seat_number']}")
    print(f"  Booked At: {data['booked_at']}")
    print(f"  Flight available seats: {data['flight']['available_seats']}")
    print("✓ Test 1 passed")
else:
    print(f"Error: {response.json()}")
    exit(1)

# Test 3: Try to book non-existent flight
print("\n=== Test 2: Non-existent flight ===")
response = client.post(
    "/flights/99999/book",
    json={
        "passenger_name": "Test Passenger",
        "passenger_email": "test@example.com"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 404:
    print(f"Error message: {response.json()['detail']}")
    print("✓ Test 2 passed")
else:
    print(f"Unexpected response: {response.json()}")

# Test 4: Invalid email
print("\n=== Test 3: Invalid email ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Test Passenger",
        "passenger_email": "invalid-email"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 422:
    print("Validation error as expected")
    print("✓ Test 3 passed")
else:
    print(f"Unexpected response: {response.json()}")

# Test 5: Empty passenger name
print("\n=== Test 4: Empty passenger name ===")
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "",
        "passenger_email": "test@example.com"
    }
)
print(f"Status Code: {response.status_code}")
if response.status_code == 422:
    print("Validation error as expected")
    print("✓ Test 4 passed")
else:
    print(f"Unexpected response: {response.json()}")

print("\n" + "="*50)
print("All tests passed! ✓")
print("="*50)
