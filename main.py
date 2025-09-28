#!/usr/bin/env python3
"""
ShopAssist AI - Multi-Agent E-Commerce Support System
Main application launcher
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import fastapi
        import streamlit
        import crewai
        import google.generativeai
        import sqlite3
        print("✅ All requirements are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing requirement: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists"""
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("Please create a .env file with your GEMINI_API_KEY")
        print("Example: GEMINI_API_KEY=your_api_key_here")
        return False
    print("✅ .env file found")
    return True

def init_database():
    """Initialize the database"""
    try:
        from database.init_db import init_database
        init_database()
        print("✅ Database initialized")
        return True
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False

def start_backend():
    """Start the FastAPI backend"""
    print("🚀 Starting FastAPI backend...")
    try:
        subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "backend.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ])
        print("✅ Backend started on http://localhost:8000")
        return True
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return False

def start_frontend():
    """Start the Streamlit frontend"""
    print("🚀 Starting Streamlit frontend...")
    try:
        subprocess.Popen([
            sys.executable, "-m", "streamlit", 
            "run", "frontend/app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
        print("✅ Frontend started on http://localhost:8501")
        return True
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return False

def main():
    """Main application launcher"""
    print("🛍️ ShopAssist AI - Multi-Agent E-Commerce Support System")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        return
    
    # Check environment file
    if not check_env_file():
        return
    
    # Initialize database
    if not init_database():
        return
    
    print("\n🚀 Starting ShopAssist AI...")
    
    # Start backend
    if not start_backend():
        return
    
    # Wait a moment for backend to start
    time.sleep(3)
    
    # Start frontend
    if not start_frontend():
        return
    
    print("\n" + "=" * 60)
    print("🎉 ShopAssist AI is now running!")
    print("📱 Frontend: http://localhost:8501")
    print("🔧 Backend API: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 60)
    print("\nPress Ctrl+C to stop the application")

if __name__ == "__main__":
    try:
        main()
        # Keep the main process running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 ShopAssist AI stopped. Goodbye!")
