"""
SkyBook Flight Booking System Data Models
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, EmailStr


class FlightCreate(BaseModel):
    """Schema for creating a new flight"""
    code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    total_seats: int
    price: Decimal


class Flight(BaseModel):
    """Flight response model"""
    id: int
    code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    total_seats: int
    available_seats: int
    price: Decimal


class BookingCreate(BaseModel):
    """Schema for creating a new booking"""
    passenger_name: str
    passenger_email: EmailStr


class Booking(BaseModel):
    """Booking response model"""
    id: int
    flight_id: int
    passenger_name: str
    passenger_email: str
    seat_number: str
    booked_at: datetime
    flight: Optional[Flight] = None


class SeatMapResponse(BaseModel):
    """Seat map response model"""
    flight_id: int
    total_seats: int
    available_seats: int
    rows: int
    columns: list
    booked_seats: list