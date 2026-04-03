@echo off
REM Virtual Interior Designer - Quick Start Script

echo.
echo ============================================
echo  Virtual Interior Designer - Starting...
echo ============================================
echo.

REM Check if MongoDB is running
echo Checking MongoDB connection...
netstat -an | findstr "27017" >nul
if %errorlevel% neq 0 (
    echo WARNING: MongoDB not running on port 27017
    echo Please start MongoDB before continuing
    echo.
    pause
)

REM Navigate to project directory
cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

echo.
echo ✅ Virtual environment activated!
echo.
echo Starting Flask Backend on http://localhost:5000
echo.

REM Start Flask server
cd backend
python app.py
