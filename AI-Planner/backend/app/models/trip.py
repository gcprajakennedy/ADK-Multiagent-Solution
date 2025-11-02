"""
Trip data models
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, date
from enum import Enum

class TripTheme(str, Enum):
    """Trip theme categories"""
    HERITAGE = "heritage"
    ADVENTURE = "adventure"
    NIGHTLIFE = "nightlife"
    BEACH = "beach"
    MOUNTAIN = "mountain"
    WILDLIFE = "wildlife"
    SPIRITUAL = "spiritual"
    FAMILY = "family"
    ROMANTIC = "romantic"
    SHOPPING = "shopping"

class TripStatus(str, Enum):
    """Trip status"""
    DRAFT = "draft"
    PLANNING = "planning"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class AccommodationType(str, Enum):
    """Accommodation types"""
    HOTEL = "hotel"
    RESORT = "resort"
    HOMESTAY = "homestay"
    HOSTEL = "hostel"
    APARTMENT = "apartment"
    VILLA = "villa"

class TransportMode(str, Enum):
    """Transport modes"""
    FLIGHT = "flight"
    TRAIN = "train"
    BUS = "bus"
    CAR = "car"
    TAXI = "taxi"
    BIKE = "bike"

class Location(BaseModel):
    """Location information"""
    name: str
    address: Optional[str] = None
    city: str
    state: str
    country: str = "India"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    place_id: Optional[str] = None

class Activity(BaseModel):
    """Activity details"""
    id: Optional[str] = None
    name: str
    description: str
    location: Location
    duration_minutes: int
    cost: float
    category: str
    rating: Optional[float] = None
    booking_url: Optional[str] = None
    time_slot: Optional[str] = None

class DayItinerary(BaseModel):
    """Single day itinerary"""
    day_number: int
    date: date
    title: str
    description: Optional[str] = None
    activities: List[Activity]
    accommodation: Optional[str] = None  # Changed from Dict to str - accommodation description
    meals_included: List[str] = Field(default_factory=list)
    total_cost: float = 0.0
    notes: Optional[str] = None

class TransportDetails(BaseModel):
    """Transport details"""
    mode: TransportMode
    from_location: Location
    to_location: Location
    departure_time: Optional[datetime] = None
    arrival_time: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    cost: float
    booking_reference: Optional[str] = None
    provider: Optional[str] = None

class CostBreakdown(BaseModel):
    """Cost breakdown"""
    accommodation: float = 0.0
    transport: float = 0.0
    activities: float = 0.0
    meals: float = 0.0
    miscellaneous: float = 0.0
    total: float = 0.0
    currency: str = "INR"

class TripPreferences(BaseModel):
    """User trip preferences"""
    themes: List[TripTheme]
    accommodation_type: AccommodationType = AccommodationType.HOTEL
    transport_preference: List[TransportMode] = Field(default_factory=list)
    dietary_restrictions: List[str] = Field(default_factory=list)
    accessibility_needs: List[str] = Field(default_factory=list)
    pace: str = "moderate"  # relaxed, moderate, fast
    group_type: str = "solo"  # solo, couple, family, friends

class TripRequest(BaseModel):
    """Trip generation request"""
    destination: str
    start_date: date
    end_date: date
    budget: float
    num_travelers: int = 1
    preferences: TripPreferences
    language: str = "en"
    special_requirements: Optional[str] = None

class Trip(BaseModel):
    """Complete trip model with all USP features"""
    id: Optional[str] = None
    user_id: str
    title: str
    destination: Location
    start_date: date
    end_date: date
    duration_days: int
    num_travelers: int
    budget: float
    preferences: TripPreferences
    status: TripStatus = TripStatus.DRAFT
    itinerary: List[DayItinerary]
    transport: List[TransportDetails] = Field(default_factory=list)
    cost_breakdown: CostBreakdown
    total_cost: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Enhanced USP fields
    weather_forecast: Optional[List[Dict[str, Any]]] = None  # Weather for each day
    clothing_suggestions: Optional[Dict[str, Any]] = None  # What to pack
    emergency_contacts: Optional[Dict[str, Any]] = None  # Emergency numbers, hospitals
    safety_info: Optional[List[Dict[str, Any]]] = None  # Safety alerts and tips
    cultural_insights: Optional[Dict[str, Any]] = None  # Local customs, etiquette, hidden gems
    seasonal_tips: Optional[Dict[str, Any]] = None  # Best time, activities
    tips_and_recommendations: List[str] = Field(default_factory=list)
    
    # Legacy field for backward compatibility
    weather_info: Optional[Dict[str, Any]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "title": "Amazing Rajasthan Heritage Tour",
                "destination": {
                    "name": "Jaipur",
                    "city": "Jaipur",
                    "state": "Rajasthan",
                    "country": "India"
                },
                "start_date": "2024-12-01",
                "end_date": "2024-12-05",
                "duration_days": 5,
                "num_travelers": 2,
                "budget": 50000,
                "status": "draft"
            }
        }

class TripUpdateRequest(BaseModel):
    """Trip update request"""
    title: Optional[str] = None
    budget: Optional[float] = None
    preferences: Optional[TripPreferences] = None
    status: Optional[TripStatus] = None

class TripResponse(BaseModel):
    """Trip response"""
    success: bool
    message: str
    trip: Optional[Trip] = None
    
class TripListResponse(BaseModel):
    """List of trips response"""
    success: bool
    trips: List[Trip]
    total: int
