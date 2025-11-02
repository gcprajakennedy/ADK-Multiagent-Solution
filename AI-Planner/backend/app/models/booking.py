"""
Booking data models
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class BookingStatus(str, Enum):
    """Booking status"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    FAILED = "failed"

class PaymentStatus(str, Enum):
    """Payment status"""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentMethod(str, Enum):
    """Payment methods"""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    UPI = "upi"
    NET_BANKING = "net_banking"
    WALLET = "wallet"

class BookingItem(BaseModel):
    """Individual booking item"""
    type: str  # flight, hotel, activity, transport
    name: str
    description: Optional[str] = None
    quantity: int = 1
    unit_price: float
    total_price: float
    booking_details: Dict[str, Any] = Field(default_factory=dict)
    vendor: Optional[str] = None
    confirmation_number: Optional[str] = None

class TravelerInfo(BaseModel):
    """Traveler information"""
    first_name: str
    last_name: str
    email: str
    phone: str
    date_of_birth: Optional[str] = None
    passport_number: Optional[str] = None
    nationality: str = "India"

class BookingRequest(BaseModel):
    """Booking creation request"""
    trip_id: str
    user_id: str
    travelers: List[TravelerInfo]
    items: List[BookingItem]
    total_amount: float
    payment_method: PaymentMethod
    special_requests: Optional[str] = None
    
class Booking(BaseModel):
    """Booking model"""
    id: Optional[str] = None
    trip_id: str
    user_id: str
    booking_reference: str
    status: BookingStatus = BookingStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    travelers: List[TravelerInfo]
    items: List[BookingItem]
    subtotal: float
    taxes: float = 0.0
    service_fee: float = 0.0
    total_amount: float
    currency: str = "INR"
    payment_method: PaymentMethod
    payment_id: Optional[str] = None
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    razorpay_signature: Optional[str] = None
    special_requests: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    confirmed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "trip_id": "trip123",
                "user_id": "user123",
                "booking_reference": "BKG123456",
                "status": "confirmed",
                "payment_status": "success",
                "total_amount": 45000,
                "currency": "INR"
            }
        }

class BookingResponse(BaseModel):
    """Booking response"""
    success: bool
    message: str
    booking: Optional[Booking] = None
    payment_url: Optional[str] = None

class BookingListResponse(BaseModel):
    """List of bookings response"""
    success: bool
    bookings: List[Booking]
    total: int

class PaymentRequest(BaseModel):
    """Payment processing request"""
    booking_id: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class PaymentResponse(BaseModel):
    """Payment response"""
    success: bool
    message: str
    payment_id: Optional[str] = None
    status: Optional[PaymentStatus] = None
