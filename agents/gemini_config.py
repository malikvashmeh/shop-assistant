import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def configure_gemini():
    """Configure Gemini API with the API key from environment"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
    return api_key

def get_gemini_model():
    """Get the configured Gemini model"""
    return "gemini-pro"

def generate_response(prompt, temperature=0.7):
    """Generate a response using a fallback system"""
    # For now, return a simple response based on keywords
    prompt_lower = prompt.lower()
    
    if "laptop" in prompt_lower or "computer" in prompt_lower:
        return "I'd be happy to help you find the perfect laptop! We have several great options available including MacBook Pro, Dell XPS, and more. What specific features are you looking for?"
    elif "order" in prompt_lower or "track" in prompt_lower:
        return "I can help you track your order. Please provide your order ID (like ORD-001) and I'll look up the current status for you."
    elif "payment" in prompt_lower or "pay" in prompt_lower:
        return "I can help you with payment verification. Please provide your order ID or payment ID and I'll check the payment status for you."
    elif "return" in prompt_lower or "exchange" in prompt_lower:
        return "I can help you with returns and exchanges. Please provide your order ID and I'll check the return eligibility for you."
    else:
        return "Hello! I'm here to help you with your e-commerce needs. I can assist you with product recommendations, order tracking, payment verification, and returns. What would you like help with today?"
