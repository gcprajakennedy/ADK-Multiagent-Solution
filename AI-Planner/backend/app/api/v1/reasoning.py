"""
Direct Vertex AI Reasoning Engine API - Simple text in, response out
Uses ADK SDK for deployed reasoning engine
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

from app.services.vertex_adk_service import get_adk_service, is_adk_available

logger = logging.getLogger(__name__)
router = APIRouter()


class ReasoningRequest(BaseModel):
    """Simple text prompt request"""
    prompt: str
    session_id: Optional[str] = None


class ReasoningResponse(BaseModel):
    """Simple response from reasoning engine"""
    response: str
    session_id: str = "default"


@router.post("/query", response_model=ReasoningResponse)
async def query_reasoning_engine(request: ReasoningRequest):
    """
    Send a text prompt directly to Vertex AI Reasoning Engine using ADK SDK
    
    No validation, no formatting - just pass the text and get response
    """
    try:
        logger.info(f"📝 Received prompt: {request.prompt[:100]}...")
        
        # Check if ADK service is available
        if not is_adk_available():
            raise HTTPException(
                status_code=503,
                detail="ADK Reasoning Engine service is not available"
            )
        
        # Get the ADK service
        adk_service = get_adk_service()
        
        # Send prompt directly to reasoning engine via ADK SDK
        result = await adk_service.query(
            message=request.prompt,
            user_id="web_user",
            session_id=request.session_id
        )
        
        if result.get('success'):
            response_text = result.get('response', '')
            logger.info(f"✅ Got response: {len(response_text)} characters")
            
            return ReasoningResponse(
                response=response_text,
                session_id=result.get('session_id', 'default')
            )
        else:
            error_msg = result.get('error', 'Unknown error')
            logger.error(f"❌ Reasoning engine error: {error_msg}")
            raise HTTPException(
                status_code=500,
                detail=f"Reasoning engine error: {error_msg}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in query endpoint: {str(e)}")
        logger.exception(e)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process request: {str(e)}"
        )
