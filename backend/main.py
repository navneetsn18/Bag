from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from jose import jwt
import qrcode
import io
import base64
from passlib.context import CryptContext
import uuid
import json
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Baggage Tracking System API", version="1.0.0")

# CORS middleware
import os

# CORS configuration - environment based
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
ALLOW_CREDENTIALS = os.getenv("ALLOW_CREDENTIALS", "false").lower() == "true"

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,  # Configurable via environment variable
    allow_credentials=ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    if request.method in ["POST", "PUT", "PATCH"]:
        body = await request.body()
        print(f"🌐 {request.method} {request.url}")
        print(f"📥 Raw body: {body}")
        print(f"📋 Content-Type: {request.headers.get('content-type')}")
        
        # Re-create request with body for FastAPI to process
        request._body = body
    
    response = await call_next(request)
    return response

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"

# In-memory database
users_db: Dict[str, Any] = {}
baggage_db: Dict[str, Any] = {}
flights_db: Dict[str, Any] = {}
tracking_events_db: Dict[str, Any] = {}

# Initialize with pre-configured admin users
ADMIN_USERS = [
    {
        "name": "John Smith",
        "email": "john.smith@airport.com",
        "location": "Check-in Counter 1 Delhi Airport",
        "adminType": "check_in",
    },
    {
        "name": "Sarah Johnson",
        "email": "sarah.johnson@airport.com",
        "location": "Security Gate A Mumbai Airport",
        "adminType": "security",
    },
    {
        "name": "Mike Chen",
        "email": "mike.chen@airport.com",
        "location": "Boarding Gate 12 Bangalore Airport",
        "adminType": "boarding",
    },
    {
        "name": "Lisa Wang",
        "email": "lisa.wang@airport.com",
        "location": "Baggage Claim 3 Chennai Airport",
        "adminType": "baggage_claim",
    },
    {
        "name": "David Brown",
        "email": "david.brown@airport.com",
        "location": "Check-in Counter 2 Delhi Airport",
        "adminType": "check_in",
    },
    {
        "name": "Emma Davis",
        "email": "emma.davis@airport.com",
        "location": "Security Gate B Mumbai Airport",
        "adminType": "security",
    },
    {
        "name": "Alex Wilson",
        "email": "alex.wilson@airport.com",
        "location": "Boarding Gate 8 Bangalore Airport",
        "adminType": "boarding",
    },
    {
        "name": "Maria Garcia",
        "email": "maria.garcia@airport.com",
        "location": "Baggage Claim 1 Chennai Airport",
        "adminType": "baggage_claim",
    },
    {
        "name": "Tom Anderson",
        "email": "tom.anderson@airport.com",
        "location": "Supervisor Office Delhi Airport",
        "adminType": "supervisor",
    },
    {
        "name": "Jennifer Lee",
        "email": "jennifer.lee@airport.com",
        "location": "Supervisor Office Mumbai Airport",
        "adminType": "supervisor",
    },
]


# Initialize admin users
def init_admin_users():
    for admin in ADMIN_USERS:
        user_id = str(uuid.uuid4())
        users_db[user_id] = {
            "id": user_id,
            "email": admin["email"],
            "name": admin["name"],
            "password": pwd_context.hash("admin123"),  # Default password
            "role": "admin",
            "location": admin["location"],
            "adminType": admin["adminType"],
            "createdAt": datetime.now().isoformat(),
        }


# Initialize sample flights
def init_sample_flights():
    sample_flights = [
        {
            "flightNumber": "AI101",
            "origin": "Delhi",
            "destination": "Mumbai",
            "departureTime": "2024-12-09T10:00:00",
            "arrivalTime": "2024-12-09T12:30:00",
        },
        {
            "flightNumber": "6E202",
            "origin": "Mumbai",
            "destination": "Bangalore",
            "departureTime": "2024-12-09T14:00:00",
            "arrivalTime": "2024-12-09T15:30:00",
        },
        {
            "flightNumber": "SG303",
            "origin": "Bangalore",
            "destination": "Chennai",
            "departureTime": "2024-12-09T16:00:00",
            "arrivalTime": "2024-12-09T17:00:00",
        },
        {
            "flightNumber": "UK404",
            "origin": "Chennai",
            "destination": "Delhi",
            "departureTime": "2024-12-09T18:00:00",
            "arrivalTime": "2024-12-09T20:30:00",
        },
    ]

    for flight in sample_flights:
        flights_db[flight["flightNumber"]] = {**flight, "status": "scheduled"}


