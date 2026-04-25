"""
Manual test script to verify GET /flights/ endpoint works correctly.
This script can be run while the server is running to test the endpoint.
"""

import requests
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"


def test_get_all_flights():
    """Test getting all flights without filters."""
    print("\n=== Test 1: Get all flights ===")
    response = requests.get(f"{BASE_URL}/flights/")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        flights = response.json()
        print(f"Number of flights: {len(flights)}")
        for flight in flights:
            print(f"  - {flight['code']}: {flight['origin']} → {flight['destination']}")
    else:
        print(f"Error: {response.text}")


def test_filter_by_origin():
    """Test filtering flights by origin."""
    print("\n=== Test 2: Filter by origin='Chennai' ===")
    response = requests.get(f"{BASE_URL}/flights/?origin=Chennai")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        flights = response.json()
        print(f"Number of flights from Chennai: {len(flights)}")
        for flight in flights:
            print(f"  - {flight['code']}: {flight['origin']} → {flight['destination']}")
            assert flight['origin'] == 'Chennai', f"Expected origin='Chennai', got '{flight['origin']}'"
        print("✓ All flights have origin='Chennai'")
    else:
        print(f"Error: {response.text}")


def test_filter_by_destination():
    """Test filtering flights by destination."""
    print("\n=== Test 3: Filter by destination='Mumbai' ===")
    response = requests.get(f"{BASE_URL}/flights/?destination=Mumbai")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        flights = response.json()
        print(f"Number of flights to Mumbai: {len(flights)}")
        for flight in flights:
            print(f"  - {flight['code']}: {flight['origin']} → {flight['destination']}")
            assert flight['destination'] == 'Mumbai', f"Expected destination='Mumbai', got '{flight['destination']}'"
        print("✓ All flights have destination='Mumbai'")
    else:
        print(f"Error: {response.text}")


def test_filter_by_date():
    """Test filtering flights by date."""
    # Use tomorrow's date (same as seed data)
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    print(f"\n=== Test 4: Filter by date='{tomorrow}' ===")
    response = requests.get(f"{BASE_URL}/flights/?date={tomorrow}")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        flights = response.json()
        print(f"Number of flights on {tomorrow}: {len(flights)}")
        for flight in flights:
            departure_date = datetime.fromisoformat(flight['departure_time']).date()
            print(f"  - {flight['code']}: {flight['origin']} → {flight['destination']} at {flight['departure_time']}")
            assert departure_date.isoformat() == tomorrow, f"Expected date='{tomorrow}', got '{departure_date}'"
        print(f"✓ All flights are on {tomorrow}")
    else:
        print(f"Error: {response.text}")


def test_combined_filters():
    """Test combining multiple filters."""
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    print(f"\n=== Test 5: Combined filters (origin='Chennai', destination='Mumbai', date='{tomorrow}') ===")
    response = requests.get(f"{BASE_URL}/flights/?origin=Chennai&destination=Mumbai&date={tomorrow}")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        flights = response.json()
        print(f"Number of matching flights: {len(flights)}")
        for flight in flights:
            print(f"  - {flight['code']}: {flight['origin']} → {flight['destination']}")
            assert flight['origin'] == 'Chennai'
            assert flight['destination'] == 'Mumbai'
        print("✓ All flights match all filters")
    else:
        print(f"Error: {response.text}")


if __name__ == "__main__":
    print("=" * 60)
    print("Manual Test for GET /flights/ endpoint")
    print("=" * 60)
    print("\nMake sure the server is running on http://localhost:8000")
    print("Run: uvicorn app.main:app --reload")
    print()
    
    try:
        # Check if server is running
        response = requests.get(f"{BASE_URL}/")
        print(f"✓ Server is running: {response.json()}")
        
        # Run tests
        test_get_all_flights()
        test_filter_by_origin()
        test_filter_by_destination()
        test_filter_by_date()
        test_combined_filters()
        
        print("\n" + "=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to server at http://localhost:8000")
        print("Please start the server first: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n✗ Error: {e}")
