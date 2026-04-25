"""
Comprehensive test for sequential seat assignment algorithm.

This test verifies Requirement 4.4:
"WHEN a seat is booked, THE Booking_Engine SHALL assign a Seat_Number in 
sequential order (1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B...)"
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, Flight, Booking
from app.booking_engine import BookingEngine
from datetime import datetime


def generate_expected_seat_sequence(num_seats):
    """
    Generate the expected seat sequence for a given number of seats.
    
    Args:
        num_seats: Number of seats to generate
        
    Returns:
        List of seat numbers in expected order
    """
    columns = ['A', 'B', 'C', 'D', 'E', 'F']
    seats = []
    for i in range(num_seats):
        row = (i // 6) + 1
        col = columns[i % 6]
        seats.append(f"{row}{col}")
    return seats


def test_flight_with_size(total_seats, num_bookings):
    """
    Test seat assignment for a flight of given size.
    
    Args:
        total_seats: Total number of seats on the flight
        num_bookings: Number of bookings to make
        
    Returns:
        bool: True if test passed, False otherwise
    """
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create test flight
        test_flight = Flight(
            code=f"TEST{total_seats}",
            origin="Chennai",
            destination="Mumbai",
            departure_time=datetime(2024, 6, 1, 10, 0, 0),
            arrival_time=datetime(2024, 6, 1, 12, 0, 0),
            total_seats=total_seats,
            available_seats=total_seats,
            price=5000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Generate expected sequence
        expected_seats = generate_expected_seat_sequence(num_bookings)
        
        # Make bookings
        actual_seats = []
        for i in range(num_bookings):
            booking = booking_engine.book_seat(
                flight_id=test_flight.id,
                passenger_name=f"Passenger {i+1}",
                passenger_email=f"passenger{i+1}@example.com"
            )
            actual_seats.append(booking.seat_number)
        
        # Verify
        success = actual_seats == expected_seats
        
        if not success:
            print(f"\n✗ FAILED for {total_seats} seats, {num_bookings} bookings:")
            print(f"  Expected: {expected_seats}")
            print(f"  Actual:   {actual_seats}")
            for i, (exp, act) in enumerate(zip(expected_seats, actual_seats)):
                if exp != act:
                    print(f"  Mismatch at booking {i+1}: expected {exp}, got {act}")
        
        return success
        
    finally:
        db.close()


def test_all_flight_sizes():
    """
    Test seat assignment for all flight sizes mentioned in the requirements.
    
    Requirements specify flights with: 30, 50, 80, 100, 120, and 150 seats.
    """
    print("="*60)
    print("Comprehensive Seat Assignment Test")
    print("Testing all flight sizes from requirements")
    print("="*60)
    
    # Test configurations: (total_seats, num_bookings_to_test)
    test_configs = [
        (30, 30),   # 5 rows, test all seats
        (50, 25),   # 8.33 rows, test partial
        (80, 40),   # 13.33 rows, test half
        (100, 50),  # 16.67 rows, test half
        (120, 60),  # 20 rows, test half
        (150, 75),  # 25 rows, test half
    ]
    
    results = []
    
    for total_seats, num_bookings in test_configs:
        print(f"\nTesting flight with {total_seats} seats ({num_bookings} bookings)...")
        passed = test_flight_with_size(total_seats, num_bookings)
        results.append((total_seats, num_bookings, passed))
        
        if passed:
            print(f"  ✓ PASSED: All {num_bookings} seats assigned correctly")
        else:
            print(f"  ✗ FAILED: Seat assignment incorrect")
    
    # Summary
    print("\n" + "="*60)
    print("Test Results Summary")
    print("="*60)
    
    all_passed = True
    for total_seats, num_bookings, passed in results:
        status = "PASSED" if passed else "FAILED"
        symbol = "✓" if passed else "✗"
        print(f"{symbol} {total_seats} seats ({num_bookings} bookings): {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("Sequential seat assignment works correctly for all flight sizes!")
    else:
        print("✗ SOME TESTS FAILED")
        print("Please review the seat assignment algorithm.")
    print("="*60)
    
    return all_passed


def test_specific_sequence_examples():
    """
    Test specific examples from the requirements to ensure exact sequence.
    """
    print("\n" + "="*60)
    print("Testing Specific Sequence Examples")
    print("="*60)
    
    # Create in-memory test database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Create test flight
        test_flight = Flight(
            code="SEQ001",
            origin="Delhi",
            destination="Bengaluru",
            departure_time=datetime(2024, 6, 1, 14, 0, 0),
            arrival_time=datetime(2024, 6, 1, 17, 0, 0),
            total_seats=24,  # 4 complete rows
            available_seats=24,
            price=6000.0
        )
        db.add(test_flight)
        db.commit()
        db.refresh(test_flight)
        
        # Create booking engine
        booking_engine = BookingEngine(db)
        
        # Test cases with specific expected seats
        test_cases = [
            (1, "1A"),   # First booking
            (2, "1B"),   # Second booking
            (6, "1F"),   # Last seat of first row
            (7, "2A"),   # First seat of second row
            (12, "2F"),  # Last seat of second row
            (13, "3A"),  # First seat of third row
            (18, "3F"),  # Last seat of third row
            (19, "4A"),  # First seat of fourth row
            (24, "4F"),  # Last seat (24th booking)
        ]
        
        print("\nMaking bookings and verifying specific positions:")
        all_correct = True
        
        for booking_num, expected_seat in test_cases:
            # Make bookings up to this number
            while db.query(Booking).filter(Booking.flight_id == test_flight.id).count() < booking_num:
                current_count = db.query(Booking).filter(Booking.flight_id == test_flight.id).count()
                booking = booking_engine.book_seat(
                    flight_id=test_flight.id,
                    passenger_name=f"Passenger {current_count + 1}",
                    passenger_email=f"passenger{current_count + 1}@example.com"
                )
            
            # Get the booking at this position
            actual_booking = db.query(Booking).filter(
                Booking.flight_id == test_flight.id
            ).order_by(Booking.id).offset(booking_num - 1).first()
            
            actual_seat = actual_booking.seat_number
            is_correct = actual_seat == expected_seat
            
            symbol = "✓" if is_correct else "✗"
            print(f"  {symbol} Booking #{booking_num}: Expected {expected_seat}, Got {actual_seat}")
            
            if not is_correct:
                all_correct = False
        
        print("\n" + "="*60)
        if all_correct:
            print("✓ All specific sequence examples are correct!")
        else:
            print("✗ Some specific sequence examples failed!")
        print("="*60)
        
        return all_correct
        
    finally:
        db.close()


if __name__ == "__main__":
    print("\n" + "="*70)
    print(" COMPREHENSIVE SEQUENTIAL SEAT ASSIGNMENT TEST")
    print(" Validating Requirement 4.4")
    print("="*70)
    
    # Run all tests
    test1_passed = test_all_flight_sizes()
    test2_passed = test_specific_sequence_examples()
    
    # Final summary
    print("\n" + "="*70)
    print("FINAL TEST SUMMARY")
    print("="*70)
    print(f"Flight Size Tests:       {'PASSED ✓' if test1_passed else 'FAILED ✗'}")
    print(f"Specific Sequence Tests: {'PASSED ✓' if test2_passed else 'FAILED ✗'}")
    
    all_passed = test1_passed and test2_passed
    
    print("\n" + "="*70)
    if all_passed:
        print("✓✓✓ ALL COMPREHENSIVE TESTS PASSED ✓✓✓")
        print("\nThe sequential seat assignment algorithm correctly implements")
        print("Requirement 4.4: Seats are assigned in the order:")
        print("1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, 2C, 2D, 2E, 2F, 3A, ...")
        print("\nThe algorithm works correctly for all flight sizes:")
        print("30, 50, 80, 100, 120, and 150 seats")
    else:
        print("✗✗✗ SOME TESTS FAILED ✗✗✗")
        print("\nPlease review the seat assignment algorithm implementation.")
    print("="*70)
    
    exit(0 if all_passed else 1)
