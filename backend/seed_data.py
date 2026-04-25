"""
Database seed script for Flight Ticket Booking System.
Populates the database with 6 flights connecting Indian cities.
"""

from datetime import datetime, timedelta
from decimal import Decimal
from app.database import SessionLocal, engine
from app.models import Base, Flight


def seed_flights():
    """
    Seed the database with 6 flights connecting Indian cities.
    
    Flight configurations:
    - 6 different routes between Chennai, Mumbai, Delhi, Bengaluru, Hyderabad, Kolkata
    - Seat counts: 30, 50, 80, 100, 120, 150
    - Realistic prices based on distance and demand
    - Realistic flight durations
    """
    
    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if flights already exist
        existing_flights = db.query(Flight).count()
        if existing_flights > 0:
            print(f"Database already contains {existing_flights} flights. Skipping seed.")
            return
        
        # Base date for flights (tomorrow)
        base_date = datetime.now().date() + timedelta(days=1)
        
        # Define 6 flights with Indian cities
        flights_data = [
            {
                "code": "AI101",
                "origin": "Chennai",
                "destination": "Mumbai",
                "departure_time": datetime.combine(base_date, datetime.strptime("06:00", "%H:%M").time()),
                "arrival_time": datetime.combine(base_date, datetime.strptime("08:30", "%H:%M").time()),
                "total_seats": 30,
                "price": Decimal("4500.00")
            },
            {
                "code": "SG202",
                "origin": "Delhi",
                "destination": "Bengaluru",
                "departure_time": datetime.combine(base_date, datetime.strptime("09:00", "%H:%M").time()),
                "arrival_time": datetime.combine(base_date, datetime.strptime("12:00", "%H:%M").time()),
                "total_seats": 50,
                "price": Decimal("5200.00")
            },
            {
                "code": "6E303",
                "origin": "Mumbai",
                "destination": "Kolkata",
                "departure_time": datetime.combine(base_date, datetime.strptime("13:30", "%H:%M").time()),
                "arrival_time": datetime.combine(base_date, datetime.strptime("16:15", "%H:%M").time()),
                "total_seats": 80,
                "price": Decimal("5800.00")
            },
            {
                "code": "UK404",
                "origin": "Hyderabad",
                "destination": "Delhi",
                "departure_time": datetime.combine(base_date, datetime.strptime("14:00", "%H:%M").time()),
                "arrival_time": datetime.combine(base_date, datetime.strptime("16:30", "%H:%M").time()),
                "total_seats": 100,
                "price": Decimal("6100.00")
            },
            {
                "code": "AI505",
                "origin": "Bengaluru",
                "destination": "Chennai",
                "departure_time": datetime.combine(base_date, datetime.strptime("17:00", "%H:%M").time()),
                "arrival_time": datetime.combine(base_date, datetime.strptime("18:00", "%H:%M").time()),
                "total_seats": 120,
                "price": Decimal("3200.00")
            },
            {
                "code": "SG606",
                "origin": "Kolkata",
                "destination": "Hyderabad",
                "departure_time": datetime.combine(base_date, datetime.strptime("19:00", "%H:%M").time()),
                "arrival_time": datetime.combine(base_date, datetime.strptime("21:30", "%H:%M").time()),
                "total_seats": 150,
                "price": Decimal("5500.00")
            }
        ]
        
        # Create flight objects
        flights = []
        for flight_data in flights_data:
            flight = Flight(
                code=flight_data["code"],
                origin=flight_data["origin"],
                destination=flight_data["destination"],
                departure_time=flight_data["departure_time"],
                arrival_time=flight_data["arrival_time"],
                total_seats=flight_data["total_seats"],
                available_seats=flight_data["total_seats"],  # Initially all seats available
                price=flight_data["price"]
            )
            flights.append(flight)
        
        # Add all flights to the database
        db.add_all(flights)
        db.commit()
        
        print(f"Successfully seeded {len(flights)} flights:")
        for flight in flights:
            print(f"  - {flight.code}: {flight.origin} → {flight.destination} "
                  f"({flight.total_seats} seats, ₹{flight.price})")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_flights()
