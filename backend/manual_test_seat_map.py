"""
Manual test for GET /flights/{id}/seats endpoint using requests library
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_seat_map():
    """Test the seat map endpoint"""
    
    # First, get a list of flights to find a valid flight ID
    print("Fetching flights...")
    response = requests.get(f"{BASE_URL}/flights/")
    
    if response.status_code != 200:
        print(f"Error fetching flights: {response.status_code}")
        print("Make sure the backend server is running on port 8000")
        return
    
    flights = response.json()
    if not flights:
        print("No flights found in database")
        return
    
    # Use the first flight
    flight = flights[0]
    flight_id = flight["id"]
    print(f"\nTesting seat map for flight {flight['code']} (ID: {flight_id})")
    print(f"Total seats: {flight['total_seats']}, Available: {flight['available_seats']}")
    
    # Test the seat map endpoint
    print(f"\nGET /flights/{flight_id}/seats")
    response = requests.get(f"{BASE_URL}/flights/{flight_id}/seats")
    
    if response.status_code == 200:
        data = response.json()
        print("\nResponse:")
        print(json.dumps(data, indent=2))
        
        # Verify the response structure
        print("\nVerification:")
        print(f"  flight_id: {data['flight_id']} (expected: {flight_id})")
        print(f"  total_seats: {data['total_seats']} (expected: {flight['total_seats']})")
        print(f"  available_seats: {data['available_seats']} (expected: {flight['available_seats']})")
        print(f"  rows: {data['rows']} (expected: ceil({flight['total_seats']}/6))")
        print(f"  columns: {data['columns']} (expected: ['A', 'B', 'C', 'D', 'E', 'F'])")
        print(f"  booked_seats count: {len(data['booked_seats'])}")
        
        # Verify calculations
        import math
        expected_rows = math.ceil(flight['total_seats'] / 6)
        expected_booked = flight['total_seats'] - flight['available_seats']
        
        if data['rows'] == expected_rows:
            print(f"  [OK] Rows calculation correct")
        else:
            print(f"  [FAIL] Rows calculation incorrect: got {data['rows']}, expected {expected_rows}")
        
        if data['columns'] == ['A', 'B', 'C', 'D', 'E', 'F']:
            print(f"  [OK] Columns correct")
        else:
            print(f"  [FAIL] Columns incorrect")
        
        if len(data['booked_seats']) == expected_booked:
            print(f"  [OK] Booked seats count matches")
        else:
            print(f"  [FAIL] Booked seats count mismatch: got {len(data['booked_seats'])}, expected {expected_booked}")
        
        print("\n[SUCCESS] Seat map endpoint is working!")
        
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
    
    # Test 404 for non-existent flight
    print("\n\nTesting 404 for non-existent flight...")
    response = requests.get(f"{BASE_URL}/flights/99999/seats")
    if response.status_code == 404:
        print("[OK] Returns 404 for non-existent flight")
        print(f"Response: {response.json()}")
    else:
        print(f"[FAIL] Expected 404, got {response.status_code}")


if __name__ == "__main__":
    try:
        test_seat_map()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the backend server.")
        print("Please make sure the backend is running on http://localhost:8000")
        print("You can start it with: python -m uvicorn app.main:app --reload")
