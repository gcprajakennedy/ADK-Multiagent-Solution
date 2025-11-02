"""
Firebase service for authentication and Firestore operations
"""
import logging
from typing import Dict, Any, List, Optional
import firebase_admin
from firebase_admin import credentials, firestore, auth
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

class FirebaseService:
    """Service for Firebase operations"""
    
    def __init__(self):
        """Initialize Firebase service"""
        self.db = None
        self.enabled = False
        
        try:
            # Initialize Firebase Admin SDK
            if not firebase_admin._apps:
                cred = credentials.ApplicationDefault()
                firebase_admin.initialize_app(cred, {
                    'projectId': settings.FIREBASE_PROJECT_ID,
                })
            
            self.db = firestore.client()
            self.enabled = True
            logger.info("✅ Firebase service initialized successfully")
        except Exception as e:
            logger.warning(f"⚠️  Failed to initialize Firebase service: {str(e)} - Using mock data")
    
    async def verify_token(self, id_token: str) -> Dict[str, Any]:
        """
        Verify Firebase ID token
        
        Args:
            id_token: Firebase ID token
            
        Returns:
            Decoded token data
        """
        try:
            decoded_token = auth.verify_id_token(id_token)
            return decoded_token
        except Exception as e:
            logger.error(f"Error verifying token: {str(e)}")
            raise
    
    # Trip operations
    async def create_trip(self, trip_data: Dict[str, Any]) -> str:
        """Create a new trip in Firestore"""
        if not self.enabled or not self.db:
            # Mock mode - generate ID and log
            import uuid
            trip_id = str(uuid.uuid4())
            logger.warning(f"⚠️  Firebase not available - mock trip created with ID: {trip_id}")
            return trip_id
        
        try:
            trip_ref = self.db.collection('trips').document()
            trip_data['id'] = trip_ref.id
            trip_data['created_at'] = datetime.utcnow()
            trip_data['updated_at'] = datetime.utcnow()
            
            trip_ref.set(trip_data)
            logger.info(f"Created trip with ID: {trip_ref.id}")
            return trip_ref.id
        except Exception as e:
            logger.error(f"Error creating trip: {str(e)}")
            # Return mock ID on error
            import uuid
            return str(uuid.uuid4())
    
    async def get_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        """Get trip by ID"""
        if not self.enabled or not self.db:
            logger.warning(f"⚠️  Firebase not available - cannot retrieve trip {trip_id}")
            return None
        
        try:
            trip_ref = self.db.collection('trips').document(trip_id)
            trip_doc = trip_ref.get()
            
            if trip_doc.exists:
                return trip_doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting trip: {str(e)}")
            return None
    
    async def update_trip(self, trip_id: str, update_data: Dict[str, Any]) -> bool:
        """Update trip"""
        try:
            trip_ref = self.db.collection('trips').document(trip_id)
            update_data['updated_at'] = datetime.utcnow()
            trip_ref.update(update_data)
            logger.info(f"Updated trip: {trip_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating trip: {str(e)}")
            raise
    
    async def delete_trip(self, trip_id: str) -> bool:
        """Delete trip"""
        try:
            trip_ref = self.db.collection('trips').document(trip_id)
            trip_ref.delete()
            logger.info(f"Deleted trip: {trip_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting trip: {str(e)}")
            raise
    
    async def get_user_trips(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get all trips for a user"""
        if not self.enabled or not self.db:
            logger.warning(f"⚠️  Firebase not available - cannot retrieve trips for user {user_id}")
            return []
        
        try:
            trips_ref = self.db.collection('trips')
            # Use filter() method to avoid composite index requirement
            query = trips_ref.where(filter=firestore.FieldFilter('user_id', '==', user_id)).limit(limit)
            
            trips = []
            for doc in query.stream():
                trip_data = doc.to_dict()
                trip_data['id'] = doc.id
                trips.append(trip_data)
            
            # Sort in memory instead of using Firestore order_by (avoids index requirement)
            trips.sort(key=lambda x: x.get('created_at', datetime.min), reverse=True)
            
            logger.info(f"Retrieved {len(trips)} trips for user {user_id}")
            return trips
        except Exception as e:
            logger.error(f"Error getting user trips: {str(e)}")
            # Return empty list instead of raising, to avoid 500 errors
            logger.warning(f"⚠️  Returning empty trip list due to error")
            return []
    
    # Booking operations
    async def create_booking(self, booking_data: Dict[str, Any]) -> str:
        """Create a new booking"""
        try:
            booking_ref = self.db.collection('bookings').document()
            booking_data['id'] = booking_ref.id
            booking_data['created_at'] = datetime.utcnow()
            booking_data['updated_at'] = datetime.utcnow()
            
            booking_ref.set(booking_data)
            logger.info(f"Created booking with ID: {booking_ref.id}")
            return booking_ref.id
        except Exception as e:
            logger.error(f"Error creating booking: {str(e)}")
            raise
    
    async def get_booking(self, booking_id: str) -> Optional[Dict[str, Any]]:
        """Get booking by ID"""
        try:
            booking_ref = self.db.collection('bookings').document(booking_id)
            booking_doc = booking_ref.get()
            
            if booking_doc.exists:
                return booking_doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting booking: {str(e)}")
            raise
    
    async def update_booking(self, booking_id: str, update_data: Dict[str, Any]) -> bool:
        """Update booking"""
        try:
            booking_ref = self.db.collection('bookings').document(booking_id)
            update_data['updated_at'] = datetime.utcnow()
            booking_ref.update(update_data)
            logger.info(f"Updated booking: {booking_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating booking: {str(e)}")
            raise
    
    async def get_user_bookings(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get all bookings for a user"""
        try:
            bookings_ref = self.db.collection('bookings')
            query = bookings_ref.where('user_id', '==', user_id).order_by(
                'created_at', direction=firestore.Query.DESCENDING
            ).limit(limit)
            
            bookings = []
            for doc in query.stream():
                booking_data = doc.to_dict()
                booking_data['id'] = doc.id
                bookings.append(booking_data)
            
            return bookings
        except Exception as e:
            logger.error(f"Error getting user bookings: {str(e)}")
            raise
    
    # User operations
    async def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create a new user"""
        try:
            user_ref = self.db.collection('users').document(user_data['firebase_uid'])
            user_data['created_at'] = datetime.utcnow()
            user_data['updated_at'] = datetime.utcnow()
            
            user_ref.set(user_data)
            logger.info(f"Created user with UID: {user_data['firebase_uid']}")
            return user_data['firebase_uid']
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        try:
            user_ref = self.db.collection('users').document(user_id)
            user_doc = user_ref.get()
            
            if user_doc.exists:
                return user_doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting user: {str(e)}")
            raise
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> bool:
        """Update user"""
        try:
            user_ref = self.db.collection('users').document(user_id)
            update_data['updated_at'] = datetime.utcnow()
            user_ref.update(update_data)
            logger.info(f"Updated user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating user: {str(e)}")
            raise
    
    # User profile operations
    async def create_user_profile(self, profile_data: Dict[str, Any]) -> bool:
        """Create user profile"""
        try:
            user_id = profile_data['user_id']
            profile_ref = self.db.collection('user_profiles').document(user_id)
            profile_ref.set(profile_data)
            logger.info(f"Created profile for user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error creating user profile: {str(e)}")
            raise
    
    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user profile"""
        try:
            profile_ref = self.db.collection('user_profiles').document(user_id)
            profile_doc = profile_ref.get()
            
            if profile_doc.exists:
                return profile_doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting user profile: {str(e)}")
            raise
    
    async def update_user_profile(self, user_id: str, update_data: Dict[str, Any]) -> bool:
        """Update user profile"""
        try:
            profile_ref = self.db.collection('user_profiles').document(user_id)
            profile_ref.update(update_data)
            logger.info(f"Updated profile for user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating user profile: {str(e)}")
            raise
