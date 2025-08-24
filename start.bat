@echo off
echo 🚀 Starting AI Sentiment Analyzer...

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed. Please install Node.js 16 or higher.
    pause
    exit /b 1
)

echo ⚠️  Make sure MongoDB is running before continuing.
echo   You can install and run MongoDB locally or use MongoDB Atlas.
echo   Update the MONGODB_URI in backend\.env accordingly.
echo.

echo 📦 Setting up backend...
cd backend

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install backend dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Start backend in background
echo 🔧 Starting Flask backend...
start "Backend" cmd /c "python app.py"

REM Wait for backend to start
timeout /t 5 /nobreak >nul

echo 📦 Setting up frontend...
cd ..\frontend

REM Install frontend dependencies
echo Installing Node.js dependencies...
call npm install

REM Start frontend
echo 🎨 Starting React frontend...
start "Frontend" cmd /c "npm start"

echo.
echo ✅ Application started successfully!
echo.
echo 🔗 Frontend: http://localhost:3000
echo 🔗 Backend API: http://localhost:5000
echo 📊 API Documentation: http://localhost:5000
echo.
echo The application is now running in separate windows.
echo Close the terminal windows to stop the services.
echo.
pause
