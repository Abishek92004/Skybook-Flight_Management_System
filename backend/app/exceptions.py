"""
Custom exception handlers for the Flight Ticket Booking System.

This module provides centralized error handling with appropriate HTTP status codes
and user-friendly error messages.
"""

import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from app.booking_engine import (
    FlightNotFoundException,
    BookingNotFoundException,
    FlightFullException,
    InvalidSeatException
)

# Configure logging
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


async def flight_not_found_handler(request: Request, exc: FlightNotFoundException):
    """
    Handle FlightNotFoundException with HTTP 404 status.
    
    Returns:
        JSONResponse with status 404 and descriptive error message
    """
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc) if str(exc) else "Flight not found"}
    )


async def booking_not_found_handler(request: Request, exc: BookingNotFoundException):
    """
    Handle BookingNotFoundException with HTTP 404 status.
    
    Returns:
        JSONResponse with status 404 and descriptive error message
    """
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc) if str(exc) else "Booking not found"}
    )


async def flight_full_handler(request: Request, exc: FlightFullException):
    """
    Handle FlightFullException with HTTP 422 status.
    
    Returns:
        JSONResponse with status 422 and "Flight is fully booked" message
    """
    return JSONResponse(
        status_code=422,
        content={"detail": "Flight is fully booked"}
    )


async def invalid_seat_handler(request: Request, exc: InvalidSeatException):
    """
    Handle InvalidSeatException with HTTP 422 status.
    
    Returns:
        JSONResponse with status 422 and descriptive error message
    """
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc) if str(exc) else "Invalid seat"}
    )


async def validation_error_handler(request: Request, exc: ValidationError):
    """
    Handle Pydantic ValidationError with HTTP 400 status.
    
    Returns:
        JSONResponse with status 400 and field-specific validation errors
    """
    return JSONResponse(
        status_code=400,
        content={"detail": exc.errors()}
    )


async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle unexpected exceptions with HTTP 500 status.
    
    Logs the error with full traceback for debugging.
    
    Returns:
        JSONResponse with status 500 and generic error message
    """
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
