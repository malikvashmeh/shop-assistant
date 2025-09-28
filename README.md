# 🛍️ ShopAssist AI - Multi-Agent E-commerce Chatbot

A sophisticated multi-agent e-commerce chatbot system built with FastAPI, Streamlit, and powered by Google's Gemini AI. The system provides intelligent customer support through specialized AI agents for different e-commerce tasks.

## ✨ Features

- **🤖 Multi-Agent Architecture**: 5 specialized AI agents for different e-commerce tasks
- **💬 Natural Language Interface**: Chat-based interaction with intelligent routing
- **📦 Order Tracking**: Real-time order status and shipping information
- **🛒 Product Recommendations**: Smart product suggestions based on user queries
- **💳 Payment Verification**: Secure payment status checking
- **🔄 Return Management**: Return eligibility and process guidance
- **🎨 Modern UI**: Clean, responsive Streamlit frontend
- **🔒 Secure**: API keys and sensitive data properly protected

## 🤖 AI Agents

| Agent | Purpose | Capabilities |
|-------|---------|-------------|
| **Customer Support** | General assistance & routing | FAQ responses, query routing, troubleshooting |
| **Product Recommendation** | Product suggestions | Recommendations, accessories, price comparisons |
| **Order Tracking** | Order management | Status tracking, shipping updates, delivery estimates |
| **Payment Verification** | Payment handling | Status verification, refund processing, transaction details |
| **Return Agent** | Returns & exchanges | Eligibility checks, return process, refund processing |

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd multi-agent
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your Gemini API key
   ```

5. **Initialize database**
   ```bash
   python3 database/init_db.py
   ```

6. **Start the application**
   ```bash
   # Start backend (Terminal 1)
   source .venv/bin/activate
   python3 backend/main.py
   
   # Start frontend (Terminal 2)
   source .venv/bin/activate
   streamlit run frontend/app.py --server.port 8501
   ```

7. **Access the application**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 🛠️ Tech Stack

- **Backend**: FastAPI, Uvicorn
- **Frontend**: Streamlit
- **AI/ML**: Google Gemini API, CrewAI (simplified)
- **Database**: SQLite
- **Language**: Python 3.8+

## �� Project Structure

```
multi-agent/
├── agents/                 # AI agent implementations
│   ├── simplified_agents.py
│   ├── gemini_config.py
│   └── ...
├── backend/               # FastAPI backend
│   ├── main.py
│   └── requirements.txt
├── frontend/              # Streamlit frontend
│   └── app.py
├── database/              # Database setup
│   └── init_db.py
├── .env.example          # Environment variables template
├── requirements.txt      # Main dependencies
├── Procfile             # Deployment configuration
└── README.md
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### API Endpoints
- `GET /health` - Health check
- `GET /agents/capabilities` - Agent capabilities
- `POST /chat` - Main chat endpoint
- `GET /track_order/{order_id}` - Track specific order
- `POST /recommend` - Get product recommendations
- `POST /payment` - Verify payment
- `POST /return` - Check return eligibility

## 🚀 Deployment

### Railway/Render
1. Connect your GitHub repository
2. Set environment variables in the dashboard
3. Deploy using the Procfile

### Streamlit Cloud
1. Push to GitHub
2. Connect repository to Streamlit Cloud
3. Set environment variables
4. Deploy

## 🧪 Testing

Run the test suite:
```bash
python3 test_system.py
```

## 📝 Usage Examples

### Chat Interface
- "I need a laptop for work"
- "Track my order ORD-001"
- "Check payment for order ORD-001"
- "Can I return order ORD-001?"

### API Usage
```bash
# Chat with the system
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I need a laptop"}'

# Track an order
curl http://localhost:8000/track_order/ORD-001
```

## 🔒 Security

- API keys stored in environment variables
- Sensitive files excluded via `.gitignore`
- Database not committed to version control
- Secure API endpoints with proper validation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/multi-agent/issues)
- **Documentation**: [Project Wiki](https://github.com/yourusername/multi-agent/wiki)
- **Email**: your.email@example.com

## 🙏 Acknowledgments

- Google Gemini AI for language model capabilities
- FastAPI for the robust backend framework
- Streamlit for the intuitive frontend
- CrewAI for multi-agent architecture inspiration

---

**Made with ❤️ for the e-commerce community**
