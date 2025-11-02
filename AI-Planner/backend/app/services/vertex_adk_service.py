"""
Service for ADK-deployed Reasoning Engine using Python SDK
Based on the actual deployment in backend/deployment/deploy.py
"""
from typing import Dict, Any, Optional
import logging
import asyncio
from google.adk.sessions import VertexAiSessionService
from vertexai import agent_engines
import vertexai

logger = logging.getLogger(__name__)


class VertexADKService:
    """Service using ADK SDK to interact with deployed reasoning engine"""
    
    def __init__(self, project_id: str, location: str, resource_name: str):
        """
        Initialize ADK service
        
        Args:
            project_id: GCP project ID (e.g., "integral-accord-472414-t0")
            location: Region (e.g., "us-central1")
            resource_name: Full resource name of deployed reasoning engine
        """
        self.project_id = project_id
        self.location = location
        self.resource_name = resource_name
        self.enabled = False
        self.session_service = None
        self.remote_agent = None
        
        try:
            # Initialize Vertex AI
            vertexai.init(project=project_id, location=location)
            
            # Create session service
            self.session_service = VertexAiSessionService(project_id, location)
            
            # Get the remote agent
            self.remote_agent = agent_engines.get(resource_name)
            
            self.enabled = True
            logger.info(f"✅ ADK Service initialized")
            logger.info(f"📍 Project: {project_id}")
            logger.info(f"📍 Location: {location}")
            logger.info(f"📍 Resource: {resource_name}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize ADK service: {e}")
            logger.exception(e)
            self.enabled = False
    
    async def query(
        self,
        message: str,
        user_id: str = "web_user",
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Send query using ADK session-based approach
        
        Args:
            message: User message
            user_id: User ID
            session_id: Optional existing session ID
            
        Returns:
            Response dict with success, response, and session_id
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "ADK service not initialized"
            }
        
        try:
            # Create new session if not provided
            if not session_id:
                logger.info(f"🔄 Creating new session for user: {user_id}")
                session = await self.session_service.create_session(
                    app_name=self.resource_name,
                    user_id=user_id
                )
                session_id = session.id
                logger.info(f"✅ Session created: {session_id}")
            
            # Send message naturally to reasoning engine
            logger.info(f"💬 Sending message to reasoning engine...")
            logger.info(f"📝 Message: {message[:100]}...")
            
            text_responses = []
            
            # Use stream_query - let agents work naturally
            for event in self.remote_agent.stream_query(
                user_id=user_id,
                session_id=session_id,
                message=message  # Send original message without modifications
            ):
                # Only extract user-facing text responses, ignore internal agent operations
                try:
                    if isinstance(event, dict):
                        # Get content parts
                        if 'content' in event and 'parts' in event['content']:
                            for part in event['content']['parts']:
                                # Only add text parts (ignore function_call, function_response)
                                if isinstance(part, dict) and 'text' in part:
                                    text_content = part['text'].strip()
                                    if text_content:  # Only non-empty text
                                        text_responses.append(text_content)
                                        logger.info(f"📝 Captured text response: {text_content[:100]}...")
                except Exception as e:
                    logger.debug(f"Error parsing event: {e}")
            
            # Join all text responses
            if text_responses:
                full_response = "\n\n".join(text_responses)
            else:
                # If no text found, agent might not have generated a response yet
                full_response = "I'm working on your request. The AI agents are gathering information. Please wait a moment or try asking again."
            
            logger.info(f"✅ Received response ({len(full_response)} chars)")
            
            return {
                "success": True,
                "response": full_response,
                "session_id": session_id,
                "mode": "vertex_adk"
            }
            
        except Exception as e:
            logger.error(f"❌ Error in ADK query: {e}")
            logger.exception(e)
            return {
                "success": False,
                "error": str(e),
                "session_id": session_id
            }


# Singleton instance
_adk_service: Optional[VertexADKService] = None


def initialize_adk_service(project_id: str, location: str, resource_name: str):
    """Initialize the ADK service"""
    global _adk_service
    try:
        _adk_service = VertexADKService(project_id, location, resource_name)
        logger.info("✅ ADK service singleton initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize ADK service: {e}")
        _adk_service = None


def get_adk_service() -> Optional[VertexADKService]:
    """Get the ADK service instance"""
    return _adk_service


def is_adk_available() -> bool:
    """Check if ADK service is available"""
    return _adk_service is not None and _adk_service.enabled
