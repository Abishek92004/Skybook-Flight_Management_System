# SkyBook - Fly Beyond Limits ✈️

A premium full-stack flight booking application with real-time seat availability, visual seat selection, and digital boarding passes.

## Overview

**SkyBook** provides a complete premium flight booking experience with:
- **Real-time seat availability** updates during booking
- **Visual seat selection** with interactive seat map
- **Digital boarding passes** with QR codes
- **Premium glassmorphism UI** with smooth animations and hover effects
- **Auto-generated Python SDK** for programmatic API access

## Architecture

### Technology Stack

**Backend:**
- FastAPI (Python 3.11+)
- SQLAlchemy ORM
- Alembic migrations
- SQLite database with WAL mode
- Pydantic v2 for validation

**Frontend:**
- React 18 with premium glassmorphism design
- Vite for fast development
- TailwindCSS with custom premium animations
- Recharts for data visualization
- QR code generation with download functionality

**Testing:**
- pytest with Hypothesis (property-based testing)
- Vitest with React Testing Library

### System Components

```
┌─────────────────┐
│  SkyBook React  │ (Port 5173)
│  Premium UI     │
└────────┬────────┘
         │
         │ HTTP/REST
         │
┌────────▼────────┐
│  FastAPI Backend│ (Port 8000)
│  Booking Engine │
└────────┬────────┘
         │
         │ SQLAlchemy ORM
         │
┌────────▼────────┐
│ SQLite Database │
│   WAL Mode      │
└─────────────────┘
```

## Features

### For Travelers
- Search flights by origin, destination, and date
- View real-time seat availability
- Select seats visually from interactive seat map
- Book tickets with passenger details
- Download digital boarding pass with QR code
- View and cancel bookings
- See 7-day price trends

### For Developers
- RESTful API with OpenAPI documentation
- Auto-generated Python SDK
- Comprehensive test suite (unit + property-based)
- Atomic booking transactions (no overbooking)
- Sequential seat assignment (1A, 1B, 1C...)

## Quick Start

### Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- npm or yarn

### Setup (Windows)

1. Clone the repository and navigate to the project directory:
```bash
cd flight-booking-system
```

2. Run the setup script:
```bash
setupdev.bat
```

This will:
- Create a Python virtual environment
- Install backend dependencies
- Run database migrations
- Seed the database with sample flights
- Install frontend dependencies

### Running the Application

Simply run:
```bash
runapplication.bat
```

This will:
- Start the backend server on port 8000
- Start the frontend dev server on port 5173
- Automatically open your browser to http://localhost:5173

### Manual Setup (Linux/Mac)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python seed_data.py
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Documentation

Once the backend is running, visit:
- **Interactive API Docs:** http://localhost:8000/docs
- **OpenAPI Spec:** http://localhost:8000/openapi.json

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/flights/` | List all flights (with optional filters) |
| POST | `/flights/` | Create a new flight |
| GET | `/flights/{id}` | Get flight details |
| POST | `/flights/{id}/book` | Book a seat on a flight |
| GET | `/flights/{id}/seats` | Get seat map for a flight |
| GET | `/bookings/` | List all bookings |
| DELETE | `/bookings/{id}` | Cancel a booking |

### Example: Book a Flight

```bash
curl -X POST "http://localhost:8000/flights/1/book" \
  -H "Content-Type: application/json" \
  -d '{
    "passenger_name": "Rajesh Kumar",
    "passenger_email": "rajesh@example.com"
  }'
```

Response:
```json
{
  "id": 1,
  "flight_id": 1,
  "passenger_name": "Rajesh Kumar",
  "passenger_email": "rajesh@example.com",
  "seat_number": "1A",
  "booked_at": "2024-02-01T10:30:45",
  "flight": {
    "id": 1,
    "code": "AI101",
    "origin": "Chennai",
    "destination": "Mumbai",
    "available_seats": 29,
    "price": 4500.00
  }
}
```

## Python SDK

The system includes an auto-generated Python SDK for programmatic access.

### Generating the SDK

1. Ensure the backend is running
2. Install OpenAPI Generator CLI
3. Run:
```bash
openapi-generator-cli generate \
  -i http://localhost:8000/openapi.json \
  -g python \
  -o flight_sdk \
  --package-name flight_sdk
