# BaggageTrack Pro - Deployment Guide

## 🚀 Quick Start

### Local Development

1. **Backend Setup**:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 main.py
```
Backend runs on: http://localhost:8000

2. **Frontend Setup**:
```bash
cd baggage-tracking-system
npm install
npm run dev
```
Frontend runs on: http://localhost:3000

## 🔐 Default Login Credentials

### Admin Users (10 pre-configured):
- **Email**: john.smith@airport.com | **Password**: admin123 | **Location**: Check-in Counter 1 Delhi Airport
- **Email**: sarah.johnson@airport.com | **Password**: admin123 | **Location**: Security Gate A Mumbai Airport
- **Email**: mike.chen@airport.com | **Password**: admin123 | **Location**: Boarding Gate 12 Bangalore Airport
- And 7 more admin users (see README.md for complete list)

### Regular Users:
- Must be created by admin users through the admin panel

## 🌐 Azure Deployment

### Frontend (Azure Static Web Apps)

1. **Build the application**:
```bash
cd baggage-tracking-system
npm run build
```

2. **Deploy to Azure Static Web Apps**:
   - Create Azure Static Web App resource
   - Connect to your repository
   - Set build configuration:
     - App location: `/baggage-tracking-system`
     - Build location: `/.next`
     - Output location: `out` (if using static export)

3. **Environment Variables**:
   - Set API base URL to your Azure App Service backend URL

### Backend (Azure App Service)

1. **Create Azure App Service**:
   - Runtime: Python 3.11+
   - Operating System: Linux

2. **Deploy the backend**:
```bash
cd backend
zip -r backend.zip . -x "venv/*" "__pycache__/*"
```

3. **Configure App Service**:
   - Upload the zip file
   - Set startup command: `python main.py`
   - Configure CORS for your frontend domain

4. **Environment Variables**:
   - Set any required environment variables
   - Configure CORS origins

### Optional Azure Services

1. **Azure Cache for Redis** (for persistent storage):
   - Replace in-memory dictionaries with Redis
   - Update connection strings in environment variables

2. **Azure Communication Services** (for email notifications):
   - Configure email service
   - Add email templates
   - Update notification logic

3. **Azure Blob Storage** (for QR code storage):
   - Store generated QR codes
   - Serve via CDN for better performance

4. **Azure Application Insights** (for monitoring):
   - Add monitoring and logging
   - Track performance metrics
   - Set up alerts

## 📱 Features Overview

### 🏠 Landing Page
- Modern, futuristic design with animations
- Quick access to tracking and admin portal
- Responsive design for all devices

### 👨‍💼 Admin Dashboard
- **Register Baggage**: Create baggage entries with QR codes
- **QR Scanner**: Web-based camera scanning
- **Lookup**: Search and manage baggage
- **Flight Management**: View baggage by flight
- **Analytics**: Real-time dashboard with metrics

### 👤 User Dashboard
- **Track Baggage**: Search by Baggage ID or PNR
- **Journey Progress**: Visual progress indicator
- **History**: Complete tracking timeline
- **Real-time Updates**: Live status updates

### 🔍 Public Tracking
- No login required
- Track baggage by ID or PNR
- Real-time status updates

## 🛠️ Technical Architecture

### Frontend Stack
- **NextJS 14** with App Router and TypeScript
- **Tailwind CSS** + **Shadcn/ui** + **Aceternity UI**
- **Framer Motion** for animations
- **Zustand** for state management

### Backend Stack
- **Python FastAPI** with async support
- **In-memory database** (easily replaceable with Redis)
- **JWT authentication** with role-based access
- **QR code generation** with PIL
- **CORS enabled** for cross-origin requests

### Database Schema
- **Users**: Admin and regular users with roles
- **Baggage**: Complete baggage information with tracking
- **Flights**: Flight information and schedules
- **Tracking Events**: Complete audit trail

## 🔧 Configuration

### Backend Configuration
- **CORS Origins**: Configure allowed frontend domains
- **JWT Secret**: Set secure secret key
- **Database**: Switch to Redis for production
- **Email Service**: Configure SMTP or Azure Communication Services

### Frontend Configuration
- **API Base URL**: Point to backend service
- **Environment Variables**: Configure for different environments
- **Build Settings**: Optimize for production deployment

## 📊 Monitoring & Analytics

### Built-in Analytics
- Total baggage processed
- Status distribution (In-Progress, Delivered, Lost)
- Real-time metrics
- Last updated baggage information

### Production Monitoring
- Azure Application Insights integration
- Performance monitoring
- Error tracking
- User analytics

## 🔒 Security Features

- **JWT Authentication** with secure tokens
- **Role-based Access Control** (Admin/User)
- **Input Validation** on all endpoints
- **CORS Protection** for cross-origin requests
- **HTTPS Enforcement** in production
- **Rate Limiting** (can be added)

## 🚀 Performance Optimizations

- **In-memory Database** for fast access
- **Optimized React Components** with proper memoization
- **Lazy Loading** for better initial load times
- **Image Optimization** for QR codes
- **CDN Integration** for static assets

## 📝 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🐛 Troubleshooting

### Common Issues

1. **Backend won't start**:
   - Check Python version (3.8+)
   - Verify all dependencies installed
   - Check port 8000 availability

2. **Frontend build errors**:
   - Clear node_modules and reinstall
   - Check Node.js version (18+)
   - Verify all dependencies

3. **CORS Issues**:
   - Update CORS origins in backend
   - Check API base URL in frontend

4. **QR Scanner not working**:
   - Ensure HTTPS in production
   - Check camera permissions
   - Use manual entry as fallback

### Production Checklist

- [ ] Update JWT secret key
- [ ] Configure CORS for production domain
- [ ] Set up persistent database (Redis)
- [ ] Configure email service
- [ ] Set up monitoring and logging
- [ ] Enable HTTPS
- [ ] Configure backup strategy
- [ ] Set up CI/CD pipeline

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check browser console for errors
4. Verify network connectivity between frontend and backend

## 🎯 Future Enhancements

- Mobile app development
- Real-time WebSocket updates
- Advanced analytics and reporting
- Integration with airline systems
- Multi-language support
- IoT sensor integration
- Machine learning for predictive analytics

---

**Happy Tracking! ✈️📦**