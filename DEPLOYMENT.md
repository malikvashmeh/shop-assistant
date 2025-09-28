# ShopAssist AI - Deployment Guide

This guide covers deploying the ShopAssist AI system to various platforms.

## 🚀 Quick Deployment

### Option 1: Local Development
```bash
# Clone and setup
git clone <repository-url>
cd multi-agent

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your GEMINI_API_KEY

# Run the application
python main.py
```

### Option 2: Using the startup script
```bash
chmod +x start.sh
./start.sh
```

## 🌐 Production Deployment

### Backend Deployment (Railway/Render)

#### Railway
1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Deploy Backend**
   - Connect your GitHub repository
   - Select the project
   - Railway will auto-detect FastAPI
   - Set environment variables:
     - `GEMINI_API_KEY=your_api_key_here`
   - Deploy

3. **Get Backend URL**
   - Railway will provide a URL like `https://your-app.railway.app`
   - Update frontend to use this URL

#### Render
1. **Create Render Account**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

2. **Deploy Backend**
   - Create new Web Service
   - Connect GitHub repository
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - Set environment variables:
     - `GEMINI_API_KEY=your_api_key_here`
   - Deploy

### Frontend Deployment (Streamlit Cloud)

1. **Prepare for Streamlit Cloud**
   - Ensure your code is in a GitHub repository
   - Create `requirements.txt` in the root directory
   - Create `streamlit_app.py` that imports from `frontend/app.py`

2. **Deploy to Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file to `streamlit_app.py`
   - Set environment variables:
     - `GEMINI_API_KEY=your_api_key_here`
   - Deploy

3. **Update API URL**
   - In `frontend/app.py`, update `API_BASE_URL` to your deployed backend URL

## 🔧 Configuration

### Environment Variables

#### Required
- `GEMINI_API_KEY`: Your Google Gemini API key

#### Optional
- `DATABASE_URL`: Database connection string (for production)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `CORS_ORIGINS`: Allowed CORS origins (comma-separated)

### Database Configuration

#### Development (SQLite)
- Uses local SQLite database
- No additional configuration needed

#### Production (PostgreSQL)
- Update database connection in `database/init_db.py`
- Set `DATABASE_URL` environment variable
- Run database migrations

## 📊 Monitoring

### Health Checks
- Backend: `GET /health`
- Frontend: Built-in Streamlit health check

### Logging
- Backend logs are available in Railway/Render dashboards
- Frontend logs are available in Streamlit Cloud

### Metrics
- Monitor API response times
- Track agent usage
- Monitor error rates

## 🔒 Security

### API Security
- CORS configured for production
- Input validation with Pydantic
- Error handling without sensitive data exposure

### Environment Variables
- Never commit `.env` files
- Use platform-specific secret management
- Rotate API keys regularly

## 🚨 Troubleshooting

### Common Issues

#### Backend won't start
- Check if all dependencies are installed
- Verify environment variables are set
- Check port availability

#### Frontend can't connect to backend
- Verify backend URL is correct
- Check CORS configuration
- Ensure backend is running

#### Database errors
- Check database file permissions
- Verify database initialization
- Check for SQLite version compatibility

#### Gemini API errors
- Verify API key is correct
- Check API quota and limits
- Ensure internet connectivity

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python main.py
```

## 📈 Scaling

### Horizontal Scaling
- Deploy multiple backend instances
- Use load balancer
- Implement session management

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Implement caching

### Database Scaling
- Migrate to PostgreSQL
- Implement read replicas
- Use connection pooling

## 🔄 Updates

### Zero-Downtime Updates
- Use blue-green deployment
- Implement health checks
- Gradual rollout

### Database Migrations
- Backup database before updates
- Test migrations in staging
- Rollback plan ready

## 📞 Support

For deployment issues:
- Check platform-specific documentation
- Review application logs
- Contact platform support
- Create GitHub issue

## 🎯 Best Practices

1. **Environment Separation**
   - Use different API keys for dev/staging/prod
   - Separate databases for each environment
   - Use feature flags for gradual rollouts

2. **Monitoring**
   - Set up alerts for errors
   - Monitor performance metrics
   - Regular health checks

3. **Security**
   - Regular security updates
   - API key rotation
   - Access control

4. **Backup**
   - Regular database backups
   - Configuration backups
   - Disaster recovery plan
