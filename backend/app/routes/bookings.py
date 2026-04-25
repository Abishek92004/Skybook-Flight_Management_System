from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.database import get_db
from app.schemas import BookingResponse
from app.models import Booking
from app.booking_engine import BookingEngine

router = APIRouter(
    prefix="/bookings",
    tags=["bookings"]
)


@router.get("/", response_model=List[BookingResponse])
def list_bookings(
    db: Session = Depends(get_db)
):
    """
    List all bookings with flight details.
    
    Returns:
    - HTTP 200: List of all bookings with complete flight information
    
    Requirements: 6.1, 6.2, 6.3
    """
    bookings = db.query(Booking).options(joinedload(Booking.flight)).all()
    return bookings


@router.delete("/{id}")
def cancel_booking(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Cancel a booking and restore seat availability.
    
    Path Parameters:
    - id: Booking ID
    
    Returns:
    - HTTP 200: Booking cancelled successfully
    - HTTP 404: Booking not found
    
    Requirements: 5.1, 5.3
    """
    booking_engine = BookingEngine(db)
    # Exceptions are handled by centralized exception handlers
    booking_engine.cancel_booking(id)
    return {"message": "Booking cancelled successfully"}
