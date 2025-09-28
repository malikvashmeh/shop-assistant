from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import sys
import os

# Add the parent directory to the path to import agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.simple_agents import SimpleShopAssistCrew

# Initialize FastAPI app
app = FastAPI(
    title="ShopAssist AI API",
    description="Multi-agent e-commerce support system powered by Gemini AI",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the crew
crew = SimpleShopAssistCrew()

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    agent: str
    response: Any
    type: Optional[str] = "direct_response"
    routing_message: Optional[str] = None
    error: Optional[str] = None

class OrderTrackingRequest(BaseModel):
    order_id: str

class PaymentVerificationRequest(BaseModel):
    order_id: Optional[str] = None
    payment_id: Optional[str] = None
    transaction_id: Optional[str] = None

class ReturnRequest(BaseModel):
    order_id: str
    product_id: Optional[int] = None

class RefundRequest(BaseModel):
    order_id: str
    reason: Optional[str] = "Customer request"

# Routes
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "ShopAssist AI API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "chat": "/chat",
            "track_order": "/track_order/{order_id}",
            "recommend": "/recommend",
            "payment": "/payment",
            "return": "/return",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "ShopAssist AI is running"}

@app.post("/chat")
async def chat(request: ChatRequest):
    """Main chat endpoint that routes queries to appropriate agents"""
    try:
        result = crew.process_query(request.message, request.context)
        return result
    except Exception as e:
        return {
            "error": f"Error processing chat request: {str(e)}",
            "agent": "system",
            "response": "I apologize, but I encountered an error. Please try again or contact support.",
            "type": "error"
        }

@app.get("/track_order/{order_id}")
async def track_order(order_id: str):
    """Track an order by order ID"""
    try:
        result = crew.order_tracking.track_order(order_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracking order: {str(e)}")

@app.post("/recommend")
async def get_recommendations(request: ChatRequest):
    """Get product recommendations"""
    try:
        result = crew.product_recommendation.get_recommendations(request.message, request.context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting recommendations: {str(e)}")

@app.post("/payment")
async def verify_payment(request: PaymentVerificationRequest):
    """Verify payment status"""
    try:
        result = crew.payment_verification.verify_payment(
            order_id=request.order_id,
            payment_id=request.payment_id,
            transaction_id=request.transaction_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error verifying payment: {str(e)}")

@app.post("/return")
async def check_return_eligibility(request: ReturnRequest):
    """Check return eligibility for an order"""
    try:
        result = crew.return_agent.check_return_eligibility(request.order_id, request.product_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking return eligibility: {str(e)}")

@app.get("/agents/capabilities")
async def get_agent_capabilities():
    """Get information about agent capabilities"""
    try:
        return crew.get_agent_capabilities()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting agent capabilities: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
