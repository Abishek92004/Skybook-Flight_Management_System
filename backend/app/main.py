from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from app.database import get_db
from app.routes import flights, bookings
from app.booking_engine import (
    FlightNotFoundException,
    BookingNotFoundException,
    FlightFullException,
    InvalidSeatException
)
from app.exceptions import (
    flight_not_found_handler,
    booking_not_found_handler,
    flight_full_handler,
    invalid_seat_handler,
    validation_error_handler,
    general_exception_handler
)

app = FastAPI(
    title="Flight Ticket Booking System",
    version="1.0.0",
    description="API for flight search and booking"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"]
)

# Register exception handlers
app.add_exception_handler(FlightNotFoundException, flight_not_found_handler)
app.add_exception_handler(BookingNotFoundException, booking_not_found_handler)
app.add_exception_handler(FlightFullException, flight_full_handler)
app.add_exception_handler(InvalidSeatException, invalid_seat_handler)
app.add_exception_handler(ValidationError, validation_error_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Register routers
app.include_router(flights.router)
app.include_router(bookings.router)

@app.get("/")
def read_root():
    return {"message": "Flight Ticket Booking System API"}
