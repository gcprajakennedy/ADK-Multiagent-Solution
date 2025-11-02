"""
User data models
"""
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class UserPreferences(BaseModel):
    """User travel preferences"""
    preferred_language: str = "en"
    preferred_currency: str = "INR"
    favorite_destinations: List[str] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    budget_range: Optional[str] = None
    travel_style: Optional[str] = None

class User(BaseModel):
    """User model"""
    id: Optional[str] = None
    firebase_uid: str
    email: EmailStr
    display_name: Optional[str] = None
    photo_url: Optional[str] = None
    phone: Optional[str] = None
    is_verified: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    
class UserProfile(BaseModel):
    """Extended user profile"""
    user_id: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    nationality: str = "India"
    passport_number: Optional[str] = None
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    total_trips: int = 0
    total_bookings: int = 0
    
class UserResponse(BaseModel):
    """User response"""
    success: bool
    message: str
    user: Optional[User] = None
    profile: Optional[UserProfile] = None
