"""
Service using official Vertex AI SDK instead of REST API
"""
from typing import Dict, Any, Optional
import logging
from google.cloud import aiplatform

logger = logging.getLogger(__name__)


class VertexSDKService:
    """Use official SDK to interact with reasoning engine"""
    
    def __init__(self, project_id: str, location: str, engine_id: str):
        """
        Initialize with reasoning engine details
        
        Args:
            project_id: GCP project ID
            location: Region (e.g., us-central1)
            engine_id: Reasoning engine ID
        """
        self.project_id = project_id
        self.location = location
        self.engine_id = engine_id
        self.enabled = False
        
        try:
            # Initialize Vertex AI
            aiplatform.init(project=project_id, location=location)
            
            # Get the reasoning engine resource name
            self.resource_name = f"projects/{project_id}/locations/{location}/reasoningEngines/{engine_id}"
            
            self.enabled = True
            logger.info(f"✅ Vertex AI SDK initialized")
            logger.info(f"📍 Resource: {self.resource_name}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Vertex AI SDK: {e}")
            self.enabled = False
    
    async def query(self, message: str, user_id: str = "default", session_id: str = "default") -> Dict[str, Any]:
        """
        Send query using SDK
        
        Args:
            message: User message
            user_id: User ID
            session_id: Session ID
            
        Returns:
            Response dict
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "SDK not initialized"
            }
        
        try:
            from google.cloud.aiplatform_v1beta1 import ReasoningEngineServiceClient
            
            client = ReasoningEngineServiceClient()
            
            # Try to query the reasoning engine
            request = {
                "reasoning_engine": self.resource_name,
                "input": {
                    "prompt": message
                }
            }
            
            logger.info(f"🚀 Calling reasoning engine via SDK...")
            
            response = client.query_reasoning_engine(request=request)
            
            logger.info(f"✅ Got response from SDK")
            
            return {
                "success": True,
                "response": str(response),
                "session_id": session_id
            }
            
        except Exception as e:
            logger.error(f"❌ SDK error: {e}")
            logger.exception(e)
            return {
                "success": False,
                "error": str(e)
            }


# Singleton
_sdk_service: Optional[VertexSDKService] = None


def initialize_sdk_service(project_id: str, location: str, engine_id: str):
    """Initialize SDK service"""
    global _sdk_service
    _sdk_service = VertexSDKService(project_id, location, engine_id)


def get_sdk_service() -> Optional[VertexSDKService]:
    """Get SDK service instance"""
    return _sdk_service
