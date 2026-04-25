"""
SkyBook Flight Booking System SDK Demo
Demonstrates usage of the Python SDK
"""

from flight_sdk import FlightBookingClient, FlightsApi, BookingsApi
from flight_sdk.models import FlightCreate, BookingCreate
from datetime import datetime, timedelta
from decimal import Decimal


def main():
    """Demonstrate SDK usage"""
    
    # Initialize client
    client = FlightBookingClient("http://localhost:8000")
    
    # Initialize API classes (OpenAPI Generator style)
    flights_api = FlightsApi(client)
    bookings_api = BookingsApi(client)
    
    print("🛫 SkyBook Flight Booking System SDK Demo")
    print("=" * 50)
    
    try:
        # 1. List all flights
        print("\n1. Listing all flights:")
        flights = client.list_flights()
        for flight in flights[:3]:  # Show first 3
            print(f"   {flight.code}: {flight.origin} → {flight.destination} "
                  f"(₹{flight.price}, {flight.available_seats} seats)")
        
        if flights:
            # 2. Get specific flight details
            flight = flights[0]
            print(f"\n2. Flight details for {flight.code}:")
            flight_details = client.get_flight(flight.id)
            print(f"   Departure: {flight_details.departure_time}")
            print(f"   Arrival: {flight_details.arrival_time}")
            print(f"   Available seats: {flight_details.available_seats}")
            
            # 3. Get seat map
            print(f"\n3. Seat map for {flight.code}:")
            seat_map = client.get_seat_map(flight.id)
            print(f"   Total seats: {seat_map['total_seats']}")
            print(f"   Booked seats: {seat_map['booked_seats']}")
            
            # 4. Book a seat (using OpenAPI Generator style API)
            print(f"\n4. Booking a seat on {flight.code}:")
            booking_data = BookingCreate(
                passenger_name="John Doe",
                passenger_email="john.doe@example.com"
            )
            
            try:
                booking = flights_api.flights_id_book_post(flight.id, booking_data)
                print(f"   ✅ Booking successful!")
                print(f"   Booking ID: {booking.id}")
                print(f"   Seat: {booking.seat_number}")
                print(f"   Passenger: {booking.passenger_name}")
                
                # 5. List bookings
                print(f"\n5. Current bookings:")
                bookings = bookings_api.bookings_get()
                for booking in bookings[-3:]:  # Show last 3
                    print(f"   {booking.flight.code}: {booking.passenger_name} "
                          f"(Seat {booking.seat_number})")
                
                # 6. Cancel the booking we just made
                print(f"\n6. Cancelling booking {booking.id}:")
                result = bookings_api.bookings_id_delete(booking.id)
                print(f"   ✅ {result.get('message', 'Booking cancelled successfully')}")
                
            except Exception as e:
                print(f"   ❌ Booking failed: {e}")
        
        # 7. Create a new flight (if needed)
        print(f"\n7. Creating a new flight:")
        tomorrow = datetime.now() + timedelta(days=1)
        new_flight_data = FlightCreate(
            code="SDK001",
            origin="Mumbai",
            destination="Goa",
            departure_time=tomorrow.replace(hour=14, minute=0, second=0, microsecond=0),
            arrival_time=tomorrow.replace(hour=15, minute=30, second=0, microsecond=0),
            total_seats=50,
            price=Decimal("3500.00")
        )
        
        try:
            new_flight = client.create_flight(new_flight_data)
            print(f"   ✅ Flight created: {new_flight.code}")
            print(f"   Route: {new_flight.origin} → {new_flight.destination}")
            print(f"   Price: ₹{new_flight.price}")
        except Exception as e:
            print(f"   ℹ️  Flight creation skipped: {e}")
        
        print(f"\n🎉 SDK Demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("Make sure the SkyBook backend is running on http://localhost:8000")


if __name__ == "__main__":
    main()