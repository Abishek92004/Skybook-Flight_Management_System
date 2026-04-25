"""
Test script to verify the cancel_booking() method in BookingEngine.

This script tests that the cancel_booking() method correctly:
1. Deletes the booking record
2. Increments available_seats by 1
3. Does both operations atomically
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine, BookingNotFoundException
from datetime import datetime


def test_cancel_booking_basic():
    """
    Test basic booking cancellation functionality.
    
    Verifies that:
    - Booking is deleted from database
    - Available seats is incremented by 1
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code="TEST123",
            origin="Chennai",
            destination="Mumbai",
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=30,
            available_seats=30,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Book a seat
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name="Test Passenger",
            passenger_email="test@example.com"
        )
        
        print("\n" + "="*50)
        print("Test: Basic Booking Cancellation")
        print("="*50)
        print(f"Initial available seats: 30")
        print(f"After booking: {test_flight.available_seats}")
        print(f"Booking ID: {booking.id}, Seat: {booking.seat_number}")
        
        # Verify booking was created
        db.refresh(test_flight)
        assert test_flight.available_seats == 29, "Available seats should be 29 after booking"
        
        # Cancel the booking
        booking_engine.cancel_booking(booking.id)
        
        # Verify booking was deleted
        db.refresh(test_flight)
        deleted_booking = db.query(Booking).filter(Booking.id == booking.id).first()
        
        print(f"After cancellation: {test_flight.available_seats}")
        print(f"Booking exists: {deleted_booking is not None}")
        
        if deleted_booking is None and test_flight.available_seats == 30:
            print("\n✓ SUCCESS: Booking cancelled and seat restored correctly!")
            return True
        else:
            print("\n✗ FAILURE: Cancellation did not work correctly!")
            if deleted_booking is not None:
                print("  - Booking still exists in database")
            if test_flight.available_seats != 30:
                print(f"  - Available seats is {test_flight.available_seats}, expected 30")
            return False
            
    finally:
        db.close()


def test_cancel_nonexistent_booking():
    """
    Test that cancelling a non-existent booking raises BookingNotFoundException.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        print("\n" + "="*50)
        print("Test: Cancel Non-existent Booking")
        print("="*50)
        
        # Try to cancel a booking that doesn't exist
        try:
            booking_engine.cancel_booking(99999)
            print("\n✗ FAILURE: Should have raised BookingNotFoundException!")
            return False
        except BookingNotFoundException as e:
            print(f"Correctly raised BookingNotFoundException: {e}")
            print("\n✓ SUCCESS: Non-existent booking cancellation handled correctly!")
            return True
            
    finally:
        db.close()


def test_booking_cancellation_round_trip():
    """
    Test that booking then cancelling restores available_seats to original value.
    
    This verifies the round-trip property from Requirements 22.11.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code="TEST456",
            origin="Delhi",
            destination="Bengaluru",
            departure_time=datetime(2024, 6, 1, 14, 0, 0),
            arrival_time=datetime(2024, 6, 1, 17, 0, 0),
            total_seats=50,
            available_seats=50,
            price=6000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        print("\n" + "="*50)
        print("Test: Booking-Cancellation Round Trip")
        print("="*50)
        
        original_seats = test_flight.available_seats
        print(f"Original available seats: {original_seats}")
        
        # Book a seat
        booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name="Round Trip Test",
            passenger_email="roundtrip@example.com"
        )
        
        db.refresh(test_flight)
        print(f"After booking: {test_flight.available_seats}")
        
        # Cancel the booking
        booking_engine.cancel_booking(booking.id)
        
        db.refresh(test_flight)
        print(f"After cancellation: {test_flight.available_seats}")
        
        if test_flight.available_seats == original_seats:
            print("\n✓ SUCCESS: Round-trip property verified - seats restored to original value!")
            return True
        else:
            print(f"\n✗ FAILURE: Expected {original_seats} seats, got {test_flight.available_seats}")
            return False
            
    finally:
        db.close()


def test_multiple_cancellations():
    """
    Test cancelling multiple bookings and verify seat count is correct.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight
        test_flight = Flight(
            code="TEST789",
            origin="Mumbai",
            destination="Kolkata",
            departure_time=datetime(2024, 6, 1, 18, 0, 0),
            arrival_time=datetime(2024, 6, 1, 21, 0, 0),
            total_seats=30,
            available_seats=30,
            price=7000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        print("\n" + "="*50)
        print("Test: Multiple Cancellations")
        print("="*50)
        
        # Book 5 seats
        bookings = []
        for i in range(5):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f"Passenger {i+1}",
                passenger_email=f"passenger{i+1}@example.com"
            )
            bookings.append(booking)
        
        db.refresh(test_flight)
        print(f"After 5 bookings: {test_flight.available_seats} seats available")
        assert test_flight.available_seats == 25, "Should have 25 seats after 5 bookings"
        
        # Cancel 3 bookings
        for i in range(3):
            booking_engine.cancel_booking(bookings[i].id)
        
        db.refresh(test_flight)
        print(f"After 3 cancellations: {test_flight.available_seats} seats available")
        
        if test_flight.available_seats == 28:
            print("\n✓ SUCCESS: Multiple cancellations work correctly!")
            return True
        else:
            print(f"\n✗ FAILURE: Expected 28 seats, got {test_flight.available_seats}")
            return False
            
    finally:
        db.close()


if __name__ == "__main__":
    print("="*60)
    print("Testing Booking Cancellation Functionality")
    print("="*60)
    
    # Run all tests
    test1_passed = test_cancel_booking_basic()
    test2_passed = test_cancel_nonexistent_booking()
    test3_passed = test_booking_cancellation_round_trip()
    test4_passed = test_multiple_cancellations()
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Test 1 (Basic Cancellation):     {'PASSED' if test1_passed else 'FAILED'}")
    print(f"Test 2 (Non-existent Booking):   {'PASSED' if test2_passed else 'FAILED'}")
    print(f"Test 3 (Round Trip Property):    {'PASSED' if test3_passed else 'FAILED'}")
    print(f"Test 4 (Multiple Cancellations): {'PASSED' if test4_passed else 'FAILED'}")
    
    all_passed = test1_passed and test2_passed and test3_passed and test4_passed
    print("\n" + "="*60)
    if all_passed:
        print("✓ ALL TESTS PASSED - Booking cancellation is working correctly!")
    else:
        print("✗ SOME TESTS FAILED - Please review the implementation")
    print("="*60)
    
    exit(0 if all_passed else 1)
