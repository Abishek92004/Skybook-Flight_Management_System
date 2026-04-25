"""
SkyBook Flight Booking System API Client
"""

import requests
from typing import List, Optional, Dict, Any
from .models import Flight, Booking, FlightCreate, BookingCreate


class FlightBookingClient:
    """Main API client for SkyBook Flight Booking System"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[Any, Any]:
        """Make HTTP request to API"""
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    
    # Flight operations
    def list_flights(self, origin: Optional[str] = None, 
                    destination: Optional[str] = None, 
                    date: Optional[str] = None) -> List[Flight]:
        """List all flights with optional filtering"""
        params = {}
        if origin:
            params['origin'] = origin
        if destination:
            params['destination'] = destination
        if date:
            params['date'] = date
        
        data = self._request('GET', '/flights/', params=params)
        return [Flight(**flight) for flight in data]
    
    def get_flight(self, flight_id: int) -> Flight:
        """Get a specific flight by ID"""
        data = self._request('GET', f'/flights/{flight_id}')
        return Flight(**data)
    
    def create_flight(self, flight_data: FlightCreate) -> Flight:
        """Create a new flight"""
        data = self._request('POST', '/flights/', json=flight_data.dict())
        return Flight(**data)
    
    def book_flight(self, flight_id: int, booking_data: BookingCreate) -> Booking:
        """Book a seat on a flight"""
        data = self._request('POST', f'/flights/{flight_id}/book', json=booking_data.dict())
        return Booking(**data)
    
    def get_seat_map(self, flight_id: int) -> Dict[str, Any]:
        """Get seat map for a flight"""
        return self._request('GET', f'/flights/{flight_id}/seats')
    
    # Booking operations
    def list_bookings(self) -> List[Booking]:
        """List all bookings"""
        data = self._request('GET', '/bookings/')
        return [Booking(**booking) for booking in data]
    
    def cancel_booking(self, booking_id: int) -> Dict[str, str]:
        """Cancel a booking"""
        return self._request('DELETE', f'/bookings/{booking_id}')


class FlightsApi:
    """Flights API operations (OpenAPI Generator compatible interface)"""
    
    def __init__(self, client: FlightBookingClient):
        self.client = client
    
    def flights_get(self, origin=None, destination=None, date=None):
        """List flights"""
        return self.client.list_flights(origin, destination, date)
    
    def flights_post(self, flight_create):
        """Create flight"""
        return self.client.create_flight(flight_create)
    
    def flights_id_get(self, id):
        """Get flight by ID"""
        return self.client.get_flight(id)
    
    def flights_id_book_post(self, id, booking_create):
        """Book flight"""
        return self.client.book_flight(id, booking_create)
    
    def flights_id_seats_get(self, id):
        """Get seat map"""
        return self.client.get_seat_map(id)


class BookingsApi:
    """Bookings API operations (OpenAPI Generator compatible interface)"""
    
    def __init__(self, client: FlightBookingClient):
        self.client = client
    
    def bookings_get(self):
        """List bookings"""
        return self.client.list_bookings()
    
    def bookings_id_delete(self, id):
        """Cancel booking"""
        return self.client.cancel_booking(id)