# 🚀 ShopAssist AI - Deployment Guide

This guide will help you deploy your multi-agent e-commerce chatbot system to make it accessible to anyone on the internet.

## 🎯 **Recommended Deployment Strategy**

### **Option 1: Railway (Recommended) - Easiest & Most Cost-Effective**

Railway is perfect for your project because it supports:
- ✅ FastAPI backends
- ✅ Streamlit frontends  
- ✅ Persistent databases
- ✅ Environment variables
- ✅ Automatic deployments from GitHub
- ✅ Free tier available

#### **Step-by-Step Railway Deployment:**

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Prepare for deployment"
   git push origin main
   ```

2. **Deploy Backend**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Choose "Deploy Now"
   - Set environment variable: `GEMINI_API_KEY=your_key_here`
   - Railway will automatically detect it's a Python app and install dependencies

3. **Deploy Frontend**
   - Create another service in the same project
   - Select "Deploy from GitHub repo" again
   - Choose the same repository
   - Set these environment variables:
     - `BACKEND_URL=https://your-backend-url.railway.app`
     - `GEMINI_API_KEY=your_key_here`
   - Override the start command: `streamlit run frontend/app.py --server.port $PORT --server.address 0.0.0.0`

4. **Get Your URLs**
   - Backend: `https://your-backend-name.railway.app`
   - Frontend: `https://your-frontend-name.railway.app`

### **Option 2: Render - Good Alternative**

#### **Backend Deployment:**
1. Go to [render.com](https://render.com)
2. Connect your GitHub account
3. Click "New" → "Web Service"
4. Select your repository
5. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python3 backend/main.py`
   - **Environment:** Python 3
6. Add environment variable: `GEMINI_API_KEY`

#### **Frontend Deployment:**
1. Create another web service
2. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run frontend/app.py --server.port $PORT --server.address 0.0.0.0`
   - **Environment:** Python 3
3. Add environment variables:
   - `BACKEND_URL=https://your-backend-url.onrender.com`
   - `GEMINI_API_KEY=your_key_here`

### **Option 3: DigitalOcean App Platform - Professional**

1. Go to [DigitalOcean App Platform](https://cloud.digitalocean.com/apps)
2. Create two apps:
   - **Backend App:** Source GitHub → Select repo → Configure as Python
   - **Frontend App:** Source GitHub → Select repo → Configure as Python
3. Set environment variables for both apps
4. Deploy both apps

## 🔧 **Pre-Deployment Setup**

### **1. Environment Variables**
Make sure you have these environment variables set:
- `GEMINI_API_KEY`: Your Google Gemini API key
- `BACKEND_URL`: URL of your deployed backend (for frontend)

### **2. Database Considerations**
- **Current:** SQLite (file-based, good for development)
- **Production:** Consider PostgreSQL for better performance
- **Railway/Render:** SQLite works fine for small to medium projects

### **3. Port Configuration**
- **Backend:** Uses port 8000 locally, `$PORT` in production
- **Frontend:** Uses port 8501 locally, `$PORT` in production

## 📋 **Deployment Checklist**

### **Before Deployment:**
- [ ] Code pushed to GitHub
- [ ] All tests passing locally
- [ ] Environment variables ready
- [ ] Database initialized
- [ ] README.md updated with live URLs

### **After Deployment:**
- [ ] Backend health check: `https://your-backend-url/health`
- [ ] Frontend loads without errors
- [ ] Chat functionality works
- [ ] All agents respond correctly
- [ ] Order tracking works
- [ ] Product recommendations work

## 🧪 **Testing Your Deployment**

### **1. Health Checks**
```bash
# Test backend
curl https://your-backend-url.railway.app/health

# Test agent capabilities
curl https://your-backend-url.railway.app/agents/capabilities
```

### **2. Frontend Testing**
1. Open your frontend URL
2. Test each quick action button
3. Try different chat queries:
   - "I need a laptop"
   - "Track my order ORD-001"
   - "Check payment for PAY-001"
   - "Can I return an item?"

### **3. API Testing**
```bash
# Test chat endpoint
curl -X POST https://your-backend-url.railway.app/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I need a laptop"}'

# Test order tracking
curl https://your-backend-url.railway.app/track_order/ORD-001
```

## 🚨 **Common Issues & Solutions**

### **Issue 1: Frontend can't connect to backend**
- **Solution:** Check `BACKEND_URL` environment variable
- **Debug:** Look at frontend logs for connection errors

### **Issue 2: Database not found**
- **Solution:** Ensure database initialization runs on deployment
- **Debug:** Check if `database/init_db.py` runs successfully

### **Issue 3: Environment variables not loaded**
- **Solution:** Verify environment variables are set in deployment platform
- **Debug:** Check platform logs for missing variables

### **Issue 4: Port binding errors**
- **Solution:** Use `$PORT` environment variable in start commands
- **Debug:** Check if platform assigns dynamic ports

## �� **Cost Considerations**

### **Railway:**
- **Free Tier:** $5 credit monthly
- **Pro:** $20/month for more resources
- **Good for:** Development and small production apps

### **Render:**
- **Free Tier:** Limited hours, spins down after inactivity
- **Starter:** $7/month per service
- **Good for:** Small to medium production apps

### **DigitalOcean:**
- **Basic:** $5/month per app
- **Professional:** $12/month per app
- **Good for:** Production applications

## 🎯 **Why Not Vercel?**

Vercel is designed for:
- Static websites
- Serverless functions
- JAMstack applications

Your project needs:
- Persistent backend server (FastAPI)
- Persistent database (SQLite)
- WebSocket support (Streamlit)

**Vercel is not suitable for this project type.**

## 🚀 **Quick Start Commands**

```bash
# 1. Push to GitHub
git add .
git commit -m "Ready for deployment"
git push origin main

# 2. Deploy on Railway
# - Go to railway.app
# - Connect GitHub
# - Deploy backend and frontend
# - Set environment variables

# 3. Test deployment
curl https://your-backend-url/health
# Open frontend URL in browser
```

## 📞 **Support**

If you encounter issues:
1. Check platform logs
2. Verify environment variables
3. Test locally first
4. Check this guide for common solutions

---

**Your ShopAssist AI will be live and accessible to anyone once deployed! 🎉**
