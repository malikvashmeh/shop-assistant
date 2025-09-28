#!/bin/bash

echo "��️ ShopAssist AI - Multi-Agent E-Commerce Support System"
echo "=========================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

# Install requirements
echo "📦 Installing requirements..."
pip3 install -r requirements.txt

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Creating from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your GEMINI_API_KEY"
    echo "   Example: GEMINI_API_KEY=your_api_key_here"
    exit 1
fi

# Initialize database
echo "🗄️ Initializing database..."
python3 database/init_db.py

# Start the application
echo "🚀 Starting ShopAssist AI..."
python3 main.py
