"""
Base agent class for all travel concierge agents
"""
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class TravelAgent:
    """Base class for travel concierge agents"""
    
    def __init__(
        self,
        name: str,
        instructions: str,
        model_name: str = "gemini-2.0-flash",
        tools: Optional[List] = None
    ):
        """
        Initialize a travel agent
        
        Args:
            name: Agent name
            instructions: System instructions for the agent
            model_name: Gemini model to use
            tools: List of tools available to the agent
        """
        self.name = name
        self.instructions = instructions
        self.tools = tools or []
        self.model_name = model_name
        
        # Initialize Gemini model if API key is available
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip():
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                self.model = genai.GenerativeModel(
                    model_name=model_name,
                    generation_config={
                        "temperature": 0.7,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 2048,
                    }
                )
                self.enabled = True
                logger.info(f"✅ {name} initialized with Gemini AI ({model_name})")
            except Exception as e:
                logger.warning(f"⚠️  Failed to initialize {name} with Gemini: {str(e)}")
                self.model = None
                self.enabled = False
        else:
            self.model = None
            self.enabled = False
            logger.warning(f"⚠️  {name} initialized in mock mode (no Gemini API key)")
    
    async def run(self, user_message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Run the agent with a user message
        
        Args:
            user_message: User's input message
            context: Session context (user prefs, itinerary, etc.)
            
        Returns:
            Agent's response
        """
        if not self.enabled or not self.model:
            logger.warning(f"{self.name} running in mock mode")
            return self._mock_response(user_message, context)
        
        try:
            # Build prompt with system instructions and context
            ctx = context or {}
            context_str = ""
            if ctx.get("user_preferences"):
                context_str += f"\nUser Preferences: {ctx['user_preferences']}"
            if ctx.get("current_itinerary"):
                context_str += f"\nCurrent Itinerary: {ctx['current_itinerary']}"
            if ctx.get("conversation_history"):
                history = ctx['conversation_history'][-3:]  # Last 3 messages
                context_str += f"\nRecent conversation: {history}"
            
            full_prompt = f"""{self.instructions}

{context_str}

User: {user_message}

Agent Response:"""
            
            # Generate response using Gemini
            response = self.model.generate_content(full_prompt)
            
            return response.text
        
        except Exception as e:
            logger.error(f"Error in {self.name}: {str(e)}")
            # Fallback to mock on error
            return self._mock_response(user_message, context)
    
    def _mock_response(self, user_message: str, context: Optional[Dict[str, Any]]) -> str:
        """
        Generate mock response when Gemini is not available
        
        Args:
            user_message: User input
            context: Session context
            
        Returns:
            Mock response
        """
        return f"[Mock {self.name}] Received: {user_message[:50]}..."
    
    def get_info(self) -> Dict[str, Any]:
        """Get agent information"""
        return {
            "name": self.name,
            "enabled": self.enabled,
            "model": self.model_name if self.enabled else "mock",
            "num_tools": len(self.tools)
        }
