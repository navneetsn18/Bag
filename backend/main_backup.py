from fastapi import FastAPI, HTTPException, Depends, status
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

app = FastAPI(title="Baggage Tracking System API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # NextJS dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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


# Initialize data on startup
init_admin_users()
init_sample_flights()


# Pydantic models
class UserLogin(BaseModel):
    email: str
    password: str


class UserCreate(BaseModel):
    email: str
    name: str
    password: str


class BaggageCreate(BaseModel):
    pnr: str
    passengerName: str
    passengerEmail: Optional[str] = None
    flightNumber: str
    bags: List[Dict[str, Any]]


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
    current_user = users_db.get(current_user_id)
    if not current_user or current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admins can create baggage")

    created_baggage = []

    for bag in baggage_data.bags:
        baggage_id = str(uuid.uuid4())
        qr_code = generate_qr_code(baggage_id)

        baggage_item = {
            "id": baggage_id,
            "pnr": baggage_data.pnr,
            "passengerName": baggage_data.passengerName,
            "passengerEmail": baggage_data.passengerEmail,
            "flightNumber": baggage_data.flightNumber,
            "origin": flights_db[baggage_data.flightNumber]["origin"],
            "destination": flights_db[baggage_data.flightNumber]["destination"],
            "status": "checked_in",
            "currentLocation": current_user["location"],
            "qrCode": qr_code,
            "weight": bag.get("weight"),
            "description": bag.get("description"),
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

    # Get last updated baggage
    last_updated = None
    if baggage_db:
        last_updated = max(baggage_db.values(), key=lambda x: x["updatedAt"])

    return {
        "totalBaggage": total_baggage,
        "statusCounts": status_counts,
        "lastUpdated": last_updated,
        "totalFlights": len(flights_db),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
