from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from datetime import datetime
from app.database import get_db
from app.models import Flight
import math
from app.schemas import FlightResponse, FlightCreate, BookingCreate, BookingResponse, SeatMapResponse
from app.booking_engine import BookingEngine

router = APIRouter(
    prefix="/flights",
    tags=["flights"]
)


@router.get("/", response_model=List[FlightResponse])
def list_flights(
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List all flights with optional filtering by origin, destination, and date.
    
    Query Parameters:
    - origin: Filter flights by origin city
    - destination: Filter flights by destination city
    - date: Filter flights by date (YYYY-MM-DD format, matches departure_time date)
    """
    query = db.query(Flight)
    
    if origin:
        query = query.filter(Flight.origin == origin)
    
    if destination:
        query = query.filter(Flight.destination == destination)
    
    if date:
        # Filter by date part of departure_time
        date_obj = datetime.strptime(date, "%Y-%m-%d").date()
        query = query.filter(func.date(Flight.departure_time) == date_obj)
    
    return query.all()


@router.post("/", response_model=FlightResponse)
def create_flight(
    flight_data: FlightCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new flight.
    
    Request Body:
    - code: Flight code (unique identifier)
    - origin: Origin city
    - destination: Destination city
    - departure_time: Departure datetime
    - arrival_time: Arrival datetime
    - total_seats: Total number of seats (must be positive)
    - price: Flight price (must be positive)
    
    Returns:
    - HTTP 200: Flight created successfully with FlightResponse
    - HTTP 400: Validation errors (invalid data, departure_time >= arrival_time, etc.)
    
    Note: available_seats is automatically initialized to equal total_seats
    """
    # Create new flight instance
    # Initialize available_seats = total_seats as per Requirement 3.3
    new_flight = Flight(
        code=flight_data.code,
        origin=flight_data.origin,
        destination=flight_data.destination,
        departure_time=flight_data.departure_time,
        arrival_time=flight_data.arrival_time,
        total_seats=flight_data.total_seats,
        available_seats=flight_data.total_seats,  # Initialize to total_seats
        price=flight_data.price
    )
    
    try:
        db.add(new_flight)
        db.commit()
        # Refresh to get the ID assigned by the database
        db.refresh(new_flight)
        return new_flight
    except Exception as e:
        db.rollback()
        # Handle database errors (e.g., duplicate code)
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{id}", response_model=FlightResponse)
def get_flight(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific flight by ID.
    
    Path Parameters:
    - id: Flight ID
    
    Returns:
    - HTTP 200: Flight details with FlightResponse
    - HTTP 404: Flight not found
    """
    flight = db.query(Flight).filter(Flight.id == id).first()
    
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    
    return flight


@router.post("/{id}/book", response_model=BookingResponse)
def book_flight(
    id: int,
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):
    """
    Book a seat on a specific flight.
    
    Path Parameters:
    - id: Flight ID
    
    Request Body:
    - passenger_name: Name of the passenger (required, min length 1)
    - passenger_email: Email of the passenger (required, valid email format)
    
    Returns:
    - HTTP 200: Booking successful with BookingResponse including assigned seat_number
    - HTTP 404: Flight not found
    - HTTP 422: Flight is fully booked (no seats available)
    - HTTP 400: Validation errors (invalid passenger details)
    
    Requirements: 4.1, 4.2, 4.6, 14.2, 14.5, 14.6
    """
    # Initialize booking engine
    booking_engine = BookingEngine(db)
    
    # Call BookingEngine.book_seat() with flight_id and passenger details
    # Exceptions are handled by centralized exception handlers
    booking = booking_engine.book_seat(
        flight_id=id,
        passenger_name=booking_data.passenger_name,
        passenger_email=booking_data.passenger_email
    )
    
    # Return BookingResponse with HTTP 200 including assigned seat_number
    return booking



@router.get("/{id}/seats", response_model=SeatMapResponse)
def get_seat_map(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Get the seat map for a specific flight showing booked and available seats.
    
    Path Parameters:
    - id: Flight ID
    
    Returns:
    - HTTP 200: Seat map with flight_id, total_seats, available_seats, rows, columns, and booked_seats array
    - HTTP 404: Flight not found
    
    Requirements: 7.1, 7.2, 7.3, 7.4
    """
    # Fetch flight by ID
    flight = db.query(Flight).filter(Flight.id == id).first()
    
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")
    
    # Query all bookings for the flight to get booked seat numbers
    booked_seats = [booking.seat_number for booking in flight.bookings]
    
    # Calculate rows = ceil(total_seats / 6)
    rows = math.ceil(flight.total_seats / 6)
    
    # Return SeatMapResponse with all required fields
    return SeatMapResponse(
        flight_id=flight.id,
        total_seats=flight.total_seats,
        available_seats=flight.available_seats,
        rows=rows,
        columns=["A", "B", "C", "D", "E", "F"],
        booked_seats=booked_seats
    )
