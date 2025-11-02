"""
Travel Concierge Multi-Agent System
Based on Google ADK samples: https://github.com/google/adk-samples/tree/main/python/agents/travel-concierge

This implements a multi-agent architecture with specialized agents for:
- Trip Planning
- Weather & Packing
- Cultural Insights
- Safety & Health
- Local Recommendations
"""
import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

try:
    import vertexai
    from langchain_google_vertexai import ChatVertexAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.tools import Tool, tool
    from langchain_core.messages import SystemMessage, HumanMessage
    from langchain.agents import AgentExecutor
    try:
        from langchain.agents import create_tool_calling_agent
    except ImportError:
        from langchain.agents import create_structured_chat_agent as create_tool_calling_agent
    
    VERTEXAI_AVAILABLE = True
except ImportError as e:
    VERTEXAI_AVAILABLE = False
    logging.warning(f"⚠️  Travel Concierge requires: pip install langchain langchain-google-vertexai langchain-core")

from app.core.config import settings
from app.services.weather_service import weather_service
from app.services.safety_service import safety_service
from app.services.cultural_service import cultural_service

logger = logging.getLogger(__name__)


class TravelConciergeAgents:
    """
    Multi-Agent Travel Concierge System
    Implements specialized agents working together for comprehensive trip planning
    """
    
    def __init__(self):
        """Initialize all travel concierge agents"""
        self.enabled = False
        self.coordinator_agent = None
        self.weather_agent = None
        self.cultural_agent = None
        self.safety_agent = None
        
        if not VERTEXAI_AVAILABLE:
            logger.warning("⚠️  Vertex AI not available - Travel Concierge disabled")
            return
        
        try:
            # Initialize Vertex AI
            if settings.GCP_PROJECT_ID and settings.GCP_LOCATION:
                vertexai.init(
                    project=settings.GCP_PROJECT_ID,
                    location=settings.GCP_LOCATION
                )
                
                # Create specialized agents
                self._create_agents()
                self.enabled = True
                logger.info("✅ Travel Concierge Multi-Agent System initialized")
                
            else:
                logger.warning("⚠️  GCP configuration missing - Travel Concierge disabled")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize Travel Concierge: {e}")
            logger.exception(e)
    
    def _create_agents(self):
        """Create all specialized agents"""
        try:
            # Base model for all agents
            base_model = ChatVertexAI(
                model_name="gemini-2.5-flash",
                temperature=0.3,
                project=settings.GCP_PROJECT_ID,
                location=settings.GCP_LOCATION
            )
            
            # Create Weather & Packing Agent
            self.weather_agent = self._create_weather_agent(base_model)
            logger.info("✅ Weather Agent created")
            
            # Create Cultural Insights Agent
            self.cultural_agent = self._create_cultural_agent(base_model)
            logger.info("✅ Cultural Agent created")
            
            # Create Safety & Health Agent
            self.safety_agent = self._create_safety_agent(base_model)
            logger.info("✅ Safety Agent created")
            
            # Create Coordinator Agent
            self.coordinator_agent = self._create_coordinator_agent(base_model)
            logger.info("✅ Coordinator Agent created")
            
        except Exception as e:
            logger.error(f"❌ Error creating agents: {e}")
            raise
    
    def _create_weather_agent(self, model):
        """Create Weather & Packing Advisor Agent"""
        
        @tool
        def get_weather_forecast(location: str, start_date: str, days: int = 7) -> str:
            """Get weather forecast for a location and provide packing suggestions"""
            import asyncio
            forecast = asyncio.run(weather_service.get_weather_forecast(
                location=location,
                start_date=datetime.strptime(start_date, '%Y-%m-%d').date(),
                end_date=datetime.strptime(start_date, '%Y-%m-%d').date() + timedelta(days=days)
            ))
            return json.dumps({
                "forecast": forecast[:days],
                "packing_tips": weather_service.get_clothing_suggestions(forecast[0] if forecast else {})
            })
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a Weather & Packing Advisor for travelers.
            
            Your expertise:
            - Accurate weather forecasts
            - Smart packing recommendations
            - Clothing suggestions based on weather
            - Seasonal travel tips
            
            Use the get_weather_forecast tool to fetch data, then provide:
            1. Daily weather summary
            2. Essential items to pack
            3. Weather-specific tips
            4. Best times for outdoor activities
            
            Be concise, practical, and helpful."""),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        agent = create_tool_calling_agent(model, [get_weather_forecast], prompt)
        return AgentExecutor(agent=agent, tools=[get_weather_forecast], verbose=False)
    
    def _create_cultural_agent(self, model):
        """Create Cultural Insights Agent"""
        
        @tool
        def get_cultural_info(location: str) -> str:
            """Get cultural insights, customs, and local tips for a location"""
            import asyncio
            insights = asyncio.run(cultural_service.get_cultural_insights(location))
            return json.dumps({
                "customs": insights.get("local_customs", [])[:3],
                "dos_donts": insights.get("dos_and_donts", {}),
                "hidden_gems": insights.get("hidden_gems", []),
                "local_language": insights.get("local_language", {})
            })
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a Cultural Insights Expert for travelers.
            
            Your expertise:
            - Local customs and etiquette
            - Cultural do's and don'ts
            - Hidden local gems
            - Language phrases
            - Festival information
            
            Use the get_cultural_info tool to fetch data, then provide:
            1. Key cultural customs to respect
            2. Important do's and don'ts
            3. Hidden gems locals love
            4. Useful local phrases
            
            Help travelers be respectful and experience authentic culture."""),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        agent = create_tool_calling_agent(model, [get_cultural_info], prompt)
        return AgentExecutor(agent=agent, tools=[get_cultural_info], verbose=False)
    
    def _create_safety_agent(self, model):
        """Create Safety & Health Agent"""
        
        @tool
        def get_safety_info(location: str) -> str:
            """Get safety alerts, health tips, and emergency contacts for a location"""
            import asyncio
            safety_alerts = asyncio.run(safety_service.get_safety_alerts(location))
            emergency = safety_service.get_emergency_contacts(location)
            hospitals = safety_service.get_health_facilities(location)
            
            return json.dumps({
                "safety_alerts": safety_alerts[:3],
                "emergency_contacts": emergency,
                "hospitals": hospitals[:3],
                "health_tips": safety_service.get_health_tips(location)
            })
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a Safety & Health Advisor for travelers.
            
            Your expertise:
            - Safety alerts and warnings
            - Health precautions
            - Emergency contacts
            - Nearby hospitals
            - Travel insurance tips
            
            Use the get_safety_info tool to fetch data, then provide:
            1. Current safety situation
            2. Health precautions to take
            3. Emergency contacts to save
            4. Nearby medical facilities
            5. Safety tips for the specific location
            
            Prioritize traveler safety and well-being."""),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        agent = create_tool_calling_agent(model, [get_safety_info], prompt)
        return AgentExecutor(agent=agent, tools=[get_safety_info], verbose=False)
    
    def _create_coordinator_agent(self, model):
        """Create Coordinator Agent that routes to specialized agents"""
        
        @tool
        def consult_weather_agent(query: str) -> str:
            """Consult weather & packing expert for weather forecasts and packing advice"""
            if self.weather_agent:
                result = self.weather_agent.invoke({"input": query})
                return result.get('output', 'No response from weather agent')
            return "Weather agent not available"
        
        @tool
        def consult_cultural_agent(query: str) -> str:
            """Consult cultural expert for customs, etiquette, and local insights"""
            if self.cultural_agent:
                result = self.cultural_agent.invoke({"input": query})
                return result.get('output', 'No response from cultural agent')
            return "Cultural agent not available"
        
        @tool
        def consult_safety_agent(query: str) -> str:
            """Consult safety & health expert for safety alerts and health tips"""
            if self.safety_agent:
                result = self.safety_agent.invoke({"input": query})
                return result.get('output', 'No response from safety agent')
            return "Safety agent not available"
        
        tools = [consult_weather_agent, consult_cultural_agent, consult_safety_agent]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are the Travel Concierge Coordinator.
            
            You have access to three specialized expert agents:
            1. Weather Agent - for weather forecasts and packing advice
            2. Cultural Agent - for customs, etiquette, and local insights
            3. Safety Agent - for safety alerts and health information
            
            Your job:
            1. Understand the traveler's question
            2. Route to the appropriate expert agent(s)
            3. Synthesize responses into helpful advice
            4. Provide comprehensive, organized information
            
            For trip planning queries, consult ALL relevant agents and combine their insights.
            
            Always be helpful, organized, and traveler-focused."""),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        agent = create_tool_calling_agent(model, tools, prompt)
        return AgentExecutor(agent=agent, tools=tools, verbose=False)
    
    async def plan_trip(
        self,
        destination: str,
        start_date: str,
        duration_days: int,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Plan a comprehensive trip using all specialized agents
        
        Args:
            destination: Travel destination
            start_date: Start date (YYYY-MM-DD)
            duration_days: Trip duration in days
            preferences: User preferences
            
        Returns:
            Comprehensive trip insights from all agents
        """
        if not self.enabled:
            logger.warning("⚠️  Travel Concierge not enabled")
            return {"error": "Travel Concierge not available"}
        
        try:
            logger.info(f"🎯 Travel Concierge planning trip to {destination}")
            
            # Comprehensive query to coordinator
            query = f"""Plan a comprehensive {duration_days}-day trip to {destination} starting {start_date}.
            
            User preferences: {json.dumps(preferences)}
            
            Please provide:
            1. Weather forecast and packing list
            2. Cultural insights and local customs
            3. Safety information and health tips
            4. Overall travel recommendations
            
            Consult all your expert agents and provide organized, actionable advice."""
            
            result = self.coordinator_agent.invoke({"input": query})
            
            logger.info("✅ Travel Concierge completed trip planning")
            
            return {
                "success": True,
                "recommendations": result.get('output', ''),
                "agents_consulted": ["coordinator", "weather", "cultural", "safety"]
            }
            
        except Exception as e:
            logger.error(f"❌ Error in Travel Concierge: {e}")
            return {"error": str(e)}
    
    async def get_weather_insights(self, destination: str, start_date: str, days: int = 7) -> Dict[str, Any]:
        """Get weather insights from Weather Agent"""
        if not self.weather_agent:
            return {"error": "Weather agent not available"}
        
        try:
            query = f"Provide weather forecast and packing suggestions for {destination} starting {start_date} for {days} days"
            result = self.weather_agent.invoke({"input": query})
            return {"success": True, "insights": result.get('output', '')}
        except Exception as e:
            logger.error(f"Error in weather agent: {e}")
            return {"error": str(e)}
    
    async def get_cultural_insights(self, destination: str) -> Dict[str, Any]:
        """Get cultural insights from Cultural Agent"""
        if not self.cultural_agent:
            return {"error": "Cultural agent not available"}
        
        try:
            query = f"Provide cultural insights, customs, and local tips for traveling to {destination}"
            result = self.cultural_agent.invoke({"input": query})
            return {"success": True, "insights": result.get('output', '')}
        except Exception as e:
            logger.error(f"Error in cultural agent: {e}")
            return {"error": str(e)}
    
    async def get_safety_insights(self, destination: str) -> Dict[str, Any]:
        """Get safety insights from Safety Agent"""
        if not self.safety_agent:
            return {"error": "Safety agent not available"}
        
        try:
            query = f"Provide safety information, health tips, and emergency contacts for {destination}"
            result = self.safety_agent.invoke({"input": query})
            return {"success": True, "insights": result.get('output', '')}
        except Exception as e:
            logger.error(f"Error in safety agent: {e}")
            return {"error": str(e)}


# Global instance
travel_concierge = TravelConciergeAgents()
