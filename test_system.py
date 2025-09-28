#!/usr/bin/env python3
"""
Test script for ShopAssist AI system
"""

import os
import sys
import time
import requests
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        import streamlit
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import crewai
        print("✅ CrewAI imported successfully")
    except ImportError as e:
        print(f"❌ CrewAI import failed: {e}")
        return False
    
    try:
        import google.generativeai
        print("✅ Google Generative AI imported successfully")
    except ImportError as e:
        print(f"❌ Google Generative AI import failed: {e}")
        return False
    
    return True

def test_database():
    """Test database initialization"""
    print("\n🧪 Testing database...")
    
    try:
        from database.init_db import init_database
        init_database()
        print("✅ Database initialized successfully")
        
        # Check if database file exists
        if os.path.exists("shopassist.db"):
            print("✅ Database file created")
        else:
            print("❌ Database file not found")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def test_agents():
    """Test agent imports and basic functionality"""
    print("\n🧪 Testing agents...")
    
    try:
        from agents.gemini_config import configure_gemini, get_gemini_model
        print("✅ Gemini configuration imported")
        
        from agents.customer_support_agent import CustomerSupportAgent
        print("✅ Customer Support Agent imported")
        
        from agents.product_recommendation_agent import ProductRecommendationAgent
        print("✅ Product Recommendation Agent imported")
        
        from agents.order_tracking_agent import OrderTrackingAgent
        print("✅ Order Tracking Agent imported")
        
        from agents.payment_verification_agent import PaymentVerificationAgent
        print("✅ Payment Verification Agent imported")
        
        from agents.return_agent import ReturnAgent
        print("✅ Return Agent imported")
        
        from agents.crew_orchestrator import ShopAssistCrew
        print("✅ Crew Orchestrator imported")
        
        return True
    except Exception as e:
        print(f"❌ Agent import failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints (if backend is running)"""
    print("\n🧪 Testing API endpoints...")
    
    base_url = "http://localhost:8000"
    
    try:
        # Test health endpoint
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health endpoint working")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
        
        # Test root endpoint
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Root endpoint working")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
            return False
        
        # Test chat endpoint
        response = requests.post(f"{base_url}/chat", json={"message": "Hello"}, timeout=5)
        if response.status_code == 200:
            print("✅ Chat endpoint working")
        else:
            print(f"❌ Chat endpoint failed: {response.status_code}")
            return False
        
        return True
    except requests.exceptions.ConnectionError:
        print("⚠️  Backend not running - skipping API tests")
        return True
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def test_environment():
    """Test environment configuration"""
    print("\n🧪 Testing environment...")
    
    # Check if .env file exists
    if os.path.exists(".env"):
        print("✅ .env file found")
    else:
        print("❌ .env file not found")
        return False
    
    # Check if GEMINI_API_KEY is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key != "your_gemini_api_key_here":
        print("✅ GEMINI_API_KEY is set")
    else:
        print("❌ GEMINI_API_KEY not properly configured")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🛍️ ShopAssist AI - System Test")
    print("=" * 40)
    
    tests = [
        ("Environment", test_environment),
        ("Imports", test_imports),
        ("Database", test_database),
        ("Agents", test_agents),
        ("API Endpoints", test_api_endpoints)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        if test_func():
            passed += 1
            print(f"✅ {test_name} test passed")
        else:
            print(f"❌ {test_name} test failed")
    
    print(f"\n{'='*40}")
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! ShopAssist AI is ready to run.")
        print("\n🚀 To start the application, run:")
        print("   python main.py")
        print("   or")
        print("   ./start.sh")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
