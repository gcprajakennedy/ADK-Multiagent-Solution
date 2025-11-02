"""
Service for interacting with deployed Vertex AI Reasoning Engine via Python SDK
Uses Google ADK (Agent Development Kit) session-based approach
"""
from typing import Optional, Dict, Any
import logging
import json
from google.adk.sessions import VertexAiSessionService
from vertexai import agent_engines
import vertexai

logger = logging.getLogger(__name__)


class VertexReasoningEngineService:
    """Service to interact with deployed Vertex AI Reasoning Engine"""
    
    def __init__(self, endpoint_url: str):
        """
        Initialize service with reasoning engine endpoint
        
        Args:
            endpoint_url: Full endpoint URL
                e.g., "https://us-central1-aiplatform.googleapis.com/v1/projects/.../reasoningEngines/..."
        """
        self.endpoint_url = endpoint_url.rstrip('/')
        # Try both query endpoints
        self.query_endpoint = f"{self.endpoint_url}:query"
        self.stream_query_endpoint = f"{self.endpoint_url}:streamQuery"
        self.enabled = False
        self.credentials = None
        
        try:
            # Get Google Cloud credentials
            self.credentials, project = default()
            if self.credentials.expired or not self.credentials.valid:
                self.credentials.refresh(Request())
            
            self.enabled = True
            logger.info(f"✅ Vertex AI Reasoning Engine service initialized")
            logger.info(f"📍 Query Endpoint: {self.query_endpoint}")
            logger.info(f"📍 Stream Query Endpoint: {self.stream_query_endpoint}")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Vertex AI Reasoning Engine: {str(e)}")
            logger.exception(e)
    
    def _get_auth_token(self) -> str:
        """Get fresh authentication token"""
        try:
            if self.credentials.expired or not self.credentials.valid:
                self.credentials.refresh(Request())
            return self.credentials.token
        except Exception as e:
            logger.error(f"Failed to get auth token: {e}")
            raise
    
    async def generate_trip_itinerary(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        budget: float,
        num_travelers: int,
        preferences: Dict[str, Any],
        special_requirements: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate trip itinerary using Vertex AI Reasoning Engine
        
        Args:
            destination: Destination city/location
            start_date: Trip start date (YYYY-MM-DD)
            end_date: Trip end date (YYYY-MM-DD)
            budget: Total budget
            num_travelers: Number of travelers
            preferences: User preferences (themes, accommodation, pace, etc.)
            special_requirements: Optional special requirements
            
        Returns:
            Complete itinerary with all details
        """
        if not self.enabled:
            raise Exception("Vertex AI Reasoning Engine not available")
        
        try:
            # Build the prompt for trip generation
            themes = preferences.get('themes', [])
            accommodation_type = preferences.get('accommodation_type', 'hotel')
            pace = preferences.get('pace', 'moderate')
            group_type = preferences.get('group_type', 'solo')
            
            # If special_requirements contains a full prompt, use it directly
            if special_requirements and len(special_requirements) > 100:
                # User provided a full natural language prompt
                prompt = f"""{special_requirements}

Please provide a detailed day-by-day itinerary in JSON format with the following structure:
{{
  "trip_summary": {{
    "title": "Trip title",
    "description": "Brief description",
    "total_cost": {budget},
    "duration_days": number_of_days
  }},
  "itinerary": [
    {{
      "day_number": 1,
      "date": "YYYY-MM-DD",
      "title": "Day title",
      "description": "Day description",
      "activities": [
        {{
          "name": "Activity name",
          "description": "Activity description",
          "duration_minutes": 120,
          "cost": 500,
          "category": "sightseeing|dining|entertainment|shopping",
          "time_slot": "morning|afternoon|evening"
        }}
      ],
      "accommodation": "Hotel name and details",
      "meals": ["breakfast", "lunch", "dinner"],
      "estimated_cost": 5000
    }}
  ],
  "cost_breakdown": {{
    "accommodation": 15000,
    "transport": 8000,
    "activities": 12000,
    "meals": 7000,
    "miscellaneous": 3000
  }},
  "packing_suggestions": ["item1", "item2"],
  "weather_notes": "Expected weather during the trip",
  "local_tips": ["tip1", "tip2"]
}}

Generate a comprehensive, realistic itinerary that matches the budget and preferences."""
            else:
                # Standard structured prompt
                prompt = f"""Generate a complete travel itinerary with the following details:

Destination: {destination}
Start Date: {start_date}
End Date: {end_date}
Budget: ₹{budget:,.0f}
Number of Travelers: {num_travelers}
Interests: {', '.join(themes) if themes else 'General sightseeing'}
Accommodation Type: {accommodation_type}
Travel Pace: {pace}
Group Type: {group_type}
{f'Special Requirements: {special_requirements}' if special_requirements else ''}

Please provide a detailed day-by-day itinerary in JSON format with the following structure:
{{
  "trip_summary": {{
    "title": "Trip title",
    "description": "Brief description",
    "total_cost": {budget},
    "duration_days": number_of_days
  }},
  "itinerary": [
    {{
      "day_number": 1,
      "date": "YYYY-MM-DD",
      "title": "Day title",
      "description": "Day description",
      "activities": [
        {{
          "name": "Activity name",
          "description": "Activity description",
          "duration_minutes": 120,
          "cost": 500,
          "category": "sightseeing|dining|entertainment|shopping",
          "time_slot": "morning|afternoon|evening"
        }}
      ],
      "accommodation": "Hotel name and details",
      "meals": ["breakfast", "lunch", "dinner"],
      "estimated_cost": 5000
    }}
  ],
  "cost_breakdown": {{
    "accommodation": 15000,
    "transport": 8000,
    "activities": 12000,
    "meals": 7000,
    "miscellaneous": 3000
  }},
  "packing_suggestions": ["item1", "item2"],
  "weather_notes": "Expected weather during the trip",
  "local_tips": ["tip1", "tip2"]
}}

Generate a comprehensive, realistic itinerary that matches the budget and preferences."""

            # Prepare the request payload for Vertex AI Reasoning Engine
            # The API expects just 'input' parameter with the text
            payload = {
                "input": prompt
            }
            
            # Get auth token
            token = self._get_auth_token()
            
            # Make the request to Vertex AI Reasoning Engine
            async with httpx.AsyncClient(timeout=120.0) as client:
                logger.info(f"🚀 Calling Vertex AI Reasoning Engine: {self.query_endpoint}")
                
                response = await client.post(
                    self.query_endpoint,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json"
                    },
                    json=payload
                )
                
                response.raise_for_status()
                result = response.json()
                
                logger.info(f"✅ Received response from Vertex AI Reasoning Engine")
                
                # Extract the response - try multiple possible response fields
                logger.info(f"📦 Raw response keys: {list(result.keys())}")
                
                if 'output' in result:
                    response_text = result['output']
                elif 'response' in result:
                    response_text = result['response']
                elif 'prediction' in result:
                    response_text = result['prediction']
                elif 'result' in result:
                    response_text = result['result']
                else:
                    # Log the full response for debugging
                    logger.warning(f"⚠️ Unexpected response structure: {json.dumps(result, indent=2)[:500]}")
                    response_text = json.dumps(result)
                
                # Try to parse as JSON
                try:
                    # Clean the response text
                    clean_text = response_text.strip()
                    if clean_text.startswith('```json'):
                        clean_text = clean_text[7:]
                    if clean_text.endswith('```'):
                        clean_text = clean_text[:-3]
                    clean_text = clean_text.strip()
                    
                    itinerary_data = json.loads(clean_text)
                    logger.info(f"✅ Successfully parsed itinerary JSON")
                    return itinerary_data
                    
                except json.JSONDecodeError as e:
                    logger.warning(f"⚠️ Response is not valid JSON, returning as text: {e}")
                    # Return a basic structure with the text response
                    return {
                        "trip_summary": {
                            "title": f"Trip to {destination}",
                            "description": response_text[:500],
                            "total_cost": budget,
                            "duration_days": 5
                        },
                        "raw_response": response_text,
                        "itinerary": [],
                        "cost_breakdown": {
                            "accommodation": budget * 0.35,
                            "transport": budget * 0.20,
                            "activities": budget * 0.25,
                            "meals": budget * 0.15,
                            "miscellaneous": budget * 0.05
                        }
                    }
                
        except httpx.HTTPStatusError as e:
            # Log the response body for debugging
            logger.error(f"❌ HTTP error calling Vertex AI Reasoning Engine: {str(e)}")
            try:
                error_body = e.response.text
                logger.error(f"📋 Error response body: {error_body}")
            except:
                pass
            raise Exception(f"Failed to generate itinerary: {str(e)}")
        except httpx.HTTPError as e:
            logger.error(f"❌ HTTP error calling Vertex AI Reasoning Engine: {str(e)}")
            raise Exception(f"Failed to generate itinerary: {str(e)}")
        except Exception as e:
            logger.error(f"❌ Error generating itinerary: {str(e)}")
            logger.exception(e)
            raise
    
    async def query(
        self,
        message: str,
        user_id: str = "default_user",
        session_id: str = "default_session"
    ) -> Dict[str, Any]:
        """
        Send a query to the reasoning engine using streamQuery endpoint
        
        Args:
            message: User message/query
            user_id: User identifier  
            session_id: Session identifier
            
        Returns:
            Response from the reasoning engine
        """
        if not self.enabled:
            raise Exception("Vertex AI Reasoning Engine not available")
        
        try:
            token = self._get_auth_token()
            
            # Standard Vertex AI prediction format with parameters
            payload = {
                "instances": [
                    {
                        "content": message
                    }
                ],
                "parameters": {
                    "temperature": 0.7,
                    "maxOutputTokens": 2048,
                    "topP": 0.95,
                    "topK": 40
                }
            }
            
            logger.info(f"🚀 Sending query to Vertex AI Reasoning Engine")
            logger.info(f"📦 Payload: {json.dumps(payload, indent=2)[:400]}")
            
            async with httpx.AsyncClient(timeout=90.0) as client:
                # Try regular query endpoint first
                try:
                    logger.info(f"📡 Trying :query endpoint...")
                    response = await client.post(
                        self.query_endpoint,
                        headers={
                            "Authorization": f"Bearer {token}",
                            "Content-Type": "application/json"
                        },
                        json=payload
                    )
                    response.raise_for_status()
                    logger.info(f"✅ Success with :query endpoint")
                except httpx.HTTPStatusError as e:
                    # If query fails, try streamQuery
                    logger.warning(f"⚠️ :query failed ({e.response.status_code}), trying :streamQuery...")
                    response = await client.post(
                        self.stream_query_endpoint,
                        headers={
                            "Authorization": f"Bearer {token}",
                            "Content-Type": "application/json"
                        },
                        json=payload
                    )
                    response.raise_for_status()
                    logger.info(f"✅ Success with :streamQuery endpoint")
                
                # Parse the response
                response_text = response.text
                logger.info(f"✅ Received response from Vertex AI Reasoning Engine")
                logger.info(f"📦 Response preview: {response_text[:300]}")
                
                # Try to parse as JSON
                try:
                    result = json.loads(response_text)
                    # Extract the actual response - try multiple possible fields
                    if isinstance(result, list) and len(result) > 0:
                        # Stream response - get last event
                        last_event = result[-1]
                        response_content = last_event.get('response', last_event.get('output', str(last_event)))
                    elif 'predictions' in result:
                        # Standard Vertex AI prediction format
                        predictions = result['predictions']
                        if isinstance(predictions, list) and len(predictions) > 0:
                            response_content = predictions[0].get('content', str(predictions[0]))
                        else:
                            response_content = str(predictions)
                    elif 'output' in result:
                        response_content = result['output']
                    elif 'response' in result:
                        response_content = result['response']
                    else:
                        response_content = str(result)
                except:
                    # If not JSON, use raw text
                    response_content = response_text
                
                return {
                    "success": True,
                    "response": response_content,
                    "session_id": session_id,
                    "mode": "vertex_reasoning_engine"
                }
                
        except httpx.HTTPStatusError as e:
            logger.error(f"❌ HTTP Status Error: {e.response.status_code}")
            try:
                error_body = e.response.text
                logger.error(f"📋 Error response: {error_body[:500]}")
            except:
                pass
            return {
                "success": False,
                "error": f"{e.response.status_code}: {str(e)}",
                "session_id": session_id
            }
        except Exception as e:
            logger.error(f"❌ Error in query: {str(e)}")
            logger.exception(e)
            return {
                "success": False,
                "error": str(e),
                "session_id": session_id
            }


# Singleton instance
_vertex_reasoning_engine_service: Optional[VertexReasoningEngineService] = None


def initialize_vertex_reasoning_engine(endpoint_url: str):
    """
    Initialize the Vertex AI Reasoning Engine service
    
    Args:
        endpoint_url: Full endpoint URL of the deployed reasoning engine
    """
    global _vertex_reasoning_engine_service
    try:
        _vertex_reasoning_engine_service = VertexReasoningEngineService(endpoint_url)
        logger.info("✅ Vertex AI Reasoning Engine service initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize Vertex AI Reasoning Engine: {str(e)}")
        logger.exception(e)
        _vertex_reasoning_engine_service = None


def get_vertex_reasoning_engine_service() -> Optional[VertexReasoningEngineService]:
    """Get the Vertex AI Reasoning Engine service instance"""
    return _vertex_reasoning_engine_service


def is_vertex_reasoning_engine_available() -> bool:
    """Check if Vertex AI Reasoning Engine is available"""
    return _vertex_reasoning_engine_service is not None and _vertex_reasoning_engine_service.enabled
