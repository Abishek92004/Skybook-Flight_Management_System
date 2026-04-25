"""
Manual test script to verify GET /bookings/ endpoint works correctly.
This script can be run while the server is running to test the endpoint.
"""

import requests
from datetime import datetime

BASE_URL = "http://localhost:8000"


def test_get_all_bookings():
    """Test getting all bookings with flight details."""
    print("\n=== Test 1: Get all bookings ===")
    response = requests.get(f"{BASE_URL}/bookings/")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        bookings = response.json()
        print(f"Number of bookings: {len(bookings)}")
        
        if len(bookings) == 0:
            print("No bookings found. Create some bookings first.")
        else:
            for booking in bookings:
                print(f"\n  Booking ID: {booking['id']}")
                print(f"  Passenger: {booking['passenger_name']} ({booking['passenger_email']})")
                print(f"  Seat: {booking['seat_number']}")
                print(f"  Booked at: {booking['booked_at']}")
                print(f"  Flight: {booking['flight']['code']} - {booking['flight']['origin']} → {booking['flight']['destination']}")
                print(f"  Departure: {booking['flight']['departure_time']}")
                print(f"  Price: ₹{booking['flight']['price']}")
                
                # Verify all required fields are present
                assert 'id' in booking, "Missing 'id' field"
                assert 'flight_id' in booking, "Missing 'flight_id' field"
                assert 'passenger_name' in booking, "Missing 'passenger_name' field"
                assert 'passenger_email' in booking, "Missing 'passenger_email' field"
                assert 'seat_number' in booking, "Missing 'seat_number' field"
                assert 'booked_at' in booking, "Missing 'booked_at' field"
                assert 'flight' in booking, "Missing 'flight' field"
                
                # Verify flight details are complete
                flight = booking['flight']
                assert 'code' in flight, "Missing 'code' in flight"
                assert 'origin' in flight, "Missing 'origin' in flight"
                assert 'destination' in flight, "Missing 'destination' in flight"
                assert 'departure_time' in flight, "Missing 'departure_time' in flight"
                assert 'arrival_time' in flight, "Missing 'arrival_time' in flight"
                assert 'total_seats' in flight, "Missing 'total_seats' in flight"
                assert 'available_seats' in flight, "Missing 'available_seats' in flight"
                assert 'price' in flight, "Missing 'price' in flight"
            
            print("\n✓ All bookings have complete information")
            print("✓ All required fields are present")
    else:
        print(f"Error: {response.text}")


def test_booking_response_structure():
    """Test that booking response has the correct structure."""
    print("\n=== Test 2: Verify booking response structure ===")
    response = requests.get(f"{BASE_URL}/bookings/")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        bookings = response.json()
        
        if len(bookings) > 0:
            booking = bookings[0]
            
            # Check booking fields
            required_booking_fields = ['id', 'flight_id', 'passenger_name', 'passenger_email', 'seat_number', 'booked_at', 'flight']
            for field in required_booking_fields:
                assert field in booking, f"Missing required field: {field}"
                print(f"  ✓ {field}: {type(booking[field]).__name__}")
            
            # Check flight fields
            flight = booking['flight']
            required_flight_fields = ['id', 'code', 'origin', 'destination', 'departure_time', 'arrival_time', 'total_seats', 'available_seats', 'price']
            for field in required_flight_fields:
                assert field in flight, f"Missing required flight field: {field}"
                print(f"  ✓ flight.{field}: {type(flight[field]).__name__}")
            
            print("\n✓ Response structure is correct")
        else:
            print("No bookings to verify. Create some bookings first.")
    else:
        print(f"Error: {response.text}")


def create_test_booking():
    """Create a test booking to verify the endpoint works with data."""
    print("\n=== Test 3: Create a test booking ===")
    
    # First, get available flights
    flights_response = requests.get(f"{BASE_URL}/flights/")
    if flights_response.status_code != 200:
        print("Error: Could not fetch flights")
        return
    
    flights = flights_response.json()
    if len(flights) == 0:
        print("Error: No flights available")
        return
    
    # Find a flight with available seats
    available_flight = None
    for flight in flights:
        if flight['available_seats'] > 0:
            available_flight = flight
            break
    
    if not available_flight:
        print("Error: No flights with available seats")
        return
    
    print(f"Found flight: {available_flight['code']} with {available_flight['available_seats']} available seats")
    
    # Create a booking
    booking_data = {
        "passenger_name": "Test User",
        "passenger_email": "test@example.com"
    }
    
    booking_response = requests.post(
        f"{BASE_URL}/flights/{available_flight['id']}/book",
        json=booking_data
    )
    
    if booking_response.status_code == 200:
        booking = booking_response.json()
        print(f"✓ Booking created successfully")
        print(f"  Booking ID: {booking['id']}")
        print(f"  Seat: {booking['seat_number']}")
        
        # Now verify it appears in GET /bookings/
        bookings_response = requests.get(f"{BASE_URL}/bookings/")
        if bookings_response.status_code == 200:
            bookings = bookings_response.json()
            found = False
            for b in bookings:
                if b['id'] == booking['id']:
                    found = True
                    print(f"✓ Booking appears in GET /bookings/ response")
                    break
            
            if not found:
                print("✗ Error: Booking not found in GET /bookings/ response")
        else:
            print(f"Error fetching bookings: {bookings_response.text}")
    else:
        print(f"Error creating booking: {booking_response.text}")


if __name__ == "__main__":
    print("=" * 60)
    print("Manual Test for GET /bookings/ endpoint")
    print("=" * 60)
    print("\nMake sure the server is running on http://localhost:8000")
    print("Run: uvicorn app.main:app --reload")
    print()
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/")
        print(f"✓ Server is running: {response.json()}")
        
        # Run tests
        test_get_all_bookings()
        test_booking_response_structure()
        create_test_booking()
        
        print("\n" + "=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to server at http://localhost:8000")
        print("Please start the server first: uvicorn app.main:app --reload")
    except AssertionError as e:
        print(f"\n✗ Assertion Error: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
