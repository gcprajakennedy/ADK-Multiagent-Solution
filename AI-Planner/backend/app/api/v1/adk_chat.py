"""
ADK Agent Integration for FastAPI
Allows local testing of ADK agents before cloud deployment
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any
from pydantic import BaseModel
import logging
import sys
import os

# Add parent directory to import travel_concierge
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from travel_concierge.agent import root_agent
from google.adk import Runner
from app.memory.session_state import session_manager

logger = logging.getLogger(__name__)
router = APIRouter()


class ADKChatRequest(BaseModel):
    """Request model for ADK agent chat"""
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None


class ADKChatResponse(BaseModel):
    """Response model for ADK agent chat"""
    response: str
    agent: str
    session_id: str
    metadata: Dict[str, Any]


@router.post("/chat", response_model=ADKChatResponse)
async def adk_chat(request: ADKChatRequest):
    """
    Chat with ADK agents locally (before deployment)
    
    This uses the same agent structure that will be deployed to Vertex AI,
    but runs locally for testing.
    """
    try:
        # Get or create session
        session = session_manager.get_or_create_session(
            session_id=request.session_id,
            user_id=request.user_id or "test_user"
        )
        
        # Add message to history
        session.add_message("user", request.message)
        
        # Create runner for local execution
        runner = Runner(agent=root_agent)
        
        # Run agent
        result = await runner.run_async(
            user_message=request.message,
            user_id=request.user_id or "test_user",
            session_id=session.session_id,
        )
        
        # Extract response
        response_text = result.message if hasattr(result, 'message') else str(result)
        agent_name = result.agent_name if hasattr(result, 'agent_name') else "root_agent"
        
        # Add to session history
        session.add_message(agent_name, response_text)
        
        return ADKChatResponse(
            response=response_text,
            agent=agent_name,
            session_id=session.session_id,
            metadata={
                "mode": "local_adk",
                "model": "gemini-1.5-pro"
            }
        )
    
    except Exception as e:
        logger.error(f"Error in ADK chat: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def adk_status():
    """Get status of ADK agents"""
    try:
        return {
            "success": True,
            "mode": "local",
            "agents": {
                "root_agent": {
                    "name": "root_agent",
                    "model": "gemini-1.5-pro",
                    "sub_agents": ["inspiration_agent", "planning_agent", "booking_agent"]
                },
                "inspiration_agent": {
                    "name": "inspiration_agent",
                    "model": "gemini-1.5-pro"
                },
                "planning_agent": {
                    "name": "planning_agent",
                    "model": "gemini-1.5-pro"
                },
                "booking_agent": {
                    "name": "booking_agent",
                    "model": "gemini-1.5-pro"
                }
            },
            "deployment": "Use deployment/deploy.py to deploy to Vertex AI"
        }
    except Exception as e:
        logger.error(f"Error getting ADK status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/info")
async def adk_info():
    """Get information about ADK deployment"""
    return {
        "success": True,
        "description": "Google ADK Multi-Agent Travel Concierge",
        "local_testing": "Available via /api/v1/adk/chat",
        "cloud_deployment": {
            "command": "python deployment/deploy.py --create --project_id=YOUR_PROJECT --bucket=YOUR_BUCKET",
            "documentation": "See PRODUCTION_DEPLOYMENT.md"
        },
        "structure": {
            "root_agent": "Orchestrates all sub-agents",
            "inspiration_agent": "Destination suggestions",
            "planning_agent": "Itinerary creation",
            "booking_agent": "Reservations and payments"
        }
    }
