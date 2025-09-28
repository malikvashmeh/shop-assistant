#!/bin/bash

# Production startup script for ShopAssist AI
echo "🚀 Starting ShopAssist AI in production mode..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "🗄️ Initializing database..."
python3 database/init_db.py

# Start backend
echo "🔧 Starting backend server..."
python3 backend/main.py &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Start frontend
echo "🎨 Starting frontend..."
streamlit run frontend/app.py --server.port 8501 --server.address 0.0.0.0 &
FRONTEND_PID=$!

echo "✅ ShopAssist AI is running!"
echo "🔗 Backend: http://localhost:8000"
echo "🔗 Frontend: http://localhost:8501"
echo "📊 Health check: http://localhost:8000/health"

# Function to cleanup on exit
cleanup() {
    echo "🛑 Shutting down ShopAssist AI..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

# Trap SIGINT and SIGTERM
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
