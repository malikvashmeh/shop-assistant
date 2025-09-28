# ShopAssist AI - Multi-Agent E-Commerce Support System

A deployable multi-agent e-commerce chatbot system built with CrewAI and Gemini API that provides intelligent customer support, product recommendations, order tracking, and payment verification.

## 🚀 Features

- **Multi-Agent Architecture**: 5 specialized AI agents working together
- **Customer Support**: Intelligent query routing and general support
- **Product Recommendations**: AI-powered product suggestions and accessories
- **Order Tracking**: Real-time order status and shipping information
- **Payment Verification**: Payment status checking and refund processing
- **Return Management**: Return eligibility and process assistance
- **Modern UI**: Beautiful Streamlit frontend with real-time chat
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Mock Database**: SQLite database with realistic e-commerce data

## 🤖 Agents

1. **Customer Support Agent**: Front-facing chatbot that routes queries
2. **Product Recommendation Agent**: Suggests products and accessories
3. **Order Tracking Agent**: Provides order status and shipping updates
4. **Payment Verification Agent**: Handles payment verification and refunds
5. **Return Agent**: Manages returns, exchanges, and refunds

## 🛠️ Tech Stack

- **Backend**: FastAPI
- **Frontend**: Streamlit
- **AI Framework**: CrewAI
- **LLM**: Google Gemini API
- **Database**: SQLite
- **Deployment**: Ready for Railway/Render (backend) and Streamlit Cloud (frontend)

## 📋 Prerequisites

- Python 3.8+
- Google Gemini API key
- pip package manager

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd multi-agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Access the application**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 🔧 Manual Setup

If you prefer to run components separately:

### Backend (FastAPI)
```bash
cd backend
python main.py
```

### Frontend (Streamlit)
```bash
cd frontend
streamlit run app.py
```

### Initialize Database
```bash
python database/init_db.py
```

## 📚 API Endpoints

### Main Chat
- `POST /chat` - Main chat endpoint for all queries

### Order Tracking
- `GET /track_order/{order_id}` - Track specific order

### Product Recommendations
- `POST /recommend` - Get product recommendations

### Payment Verification
- `POST /payment` - Verify payment status
- `POST /payment/refund` - Process refunds

### Returns
- `POST /return` - Check return eligibility
- `POST /return/initiate` - Initiate return process

### System
- `GET /health` - Health check
- `GET /agents/capabilities` - Get agent capabilities

## 🎯 Usage Examples

### Chat Interface
- "I need a laptop for work" → Product recommendations
- "Track my order ORD-001" → Order tracking
- "Check payment for order ORD-001" → Payment verification
- "Can I return order ORD-001?" → Return eligibility

### API Usage
```python
import requests

# Chat with the system
response = requests.post("http://localhost:8000/chat", json={
    "message": "I need a laptop for work"
})

# Track an order
response = requests.get("http://localhost:8000/track_order/ORD-001")

# Get recommendations
response = requests.post("http://localhost:8000/recommend", json={
    "message": "I need laptop accessories"
})
```

## 🗄️ Database Schema

The system uses SQLite with the following tables:
- `products` - Product catalog
- `orders` - Order information
- `order_items` - Order line items
- `payments` - Payment records

## 🚀 Deployment

### Backend (Railway/Render)
1. Create a new project
2. Connect your GitHub repository
3. Set environment variables (GEMINI_API_KEY)
4. Deploy

### Frontend (Streamlit Cloud)
1. Connect your GitHub repository
2. Set environment variables
3. Deploy

## 🔑 Environment Variables

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

## 📝 Configuration

The system is configured to use:
- **Currency**: Pakistani Rupees (PKR)
- **LLM**: Gemini 1.5 Flash
- **Database**: SQLite (file-based)
- **Ports**: Backend (8000), Frontend (8501)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## �� License

This project is licensed under the MIT License.

## 🆘 Support

For support, please contact:
- Email: support@shopassist.ai
- GitHub Issues: [Create an issue](https://github.com/your-repo/issues)

## 🙏 Acknowledgments

- CrewAI for the multi-agent framework
- Google for the Gemini API
- FastAPI and Streamlit communities
