@echo off
echo ========================================
echo Flight Booking System - Development Setup
echo ========================================
echo.

REM Navigate to backend directory
cd backend

echo [1/5] Creating Python virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo Virtual environment created successfully!
echo.

echo [2/5] Installing backend dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install backend dependencies
    pause
    exit /b 1
)
echo Backend dependencies installed successfully!
echo.

echo [3/5] Running database migrations...
alembic upgrade head
if errorlevel 1 (
    echo ERROR: Failed to run migrations
    pause
    exit /b 1
)
echo Database migrations completed successfully!
echo.

echo [4/5] Seeding database with initial flight data...
python seed_data.py
if errorlevel 1 (
    echo ERROR: Failed to seed database
    pause
    exit /b 1
)
echo Database seeded successfully!
echo.

REM Navigate to frontend directory
cd ..\frontend

echo [5/5] Installing frontend dependencies...
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
)
echo Frontend dependencies installed successfully!
echo.

cd ..

echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To run the application, execute: runapplication.bat
echo.
pause
