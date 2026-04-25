"""
Test for DELETE /bookings/{id} endpoint using the real database

**Validates: Requirements 5.1, 5.3**

This test verifies that the DELETE /bookings/{id} endpoint correctly cancels bookings
and returns appropriate status codes.
"""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

print("="*60)
print("Testing DELETE /bookings/{id} Endpoint")
print("="*60)

# Test 1: Create a booking first, then delete it
print("\n=== Test 1: Delete existing booking ===")

# Get a flight
response = client.get("/flights/")
if response.status_code != 200 or not response.json():
    print("ERROR: No flights available for testing")
    exit(1)

flight = response.json()[0]
flight_id = flight["id"]
initial_available_seats = flight["available_seats"]
print(f"Using flight ID: {flight_id}")
print(f"Initial available seats: {initial_available_seats}")

# Create a booking
response = client.post(
    f"/flights/{flight_id}/book",
    json={
        "passenger_name": "Test Passenger",
        "passenger_email": "test@example.com"
    }
)

if response.status_code != 200:
    print(f"ERROR: Failed to create booking: {response.json()}")
    exit(1)

booking = response.json()
booking_id = booking["id"]
seat_number = booking["seat_number"]
print(f"Created booking ID: {booking_id}, Seat: {seat_number}")
print(f"Available seats after booking: {booking['flight']['available_seats']}")

# Now delete the booking
response = client.delete(f"/bookings/{booking_id}")
print(f"DELETE Status Code: {response.status_code}")

if response.status_code == 200:
    print(f"Response: {response.json()}")
    
    # Verify the booking is deleted by trying to get all bookings
    response = client.get("/bookings/")
    bookings = response.json()
    booking_exists = any(b["id"] == booking_id for b in bookings)
    
    if not booking_exists:
        print("✓ Booking successfully deleted")
    else:
        print("✗ ERROR: Booking still exists after deletion")
        exit(1)
    
    # Verify available_seats incremented
    response = client.get(f"/flights/{flight_id}")
    updated_flight = response.json()
    print(f"Available seats after cancellation: {updated_flight['available_seats']}")
    
    if updated_flight['available_seats'] == initial_available_seats:
        print("✓ Available seats correctly restored")
    else:
        print(f"✗ ERROR: Expected {initial_available_seats} seats, got {updated_flight['available_seats']}")
        exit(1)
    
    print("✓ Test 1 passed")
else:
    print(f"✗ ERROR: {response.json()}")
    exit(1)

# Test 2: Try to delete non-existent booking
print("\n=== Test 2: Delete non-existent booking ===")
response = client.delete("/bookings/99999")
print(f"Status Code: {response.status_code}")

if response.status_code == 404:
    print(f"Error message: {response.json()['detail']}")
    print("✓ Test 2 passed")
else:
    print(f"✗ ERROR: Expected 404, got {response.status_code}")
    exit(1)

# Test 3: Delete multiple bookings and verify seat restoration
print("\n=== Test 3: Delete multiple bookings ===")

# Get current available seats
response = client.get(f"/flights/{flight_id}")
flight = response.json()
initial_seats = flight["available_seats"]
print(f"Initial available seats: {initial_seats}")

# Create 3 bookings
booking_ids = []
for i in range(3):
    response = client.post(
        f"/flights/{flight_id}/book",
        json={
            "passenger_name": f"Passenger {i+1}",
            "passenger_email": f"passenger{i+1}@example.com"
        }
    )
    if response.status_code == 200:
        booking_ids.append(response.json()["id"])
        print(f"Created booking {i+1}: ID {booking_ids[-1]}")
    else:
        print(f"✗ ERROR: Failed to create booking {i+1}")
        exit(1)

# Verify seats decreased
response = client.get(f"/flights/{flight_id}")
flight = response.json()
print(f"Available seats after 3 bookings: {flight['available_seats']}")

if flight['available_seats'] == initial_seats - 3:
    print("✓ Seats correctly decremented")
else:
    print(f"✗ ERROR: Expected {initial_seats - 3} seats, got {flight['available_seats']}")
    exit(1)

# Delete all bookings
for i, booking_id in enumerate(booking_ids):
    response = client.delete(f"/bookings/{booking_id}")
    if response.status_code == 200:
        print(f"Deleted booking {i+1}")
    else:
        print(f"✗ ERROR: Failed to delete booking {i+1}")
        exit(1)

# Verify seats restored
response = client.get(f"/flights/{flight_id}")
flight = response.json()
print(f"Available seats after cancellations: {flight['available_seats']}")

if flight['available_seats'] == initial_seats:
    print("✓ All seats correctly restored")
    print("✓ Test 3 passed")
else:
    print(f"✗ ERROR: Expected {initial_seats} seats, got {flight['available_seats']}")
    exit(1)

print("\n" + "="*60)
print("✓ ALL TESTS PASSED")
print("="*60)
