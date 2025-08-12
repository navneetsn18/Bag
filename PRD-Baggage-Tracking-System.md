# Product Requirements Document (PRD)
## Baggage Tracking System

### 1. Executive Summary
A modern, futuristic baggage tracking system that enables real-time tracking of passenger baggage from check-in to delivery. The system will be deployed on Azure with an in-memory database for fast performance.

### 2. Product Overview
**Product Name**: BaggageTrack Pro
**Target Platform**: Web Application (NextJS)
**Deployment**: Azure App Services
**Database**: Azure Cache for Redis (In-memory)
**Email Service**: Azure Communication Services

### 3. User Personas
- **Passengers (Users)**: Track their baggage using Baggage ID or PNR
- **Airport Staff (Admins)**: Manage baggage, generate QR codes, scan updates
- **Ground Handlers**: Scan QR codes at various checkpoints

### 4. Core Features

#### 4.1 Landing Page
- Modern, futuristic design with animated elements
- Clear call-to-action for baggage tracking
- Login button prominently displayed
- Company branding and trust indicators

#### 4.2 Authentication System
- Role-based access control (User/Admin)
- Secure login with email/username and password
- Session management
- Password reset functionality

#### 4.3 User Dashboard
**Features:**
- Track baggage by Baggage ID or PNR
- Real-time status updates
- Journey timeline visualization
- Current location display
- Estimated delivery time
- Email notification preferences

#### 4.4 Admin Dashboard
**Features:**
- Generate QR codes for baggage (single/bulk)
- Register multiple bags per PNR
- Flight assignment (random for MVP)
- Email notification setup
- Baggage status management

#### 4.5 QR Code Management
- Generate unique QR codes per baggage
- Location-based scanning
- Automatic status updates
- Scan history tracking

#### 4.6 Manual Entry System
- Update baggage status manually
- Location assignment
- Status change logging
- Bulk updates capability

#### 4.7 Lookup System
- Search by Baggage ID or PNR
- Status updates (Lost/Delivered/In-Transit)
- Historical tracking data
- Export functionality

#### 4.8 Flight Management
- View all baggage on specific flights
- Flight-wise baggage summary
- Status distribution per flight

#### 4.9 Analytics Dashboard
- Total baggage processed
- Status distribution (In-Progress, Delivered, Lost)
- Performance metrics
- Real-time updates
- Last processed baggage info

### 5. Technical Architecture

#### 5.1 Frontend Stack
- **Framework**: NextJS 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: Shadcn/ui + Aceternity UI
- **State Management**: Zustand
- **QR Code**: react-qr-code, qr-scanner
- **Animations**: Framer Motion

#### 5.2 Backend Stack
- **Language**: Python
- **Framework**: FastAPI
- **Database**: In-Memory (Python dictionaries with persistence)
- **Authentication**: JWT tokens
- **Email**: Gmail SMTP (future implementation)
- **QR Generation**: qrcode library

#### 5.3 Azure Services
- **Frontend Hosting**: Azure Static Web Apps
- **Backend Hosting**: Azure App Service (Python)
- **Storage**: Local file system (for QR codes)
- **Monitoring**: Azure Application Insights

### 6. Data Models

#### 6.1 User
```typescript
interface User {
  id: string;
  email: string;
  name: string;
  role: 'user' | 'admin';
  location?: string; // For admin users (e.g., "Check-in Counter 1 Delhi Airport")
  adminType?: 'check_in' | 'security' | 'boarding' | 'baggage_claim' | 'supervisor';
  createdAt: Date;
}

// Pre-configured Admin Users (10 total)
const ADMIN_USERS = [
  { name: "John Smith", location: "Check-in Counter 1 Delhi Airport", adminType: "check_in" },
  { name: "Sarah Johnson", location: "Security Gate A Mumbai Airport", adminType: "security" },
  { name: "Mike Chen", location: "Boarding Gate 12 Bangalore Airport", adminType: "boarding" },
  { name: "Lisa Wang", location: "Baggage Claim 3 Chennai Airport", adminType: "baggage_claim" },
  { name: "David Brown", location: "Check-in Counter 2 Delhi Airport", adminType: "check_in" },
  { name: "Emma Davis", location: "Security Gate B Mumbai Airport", adminType: "security" },
  { name: "Alex Wilson", location: "Boarding Gate 8 Bangalore Airport", adminType: "boarding" },
  { name: "Maria Garcia", location: "Baggage Claim 1 Chennai Airport", adminType: "baggage_claim" },
  { name: "Tom Anderson", location: "Supervisor Office Delhi Airport", adminType: "supervisor" },
  { name: "Jennifer Lee", location: "Supervisor Office Mumbai Airport", adminType: "supervisor" }
];
```

#### 6.2 Baggage
```typescript
interface Baggage {
  id: string;
  pnr: string;
  passengerName: string;
  passengerEmail?: string;
  flightNumber: string;
  origin: string;
  destination: string;
  status: BaggageStatus;
  currentLocation: string;
  qrCode: string;
  trackingHistory: TrackingEvent[];
  createdAt: Date;
  updatedAt: Date;
}
```

#### 6.3 Tracking Event
```typescript
interface TrackingEvent {
  id: string;
  baggageId: string;
  location: string;
  status: BaggageStatus;
  timestamp: Date;
  scannedBy?: string;
  method: 'qr_scan' | 'manual_entry';
}
```

#### 6.4 Flight
```typescript
interface Flight {
  flightNumber: string;
  origin: string;
  destination: string;
  departureTime: Date;
  arrivalTime: Date;
  status: 'scheduled' | 'boarding' | 'departed' | 'arrived';
}
```

### 7. User Flows

#### 7.1 Passenger Tracking Flow
1. Land on homepage
2. Click "Track Baggage" or Login
3. Enter Baggage ID or PNR
4. View real-time status and location
5. Receive email notifications (if opted in)

#### 7.2 Admin Baggage Registration Flow
1. Login as admin
2. Navigate to "Register Baggage"
3. Enter PNR and passenger details
4. Generate QR codes (single/bulk)
5. Assign to random flight
6. Setup email notifications

#### 7.3 QR Code Scanning Flow
1. Admin/Staff login
2. Access QR scanner
3. Scan baggage QR code
4. System auto-updates location based on scanner's assigned location
5. Send notification if email configured

### 8. Security Requirements
- HTTPS enforcement
- Input validation and sanitization
- Rate limiting on API endpoints
- Secure session management
- Role-based access control
- Data encryption at rest and in transit

### 9. Performance Requirements
- Page load time < 2 seconds
- Real-time updates within 5 seconds
- Support for 1000+ concurrent users
- 99.9% uptime
- Mobile responsive design

### 10. Deployment Strategy
- Azure App Service deployment
- Environment-based configuration
- Automated CI/CD pipeline
- Health checks and monitoring
- Backup and disaster recovery

### 11. Future Enhancements
- Mobile app development
- Integration with airline systems
- AI-powered predictive analytics
- Multi-language support
- Advanced reporting features
- IoT sensor integration

### 12. Success Metrics
- User engagement rate
- Baggage tracking accuracy
- System response time
- Customer satisfaction scores
- Operational efficiency improvements

---

**Document Version**: 1.0
**Last Updated**: December 8, 2025
**Prepared By**: Development Team