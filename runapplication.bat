@echo off
echo ========================================
echo Flight Booking System - Starting Application
echo ========================================
echo.

REM Start backend server in new window
echo [1/3] Starting backend server on port 8000...
start "Flight Booking Backend" cmd /k "cd backend && call venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

REM Wait for backend to start
echo Waiting for backend to initialize...
timeout /t 5 /nobreak >nul
echo.

REM Start frontend dev server in new window
echo [2/3] Starting frontend dev server on port 5173...
start "Flight Booking Frontend" cmd /k "cd frontend && npm run dev"

REM Wait for frontend to start
echo Waiting for frontend to initialize...
timeout /t 5 /nobreak >nul
echo.

REM Open browser
echo [3/3] Opening browser...
start http://localhost:5173

echo.
echo ========================================
echo Application started successfully!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend App: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to close this window (servers will continue running)
pause >nul
