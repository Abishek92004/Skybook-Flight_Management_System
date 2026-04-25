from sqlalchemy.orm import Session
from datetime import datetime
from app.models import Flight, Booking


class FlightNotFoundException(Exception):
    """Raised when a flight ID doesn't exist"""
    pass


class FlightFullException(Exception):
    """Raised when attempting to book a fully booked flight"""
    pass


class BookingNotFoundException(Exception):
    """Raised when a booking ID doesn't exist"""
    pass


class InvalidSeatException(Exception):
    """Raised when seat number is invalid"""
    pass


class BookingEngine:
    """
    Core booking engine that ensures atomic booking operations with proper seat assignment.
    
    Uses database-level locking (SELECT FOR UPDATE) to prevent race conditions and overbooking.
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def book_seat(
        self, 
        flight_id: int, 
        passenger_name: str, 
        passenger_email: str
    ) -> Booking:
        """
        Atomically book a seat on a flight.
        
        Algorithm:
        1. Start database transaction
        2. Lock flight row with FOR UPDATE
        3. Check available_seats > 0
        4. Calculate next seat number sequentially
        5. Create booking record
        6. Decrement available_seats
        7. Commit transaction
        
        Args:
            flight_id: ID of the flight to book
            passenger_name: Name of the passenger
            passenger_email: Email of the passenger
            
        Returns:
            Booking: The created booking with assigned seat number
            
        Raises:
            FlightFullException: If no seats available
            FlightNotFoundException: If flight doesn't exist
        """
        try:
            # Lock the flight row for update to prevent concurrent modifications
            flight = self.db.query(Flight).filter(
                Flight.id == flight_id
            ).with_for_update().first()
            
            if not flight:
                raise FlightNotFoundException(f"Flight {flight_id} not found")
            
            # Check if seats are available
            if flight.available_seats <= 0:
                raise FlightFullException()
            
            # Calculate next seat number
            seat_number = self._calculate_next_seat(flight)
            
            # Create booking record
            booking = Booking(
                flight_id=flight_id,
                passenger_name=passenger_name,
                passenger_email=passenger_email,
                seat_number=seat_number,
                booked_at=datetime.utcnow()
            )
            self.db.add(booking)
            
            # Decrement available seats
            flight.available_seats -= 1
            
            # Commit transaction atomically
            self.db.commit()
            self.db.refresh(booking)
            
            return booking
            
        except Exception as e:
            # Rollback on any error
            self.db.rollback()
            raise
    
    def cancel_booking(self, booking_id: int) -> None:
        """
        Atomically cancel a booking and restore seat availability.
        
        Algorithm:
        1. Start database transaction
        2. Fetch booking with flight (lock flight row)
        3. Delete booking record
        4. Increment flight's available_seats
        5. Commit transaction
        
        Args:
            booking_id: ID of the booking to cancel
            
        Raises:
            BookingNotFoundException: If booking doesn't exist
        """
        try:
            # Fetch the booking and lock the associated flight row
            booking = self.db.query(Booking).filter(
                Booking.id == booking_id
            ).first()
            
            if not booking:
                raise BookingNotFoundException(f"Booking {booking_id} not found")
            
            # Lock the flight row for update
            flight = self.db.query(Flight).filter(
                Flight.id == booking.flight_id
            ).with_for_update().first()
            
            if not flight:
                raise FlightNotFoundException(f"Flight {booking.flight_id} not found")
            
            # Delete the booking record
            self.db.delete(booking)
            
            # Increment available seats
            flight.available_seats += 1
            
            # Commit transaction atomically
            self.db.commit()
            
        except Exception as e:
            # Rollback on any error
            self.db.rollback()
            raise
    
    def _calculate_next_seat(self, flight: Flight) -> str:
        """
        Calculate the next sequential seat number.
        
        Algorithm:
        1. Query all booked seats for the flight
        2. Generate expected sequence: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B...
        3. Find first seat not in booked list
        4. Return seat number
        
        Seat Layout: 6 seats per row (A, B, C, D, E, F)
        
        Args:
            flight: The flight to calculate seat for
            
        Returns:
            str: The next available seat number (e.g., "1A", "2C")
        """
        # Get all booked seats for this flight
        booked_seats = {
            booking.seat_number 
            for booking in self.db.query(Booking)
                .filter(Booking.flight_id == flight.id)
                .all()
        }
        
        # Generate seat sequence
        columns = ['A', 'B', 'C', 'D', 'E', 'F']
        
        for seat_index in range(flight.total_seats):
            row = (seat_index // 6) + 1
            col = columns[seat_index % 6]
            seat_number = f"{row}{col}"
            
            if seat_number not in booked_seats:
                return seat_number
        
        # Should never reach here if available_seats > 0
        raise InvalidSeatException("No available seats found")