# Initialize sample users
def init_sample_users():
    sample_users = [
        {"name": "John Doe", "email": "john.doe@example.com"},
        {"name": "Jane Smith", "email": "jane.smith@example.com"},
        {"name": "Mike Johnson", "email": "mike.johnson@example.com"},
        {"name": "Sarah Wilson", "email": "sarah.wilson@example.com"},
        {"name": "David Brown", "email": "david.brown@example.com"},
        {"name": "Lisa Davis", "email": "lisa.davis@example.com"},
        {"name": "Tom Anderson", "email": "tom.anderson@example.com"},
        {"name": "Emma Garcia", "email": "emma.garcia@example.com"},
        {"name": "Alex Martinez", "email": "alex.martinez@example.com"},
        {"name": "Maria Rodriguez", "email": "maria.rodriguez@example.com"},
    ]

    for user_data in sample_users:
        user_id = str(uuid.uuid4())
        users_db[user_id] = {
            "id": user_id,
            "email": user_data["email"],
            "name": user_data["name"],
            "password": pwd_context.hash("user123"),  # Default password
            "role": "user",
            "createdAt": datetime.now().isoformat(),
        }


# Initialize sample baggage data
def init_sample_baggage():
    # Get some admin and user IDs
    admin_user = None
    sample_users = []

    for user in users_db.values():
        if user["role"] == "admin" and admin_user is None:
            admin_user = user
        elif user["role"] == "user" and len(sample_users) < 3:
            sample_users.append(user)

    if not admin_user or len(sample_users) < 3:
        return

    # Sample baggage data for 3 users
    sample_baggage_data = [
        {
            "user": sample_users[0],
            "pnr": "ABC123",
            "flightNumber": "AI101",
            "bags": [
                {"weight": 23.5, "description": "Large suitcase"},
                {"weight": 8.2, "description": "Carry-on bag"},
            ],
        },
        {
            "user": sample_users[1],
            "pnr": "DEF456",
            "flightNumber": "6E202",
            "bags": [{"weight": 20.1, "description": "Medium suitcase"}],
        },
        {
            "user": sample_users[2],
            "pnr": "GHI789",
            "flightNumber": "SG303",
            "bags": [
                {"weight": 25.0, "description": "Large suitcase"},
                {"weight": 15.5, "description": "Sports equipment bag"},
                {"weight": 5.0, "description": "Personal bag"},
            ],
        },
    ]

    for baggage_info in sample_baggage_data:
        for bag in baggage_info["bags"]:
            baggage_id = str(uuid.uuid4())
            qr_code = generate_qr_code(baggage_id)

            flight = flights_db[baggage_info["flightNumber"]]

            baggage_item = {
                "id": baggage_id,
                "pnr": baggage_info["pnr"],
                "passengerName": baggage_info["user"]["name"],
                "passengerEmail": baggage_info["user"]["email"],
                "flightNumber": baggage_info["flightNumber"],
                "origin": flight["origin"],
                "destination": flight["destination"],
                "status": "checked_in",
                "currentLocation": admin_user["location"],
                "qrCode": qr_code,
                "weight": bag["weight"],
                "description": bag["description"],
                "createdAt": datetime.now().isoformat(),
                "updatedAt": datetime.now().isoformat(),
            }

            baggage_db[baggage_id] = baggage_item

            # Create initial tracking event
            event_id = str(uuid.uuid4())
            tracking_events_db[event_id] = {
                "id": event_id,
                "baggageId": baggage_id,
                "location": admin_user["location"],
                "status": "checked_in",
                "timestamp": datetime.now().isoformat(),
                "scannedBy": admin_user["name"],
                "method": "manual_entry",
            }


# Data will be initialized after all functions are defined


# Pydantic models
class UserLogin(BaseModel):
    email: str
    password: str


class UserCreate(BaseModel):
    email: str
    name: str
    password: str
    pnr: Optional[str] = None
    flightNumber: Optional[str] = None


class BagItem(BaseModel):
    weight: float
    description: str


class BaggageCreate(BaseModel):
    pnr: str
    passengerName: str
    passengerEmail: Optional[str] = None
    flightNumber: str
    bags: List[BagItem]


class BaggageUpdate(BaseModel):
    status: str
    location: Optional[str] = None


class TrackingQuery(BaseModel):
    query: str
    queryType: str  # "baggage_id" or "pnr"


# Helper functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


