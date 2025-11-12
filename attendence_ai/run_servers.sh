#!/bin/bash

# Script to run backend and frontend on separate ports
# Backend API: Port 8000
# Frontend: Port 5000

echo "=========================================="
echo "Starting Attendance AI Servers"
echo "=========================================="
echo ""
echo "Backend API will run on: http://localhost:8000"
echo "Frontend will run on: http://localhost:5000"
echo ""
echo "Press CTRL+C to stop both servers"
echo "=========================================="
echo ""

# Kill any existing processes on these ports
lsof -ti:5000 | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Start backend API on port 8000 (in background)
echo "🚀 Starting BACKEND API server on port 8000..."
PORT=8000 MODE=api python3 app.py > backend.log 2>&1 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 2

# Start frontend on port 5000 (in background)
echo "🚀 Starting FRONTEND server on port 5000..."
PORT=5000 MODE=full python3 app.py > frontend.log 2>&1 &
FRONTEND_PID=$!

echo ""
echo "✅ Both servers started!"
echo "   Backend API: http://localhost:8000/api/*"
echo "   Frontend: http://localhost:5000"
echo ""
echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "Logs:"
echo "   Backend: tail -f backend.log"
echo "   Frontend: tail -f frontend.log"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Stopping servers..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    echo "Servers stopped."
    exit 0
}

# Trap CTRL+C
trap cleanup SIGINT SIGTERM

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID

