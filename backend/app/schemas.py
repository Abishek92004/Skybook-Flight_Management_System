from pydantic import BaseModel, Field, EmailStr, ConfigDict, model_validator
from datetime import datetime
from decimal import Decimal
from typing import Optional, List


class FlightCreate(BaseModel):
    code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    total_seats: int = Field(gt=0)
    price: Decimal = Field(gt=0)
    
    @model_validator(mode='after')
    def validate_times(self):
        if self.departure_time >= self.arrival_time:
            raise ValueError("departure_time must be before arrival_time")
        return self


class FlightResponse(BaseModel):
    id: int
    code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    total_seats: int
    available_seats: int
    price: Decimal
    
    model_config = ConfigDict(from_attributes=True)


class BookingCreate(BaseModel):
    passenger_name: str = Field(min_length=1)
    passenger_email: EmailStr


class BookingResponse(BaseModel):
    id: int
    flight_id: int
    passenger_name: str
    passenger_email: str
    seat_number: str
    booked_at: datetime
    flight: FlightResponse
    
    model_config = ConfigDict(from_attributes=True)


class SeatMapResponse(BaseModel):
    flight_id: int
    total_seats: int
    available_seats: int
    rows: int
    columns: List[str]
    booked_seats: List[str]
    
    model_config = ConfigDict(from_attributes=True)
