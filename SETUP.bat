@echo off
REM Setup script for Virtual Interior Designer
REM This script configures Razorpay credentials and starts the application

echo.
echo ============================================
echo Virtual Interior Designer - Setup Script
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo [1/4] Installing Python dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
cd ..
echo [DONE] Dependencies installed successfully

echo.
echo [2/4] MongoDB Connection Check...
echo Ensure MongoDB is running on localhost:27017
echo You can start MongoDB with: mongod
echo.
pause

echo.
echo [3/4] Configuring Razorpay Credentials...
echo.
echo You need to set environment variables for Razorpay API keys:
echo.
echo IMPORTANT: Get your API keys from https://dashboard.razorpay.com
echo.
echo Option A - Set environment variables in PowerShell (Recommended):
echo -----------
echo $env:RAZORPAY_KEY_ID="your_key_id_here"
echo $env:RAZORPAY_KEY_SECRET="your_key_secret_here"
echo.
echo Option B - Create a .env file in backend/ folder:
echo -----------
echo RAZORPAY_KEY_ID=your_key_id_here
echo RAZORPAY_KEY_SECRET=your_key_secret_here
echo.
pause

echo.
echo [4/4] Ready to start!
echo.
echo Next steps:
echo 1. Set your Razorpay API keys (see above)
echo 2. Update frontend/pricing.html with your Razorpay Key ID (around line 211)
echo 3. Start MongoDB: mongod
echo 4. Start the Flask backend: python backend/app.py
echo 5. Open http://localhost:5000 or use the frontend files
echo.
echo For detailed setup instructions, see PAYMENT_SETUP.md
echo.
pause
