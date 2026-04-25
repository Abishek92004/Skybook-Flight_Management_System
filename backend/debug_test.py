from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.models import Base, Flight, Booking
from app.main import app
from app.database import get_db

# Create in-memory test database
engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
Base.metadata.create_all(engine)
print(f"Tables created: {Base.metadata.tables.keys()}")
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# Test direct insert
test_flight = Flight(
    code="DIRECT",
    origin="Test",
    destination="Test2",
    departure_time=datetime(2024, 6, 1, 6, 0, 0),
    arrival_time=datetime(2024, 6, 1, 8, 0, 0),
    total_seats=30,
    available_seats=30,
    price=1000.0
)
db.add(test_flight)
db.commit()
print(f"Direct insert successful: {test_flight.id}")

# Override the get_db dependency
def override_get_db():
    try:
        yield db
    finally:
        pass

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

flight_data = {
    "code": "TEST101",
    "origin": "Chennai",
    "destination": "Mumbai",
    "departure_time": "2024-06-01T06:00:00",
    "arrival_time": "2024-06-01T08:30:00",
    "total_seats": 30,
    "price": 4500.0
}

response = client.post("/flights/", json=flight_data)
print(f"Status: {response.status_code}")
if response.status_code != 200:
    print(f"Error: {response.json()}")
else:
    print(f"Success: {response.json()}")
