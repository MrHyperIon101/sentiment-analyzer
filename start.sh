#!/bin/bash

echo "🚀 Starting AI Sentiment Analyzer..."

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16 or higher."
    exit 1
fi

# Check if MongoDB is running
if ! pgrep -x "mongod" > /dev/null; then
    echo "⚠️  MongoDB is not running. Please start MongoDB."
    echo "   You can install and run MongoDB locally or use MongoDB Atlas."
    echo "   Update the MONGODB_URI in backend/.env accordingly."
fi

echo "📦 Setting up backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install backend dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Start backend in background
echo "🔧 Starting Flask backend..."
python app.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

echo "📦 Setting up frontend..."
cd ../frontend

# Install frontend dependencies
echo "Installing Node.js dependencies..."
npm install

# Start frontend
echo "🎨 Starting React frontend..."
npm start &
FRONTEND_PID=$!

echo ""
echo "✅ Application started successfully!"
echo ""
echo "🔗 Frontend: http://localhost:3000"
echo "🔗 Backend API: http://localhost:5000"
echo "📊 API Documentation: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop all services"

# Function to cleanup processes on exit
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "👋 Services stopped. Goodbye!"
    exit
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for user to stop
wait
