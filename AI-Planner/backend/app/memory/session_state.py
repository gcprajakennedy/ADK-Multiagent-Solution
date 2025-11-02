"""
Session State Management for Agent Context
"""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import json
import logging

logger = logging.getLogger(__name__)


class SessionState:
    """Manages conversation state and trip context for a user session"""
    
    def __init__(self, session_id: str, user_id: Optional[str] = None):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = datetime.utcnow()
        self.last_accessed = datetime.utcnow()
        
        # Session data
        self.context: Dict[str, Any] = {
            "user_preferences": {},
            "current_itinerary": None,
            "booking_info": None,
            "conversation_history": [],
            "current_agent": "root",
            "previous_agent": None,
        }
    
    def update_context(self, key: str, value: Any):
        """Update a context value"""
        self.context[key] = value
        self.last_accessed = datetime.utcnow()
        logger.info(f"Session {self.session_id}: Updated {key}")
    
    def get_context(self, key: str, default: Any = None) -> Any:
        """Get a context value"""
        self.last_accessed = datetime.utcnow()
        return self.context.get(key, default)
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        self.context["conversation_history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })
        self.last_accessed = datetime.utcnow()
    
    def get_full_context(self) -> Dict[str, Any]:
        """Get the complete session context"""
        self.last_accessed = datetime.utcnow()
        return self.context.copy()
    
    def is_expired(self, ttl_hours: int = 24) -> bool:
        """Check if session has expired"""
        expiry_time = self.last_accessed + timedelta(hours=ttl_hours)
        return datetime.utcnow() > expiry_time
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize session to dictionary"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "last_accessed": self.last_accessed.isoformat(),
            "context": self.context
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionState":
        """Deserialize session from dictionary"""
        session = cls(data["session_id"], data.get("user_id"))
        session.created_at = datetime.fromisoformat(data["created_at"])
        session.last_accessed = datetime.fromisoformat(data["last_accessed"])
        session.context = data["context"]
        return session


class SessionManager:
    """Manages multiple user sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, SessionState] = {}
    
    def create_session(self, user_id: Optional[str] = None) -> SessionState:
        """Create a new session"""
        import uuid
        session_id = f"session_{uuid.uuid4().hex[:16]}"
        session = SessionState(session_id, user_id)
        self.sessions[session_id] = session
        logger.info(f"Created session: {session_id}")
        return session
    
    def get_session(self, session_id: str) -> Optional[SessionState]:
        """Get an existing session"""
        session = self.sessions.get(session_id)
        if session and not session.is_expired():
            return session
        elif session:
            # Remove expired session
            del self.sessions[session_id]
            logger.info(f"Removed expired session: {session_id}")
        return None
    
    def get_or_create_session(self, session_id: Optional[str] = None, user_id: Optional[str] = None) -> SessionState:
        """Get existing session or create new one"""
        if session_id:
            session = self.get_session(session_id)
            if session:
                return session
        return self.create_session(user_id)
    
    def delete_session(self, session_id: str):
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")
    
    def cleanup_expired_sessions(self):
        """Remove all expired sessions"""
        expired = [
            sid for sid, session in self.sessions.items()
            if session.is_expired()
        ]
        for sid in expired:
            del self.sessions[sid]
        if expired:
            logger.info(f"Cleaned up {len(expired)} expired sessions")
    
    def get_active_sessions_count(self) -> int:
        """Get count of active sessions"""
        return len(self.sessions)


# Global session manager instance
session_manager = SessionManager()