```

### Using the SDK

```python
from flight_sdk import ApiClient, Configuration, FlightsApi
from flight_sdk.models import BookingCreate

# Configure client
config = Configuration(host="http://localhost:8000")
client = ApiClient(config)
flights_api = FlightsApi(client)

# List flights
flights = flights_api.flights_get(origin="Chennai")

# Book a seat
booking_data = BookingCreate(
    passenger_name="John Doe",
    passenger_email="john@example.com"
)
booking = flights_api.flights_id_book_post(id=1, booking_create=booking_data)
print(f"Booked seat {booking.seat_number}")
```

See `sdk_demo.py` for more examples.

## Testing

### Backend Tests

Run all tests:
```bash
cd backend
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html --cov-report=term
```

Run property-based tests only:
```bash
pytest -k "property"
```

### Frontend Tests

Run all tests:
```bash
cd frontend
npm test
```

Run with coverage:
```bash
npm run test:coverage
```

## Project Structure

```
flight-booking-system/
├── backend/
│   ├── alembic/              # Database migrations
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── database.py       # Database configuration
│   │   ├── booking_engine.py # Atomic booking logic
│   │   └── routes/           # API endpoints
│   ├── tests/                # Backend tests
│   ├── seed_data.py          # Database seeding
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main application
│   │   ├── components/       # React components
│   │   ├── services/         # API client
│   │   └── styles/           # CSS and styling
│   ├── package.json          # Node dependencies
│   └── vite.config.js        # Vite configuration
├── flight_sdk/               # Auto-generated Python SDK
├── setupdev.bat              # Setup script
├── runapplication.bat        # Run script
└── README.md                 # This file
```

## Key Features Explained

### Atomic Booking Transactions

The system uses database-level transaction isolation to prevent overbooking:
- `SELECT ... FOR UPDATE` locks the flight row during booking
- Available seats check and decrement happen atomically
- Either the booking succeeds completely or fails completely (no partial state)

### Sequential Seat Assignment

Seats are assigned in a predictable order:
- 6 seats per row (columns A-F)
- Order: 1A, 1B, 1C, 1D, 1E, 1F, 2A, 2B, 2C...
- Algorithm finds the first unbooked seat in sequence

### Real-Time Availability

The frontend polls the backend every 5 seconds while the booking modal is open:
- Updates available seat count in real-time
- Disables booking button if flight becomes full
- Visual pulsing indicator shows active polling

### Premium Glassmorphism UI

Modern premium design with:
- Deep space gradient background with animated orbs
- Glass cards with advanced backdrop blur effects
- Electric blue and purple premium color scheme
- Smooth hover animations and micro-interactions
- Premium button effects with shimmer animations
- Interactive elements with scale and glow effects

## Sample Data

The system seeds 6 flights with Indian cities:
- Chennai ↔ Mumbai (30 seats)
- Delhi ↔ Bengaluru (50 seats)
- Hyderabad ↔ Kolkata (80 seats)
- Mumbai ↔ Delhi (100 seats)
- Bengaluru ↔ Chennai (120 seats)
- Kolkata ↔ Hyderabad (150 seats)

## Troubleshooting

### Backend won't start
- Ensure Python 3.11+ is installed: `python --version`
- Check if port 8000 is available
- Verify virtual environment is activated
- Run migrations: `alembic upgrade head`

### Frontend won't start
- Ensure Node.js 18+ is installed: `node --version`
- Delete `node_modules` and run `npm install` again
- Check if port 5173 is available

### Database errors
- Delete `backend/flight_booking.db` and run migrations again
- Ensure SQLite is available on your system

### Tests failing
- Ensure all dependencies are installed
- Check that test database is using in-memory SQLite
- Run tests with verbose output: `pytest -v`

## Contributing

This is a demonstration project. For production use, consider:
- Adding authentication and authorization
- Implementing rate limiting
- Using PostgreSQL instead of SQLite
- Adding Redis for caching
- Implementing WebSocket for real-time updates
- Adding payment integration
- Implementing email notifications

## License

This project is for educational purposes.

## Support

For issues or questions, please refer to the API documentation at http://localhost:8000/docs when the backend is running.
