# Task 6.6 Implementation: GET /flights/{id}/seats Endpoint

## Summary
Successfully implemented the GET /flights/{id}/seats endpoint for retrieving seat map data.

## Implementation Details

### 1. Endpoint Location
- **File**: `backend/app/routes/flights.py`
- **Route**: `GET /flights/{id}/seats`
- **Response Model**: `SeatMapResponse`

### 2. Functionality Implemented

The endpoint performs the following operations:

1. **Fetch flight by ID**: Queries the database for the flight with the given ID
2. **Query bookings**: Retrieves all bookings for the flight to get booked seat numbers
3. **Calculate rows**: Uses `math.ceil(total_seats / 6)` to determine the number of rows
4. **Return seat map data**: Returns a `SeatMapResponse` with:
   - `flight_id`: The flight's ID
   - `total_seats`: Total number of seats on the flight
   - `available_seats`: Number of available (unbooked) seats
   - `rows`: Number of rows (calculated as ceil(total_seats / 6))
   - `columns`: Array of column letters ["A", "B", "C", "D", "E", "F"]
   - `booked_seats`: Array of seat numbers that are already booked

### 3. Error Handling

- **HTTP 404**: Returned when the flight with the specified ID is not found
- Error message: "Flight not found"

### 4. Requirements Validated

This implementation satisfies the following requirements:

- **Requirement 7.1**: Return seat map showing all seats
  - ✓ Returns complete seat map data structure
  
- **Requirement 7.2**: Indicate which seats are booked and which are available
  - ✓ Returns `booked_seats` array with all booked seat numbers
  - ✓ Returns `available_seats` count
  
- **Requirement 7.3**: Organize seats in columns A through F
  - ✓ Returns `columns` array: ["A", "B", "C", "D", "E", "F"]
  
- **Requirement 7.4**: Calculate number of rows based on total_seats / 6
  - ✓ Uses `math.ceil(total_seats / 6)` for row calculation

### 5. Code Changes

#### Modified Files:
1. `backend/app/routes/flights.py`
   - Added import for `math` module
   - Added import for `SeatMapResponse` schema
   - Added `get_seat_map()` endpoint function

#### Schema (Already Existed):
The `SeatMapResponse` schema was already defined in `backend/app/schemas.py`:
```python
class SeatMapResponse(BaseModel):
    flight_id: int
    total_seats: int
    available_seats: int
    rows: int
    columns: List[str]
    booked_seats: List[str]
    
    model_config = ConfigDict(from_attributes=True)
```

### 6. Implementation Code

```python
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
```

### 7. Testing

Created test files:
- `test_seat_map_endpoint.py`: Comprehensive pytest test suite
- `test_seat_map_simple.py`: Simple standalone test
- `manual_test_seat_map.py`: Manual test using requests library (requires running server)

Test coverage includes:
- ✓ Seat map for flight with no bookings
- ✓ Seat map for flight with some bookings
- ✓ Row calculation for different seat counts (30, 50, 80, 100, 120, 150)
- ✓ HTTP 404 for non-existent flight
- ✓ Fully booked flight scenario

### 8. Example Response

For a flight with 30 seats and 3 bookings:

```json
{
  "flight_id": 1,
  "total_seats": 30,
  "available_seats": 27,
  "rows": 5,
  "columns": ["A", "B", "C", "D", "E", "F"],
  "booked_seats": ["1A", "1B", "2C"]
}
```

### 9. Verification

- ✓ No syntax errors (verified with getDiagnostics)
- ✓ Follows existing code patterns in the project
- ✓ Proper error handling with HTTP 404
- ✓ Complete documentation in docstring
- ✓ Implements all required functionality from task description

## Status: COMPLETE

All requirements for Task 6.6 have been successfully implemented.