def generate_qr_code(baggage_id: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(baggage_id)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    return base64.b64encode(buffer.getvalue()).decode()


# API Routes
@app.post("/auth/login")
async def login(user_data: UserLogin):
    user = None
    for uid, u in users_db.items():
        if u["email"] == user_data.email:
            user = u
            break

    if not user or not pwd_context.verify(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(data={"sub": user["id"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
            "location": user.get("location"),
            "adminType": user.get("adminType"),
        },
    }


@app.post("/users")
async def create_user(
    user_data: UserCreate, current_user_id: str = Depends(verify_token)
):
    # Check if current user is admin
    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admins can create users")

    # Check if user already exists
    for u in users_db.values():
        if u["email"] == user_data.email:
            raise HTTPException(status_code=400, detail="User already exists")

    user_id = str(uuid.uuid4())
    users_db[user_id] = {
        "id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "password": pwd_context.hash(user_data.password),
        "role": "user",
        "pnr": user_data.pnr,
        "flightNumber": user_data.flightNumber,
        "createdAt": datetime.now().isoformat(),
    }

    return {"message": "User created successfully", "user_id": user_id}


@app.get("/flights")
async def get_flights():
    return list(flights_db.values())


@app.post("/baggage")
async def create_baggage(
    baggage_data: BaggageCreate, current_user_id: str = Depends(verify_token)
):
    logger.info(f"🎒 Received baggage creation request")
    logger.info(f"📦 Baggage data: PNR={baggage_data.pnr}, Passenger={baggage_data.passengerName}, Flight={baggage_data.flightNumber}")
    logger.info(f"🛍️ Number of bags: {len(baggage_data.bags)}")
    logger.info(f"👤 Current user ID: {current_user_id}")

    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        logger.error(f"❌ Unauthorized user: {current_user_id}")
        raise HTTPException(status_code=403, detail="Only admins can create baggage")
    
    logger.info(f"✅ User validated: {current_user['name']} at {current_user['location']}")

    # Validate flight exists
    if baggage_data.flightNumber not in flights_db:
        logger.error(f"❌ Flight not found: {baggage_data.flightNumber}")
        logger.info(f"Available flights: {list(flights_db.keys())}")
        raise HTTPException(status_code=400, detail=f"Flight {baggage_data.flightNumber} not found")
    
    logger.info(f"✅ Flight validated: {baggage_data.flightNumber}")
    
    created_baggage = []
    logger.info(f"🔄 Processing {len(baggage_data.bags)} bags...")

    for i, bag in enumerate(baggage_data.bags, 1):
        logger.info(f"🎒 Processing bag {i}/{len(baggage_data.bags)}: {bag.weight}kg - {bag.description}")
        
        baggage_id = str(uuid.uuid4())
        logger.info(f"🆔 Generated baggage ID: {baggage_id}")
        
        qr_code = generate_qr_code(baggage_id)
        logger.info(f"📱 Generated QR code")

        flight = flights_db[baggage_data.flightNumber]

        baggage_item = {
            "id": baggage_id,
            "pnr": baggage_data.pnr,
            "passengerName": baggage_data.passengerName,
            "passengerEmail": baggage_data.passengerEmail,
            "flightNumber": baggage_data.flightNumber,
            "origin": flight["origin"],
            "destination": flight["destination"],
            "status": "checked_in",
            "currentLocation": current_user["location"],
            "qrCode": qr_code,
            "weight": bag.weight,
            "description": bag.description,
            "createdAt": datetime.now().isoformat(),
            "updatedAt": datetime.now().isoformat(),
        }

        baggage_db[baggage_id] = baggage_item

        # Create initial tracking event
        event_id = str(uuid.uuid4())
        tracking_events_db[event_id] = {
            "id": event_id,
            "baggageId": baggage_id,
            "location": current_user["location"],
            "status": "checked_in",
            "timestamp": datetime.now().isoformat(),
            "scannedBy": current_user["name"],
            "method": "manual_entry",
        }

        created_baggage.append(baggage_item)

    return {
        "message": f"Created {len(created_baggage)} baggage items",
        "baggage": created_baggage,
    }


@app.post("/track")
async def track_baggage(query: TrackingQuery):
    results = []

    if query.queryType == "baggage_id":
        baggage = baggage_db.get(query.query)
        if baggage:
            # Get tracking history
            history = [
                event
                for event in tracking_events_db.values()
                if event["baggageId"] == query.query
            ]
            history.sort(key=lambda x: x["timestamp"])
            baggage["trackingHistory"] = history
            results.append(baggage)

    elif query.queryType == "pnr":
        for baggage in baggage_db.values():
            if baggage["pnr"] == query.query:
                # Get tracking history
                history = [
                    event
                    for event in tracking_events_db.values()
                    if event["baggageId"] == baggage["id"]
                ]
                history.sort(key=lambda x: x["timestamp"])
                baggage["trackingHistory"] = history
                results.append(baggage)

    return {"results": results}


@app.post("/scan/{baggage_id}")
async def scan_baggage(baggage_id: str, current_user_id: str = Depends(verify_token)):
    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admins can scan baggage")

    baggage = baggage_db.get(baggage_id)
    if not baggage:
        raise HTTPException(status_code=404, detail="Baggage not found")

    # Update baggage location and status based on admin type
    status_mapping = {
        "check_in": "checked_in",
        "security": "security_cleared",
        "boarding": "loaded_on_aircraft",
        "baggage_claim": "arrived_at_destination",
    }

    new_status = status_mapping.get(current_user["adminType"], "in_transit")

    baggage["currentLocation"] = current_user["location"]
    baggage["status"] = new_status
    baggage["updatedAt"] = datetime.now().isoformat()

    # Create tracking event
    event_id = str(uuid.uuid4())
    tracking_events_db[event_id] = {
        "id": event_id,
        "baggageId": baggage_id,
        "location": current_user["location"],
        "status": new_status,
        "timestamp": datetime.now().isoformat(),
        "scannedBy": current_user["name"],
        "method": "qr_scan",
    }

    return {"message": "Baggage scanned successfully", "baggage": baggage}


@app.put("/baggage/{baggage_id}")
async def update_baggage(
    baggage_id: str,
    update_data: BaggageUpdate,
    current_user_id: str = Depends(verify_token),
):
    print(f"🔄 Received baggage update request for ID: {baggage_id}")
    print(f"📦 Update data: {update_data}")
    print(f"👤 Current user ID: {current_user_id}")
    
    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admins can update baggage")

    baggage = baggage_db.get(baggage_id)
    if not baggage:
        raise HTTPException(status_code=404, detail="Baggage not found")

    baggage["status"] = update_data.status
    if update_data.location:
        baggage["currentLocation"] = update_data.location
    baggage["updatedAt"] = datetime.now().isoformat()

    # Create tracking event
    event_id = str(uuid.uuid4())
    tracking_events_db[event_id] = {
        "id": event_id,
        "baggageId": baggage_id,
        "location": update_data.location or baggage["currentLocation"],
        "status": update_data.status,
        "timestamp": datetime.now().isoformat(),
        "scannedBy": current_user["name"],
        "method": "manual_entry",
    }

    return {"message": "Baggage updated successfully", "baggage": baggage}


@app.get("/flight/{flight_number}/baggage")
async def get_flight_baggage(
    flight_number: str, current_user_id: str = Depends(verify_token)
):
    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        raise HTTPException(
            status_code=403, detail="Only admins can view flight baggage"
        )

    flight_baggage = [
        baggage
        for baggage in baggage_db.values()
        if baggage["flightNumber"] == flight_number
    ]
    return {
        "flight": flight_number,
        "baggage": flight_baggage,
        "count": len(flight_baggage),
    }


@app.get("/dashboard/stats")
async def get_dashboard_stats(current_user_id: str = Depends(verify_token)):
    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admins can view dashboard")

    total_baggage = len(baggage_db)
    status_counts = {}

    for baggage in baggage_db.values():
        status = baggage["status"]
        status_counts[status] = status_counts.get(status, 0) + 1

    # Get recent transactions (last 10 baggage updates)
    recent_baggage = sorted(
        baggage_db.values(), key=lambda x: x["updatedAt"], reverse=True
    )[:10]

    # Get recent tracking events (last 20 events)
    recent_events = sorted(
        tracking_events_db.values(), key=lambda x: x["timestamp"], reverse=True
    )[:20]

    # Combine recent activities
    recent_activities = []

    # Add baggage updates
    for baggage in recent_baggage:
        recent_activities.append(
            {
                "type": "baggage_update",
                "id": baggage["id"],
                "baggageId": baggage["id"],
                "passengerName": baggage["passengerName"],
                "pnr": baggage["pnr"],
                "status": baggage["status"],
                "location": baggage["currentLocation"],
                "timestamp": baggage["updatedAt"],
                "flightNumber": baggage["flightNumber"],
            }
        )

    # Add tracking events
    for event in recent_events:
        baggage = baggage_db.get(event["baggageId"])
        if baggage:
            recent_activities.append(
                {
                    "type": "tracking_event",
                    "id": event["id"],
                    "baggageId": event["baggageId"],
                    "passengerName": baggage["passengerName"],
                    "pnr": baggage["pnr"],
                    "status": event["status"],
                    "location": event["location"],
                    "timestamp": event["timestamp"],
                    "scannedBy": event.get("scannedBy"),
                    "method": event["method"],
                    "flightNumber": baggage["flightNumber"],
                }
            )

    # Sort all activities by timestamp and take the most recent 15
    recent_activities.sort(key=lambda x: x["timestamp"], reverse=True)
    recent_activities = recent_activities[:15]

    return {
        "totalBaggage": total_baggage,
        "statusCounts": status_counts,
        "recentActivities": recent_activities,
        "totalFlights": len(flights_db),
        "totalUsers": len([u for u in users_db.values() if u["role"] == "user"]),
        "totalAdmins": len([u for u in users_db.values() if u["role"] == "admin"]),
    }


# Initialize data on startup
init_admin_users()
init_sample_flights()
init_sample_users()
init_sample_baggage()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
