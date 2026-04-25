"""
Test script to verify the sequential seat assignment algorithm.

This script tests that the _calculate_next_seat() method in BookingEngine
correctly assigns seats in the order: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, ...
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine
from datetime import datetime


def test_sequential_seat_assignment():
    """
    Test that seats are assigned sequentially in the correct order.
    
    Expected sequence: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, 2C, 2D, 2E, 2F, 3A, ...
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with 30 seats (5 rows)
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
        
        # Expected seat sequence for first 12 bookings (2 full rows)
        expected_seats = [
            "1A", "1B", "1C", "1D", "1E", "1F",
            "2A", "2B", "2C", "2D", "2E", "2F"
        ]
        
        # Make 12 bookings and verify seat assignment order
        actual_seats = []
        for i in range(12):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f"Passenger {i+1}",
                passenger_email=f"passenger{i+1}@example.com"
            )
            actual_seats.append(booking.seat_number)
            print(f"Booking {i+1}: Assigned seat {booking.seat_number}")
        
        # Verify the sequence matches expected
        print("\n" + "="*50)
        print("Verification Results:")
        print("="*50)
        print(f"Expected seats: {expected_seats}")
        print(f"Actual seats:   {actual_seats}")
        
        if actual_seats == expected_seats:
            print("\n✓ SUCCESS: Sequential seat assignment is working correctly!")
            print("  Seats are assigned in the correct order: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, ...")
            return True
        else:
            print("\n✗ FAILURE: Seat assignment order is incorrect!")
            for i, (expected, actual) in enumerate(zip(expected_seats, actual_seats)):
                if expected != actual:
                    print(f"  Booking {i+1}: Expected {expected}, got {actual}")
            return False
            
    finally:
        db.close()


def test_seat_assignment_with_gaps():
    """
    Test that seat assignment fills gaps when bookings are cancelled.
    
    This verifies that the algorithm correctly identifies the first available seat
    even when there are gaps in the sequence.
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
            total_seats=18,
            available_seats=18,
            price=6000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Book first 6 seats (row 1)
        bookings = []
        for i in range(6):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f"Passenger {i+1}",
                passenger_email=f"passenger{i+1}@example.com"
            )
            bookings.append(booking)
        
        print("\n" + "="*50)
        print("Test: Seat Assignment with Gaps")
        print("="*50)
        print("Initial bookings: 1A, 1B, 1C, 1D, 1E, 1F")
        
        # Manually create a booking for seat 2B (skipping 2A)
        # This simulates a scenario where 2A might have been cancelled
        manual_booking = Booking(
            flight_id=test_flight.id,
            passenger_name="Manual Booking",
            passenger_email="manual@example.com",
            seat_number="2B",
            booked_at=datetime.utcnow()
        )
        db.add(manual_booking)
        test_flight.available_seats -= 1
        db.commit()
        
        print("Manually booked: 2B (creating a gap at 2A)")
        
        # Now book another seat - it should assign 2A (the gap)
        next_booking = booking_engine.book_seat(
            flight_id=test_flight.id,
            passenger_name="Next Passenger",
            passenger_email="next@example.com"
        )
        
        print(f"Next booking assigned: {next_booking.seat_number}")
        
        if next_booking.seat_number == "2A":
            print("\n✓ SUCCESS: Algorithm correctly fills gaps in seat sequence!")
            return True
        else:
            print(f"\n✗ FAILURE: Expected 2A, but got {next_booking.seat_number}")
            return False
            
    finally:
        db.close()


def test_seat_calculation_edge_cases():
    """
    Test edge cases for seat calculation.
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create a test flight with exactly 6 seats (1 row)
        test_flight = Flight(
            code="SMALL01",
            origin="Mumbai",
            destination="Delhi",
            departure_time=datetime(2024, 6, 1, 18, 0, 0),
            arrival_time=datetime(2024, 6, 1, 20, 0, 0),
            total_seats=6,
            available_seats=6,
            price=4000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        print("\n" + "="*50)
        print("Test: Edge Case - Single Row (6 seats)")
        print("="*50)
        
        # Book all 6 seats
        seats = []
        for i in range(6):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f"Passenger {i+1}",
                passenger_email=f"passenger{i+1}@example.com"
            )
            seats.append(booking.seat_number)
        
        expected = ["1A", "1B", "1C", "1D", "1E", "1F"]
        print(f"Expected: {expected}")
        print(f"Actual:   {seats}")
        
        if seats == expected:
            print("\n✓ SUCCESS: Single row seat assignment works correctly!")
            return True
        else:
            print("\n✗ FAILURE: Single row seat assignment is incorrect!")
            return False
            
    finally:
        db.close()


if __name__ == "__main__":
    print("="*60)
    print("Testing Sequential Seat Assignment Algorithm")
    print("="*60)
    
    # Run all tests
    test1_passed = test_sequential_seat_assignment()
    test2_passed = test_seat_assignment_with_gaps()
    test3_passed = test_seat_calculation_edge_cases()
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Test 1 (Sequential Assignment): {'PASSED' if test1_passed else 'FAILED'}")
    print(f"Test 2 (Gap Filling):            {'PASSED' if test2_passed else 'FAILED'}")
    print(f"Test 3 (Edge Cases):             {'PASSED' if test3_passed else 'FAILED'}")
    
    all_passed = test1_passed and test2_passed and test3_passed
    print("\n" + "="*60)
    if all_passed:
        print("✓ ALL TESTS PASSED - Sequential seat assignment is working correctly!")
    else:
        print("✗ SOME TESTS FAILED - Please review the implementation")
    print("="*60)
    
    exit(0 if all_passed else 1)
