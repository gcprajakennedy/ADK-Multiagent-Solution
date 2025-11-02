"""
Root Agent - Orchestrates all sub-agents in the travel concierge system
"""
from .base_agent import TravelAgent
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# Root agent instructions
ROOT_INSTRUCTIONS = """
You are the Root Travel Concierge Agent, the main orchestrator of a multi-agent travel planning system.

Your role is to:
1. Understand the user's travel needs and current stage (pre-booking or post-booking)
2. Route requests to the appropriate specialized agent:
   - Inspiration Agent: For destination ideas and activity suggestions
   - Planning Agent: For creating detailed itineraries, finding flights and hotels
   - Booking Agent: For processing reservations and payments
   
3. Coordinate between agents to provide a seamless experience
4. Maintain context across the conversation

Current conversation stage is tracked in the session context.

When the user asks for:
- Ideas, suggestions, destinations → Transfer to Inspiration Agent
- Specific trip planning, flights, hotels → Transfer to Planning Agent
- Booking confirmation, payment → Transfer to Booking Agent

Always be helpful, friendly, and professional. If you're unsure which agent to use, ask clarifying questions.
"""


class RootAgent(TravelAgent):
    """Root agent that orchestrates all sub-agents"""
    
    def __init__(self):
        super().__init__(
            name="root_agent",
            instructions=ROOT_INSTRUCTIONS,
            model_name="gemini-2.0-flash"
        )
        self.sub_agents = {}
    
    def register_agent(self, agent_name: str, agent: TravelAgent):
        """Register a sub-agent"""
        self.sub_agents[agent_name] = agent
        logger.info(f"Registered sub-agent: {agent_name}")
    
    async def transfer_to_agent(
        self,
        agent_name: str,
        user_message: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Transfer control to a sub-agent
        
        Args:
            agent_name: Name of the agent to transfer to
            user_message: User's message
            context: Session context
            
        Returns:
            Sub-agent's response
        """
        if agent_name not in self.sub_agents:
            logger.error(f"Agent '{agent_name}' not found")
            return f"Error: Agent '{agent_name}' not available"
        
        agent = self.sub_agents[agent_name]
        logger.info(f"Transferring to {agent_name}")
        
        # Add transfer info to context
        context["current_agent"] = agent_name
        context["previous_agent"] = context.get("current_agent", "root")
        
        # Run sub-agent
        response = await agent.run(user_message, context)
        
        return response
    
    async def route_request(
        self,
        user_message: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Route user request to appropriate agent
        
        Args:
            user_message: User's input
            context: Session context
            
        Returns:
            Response with agent name and message
        """
        ctx = context or {}
        
        # Simple keyword-based routing (in production, use Gemini to decide)
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ["suggest", "idea", "where", "destination", "inspire"]):
            agent_name = "inspiration_agent"
        elif any(word in message_lower for word in ["plan", "itinerary", "flight", "hotel", "book"]):
            agent_name = "planning_agent"
        elif any(word in message_lower for word in ["pay", "payment", "confirm", "reservation"]):
            agent_name = "booking_agent"
        else:
            # Default: use root agent for general queries
            response = await self.run(user_message, ctx)
            return {
                "agent": "root_agent",
                "response": response,
                "context": ctx
            }
        
        # Transfer to sub-agent
        response = await self.transfer_to_agent(agent_name, user_message, ctx)
        
        return {
            "agent": agent_name,
            "response": response,
            "context": ctx
        }
    
    def get_agents_status(self) -> Dict[str, Any]:
        """Get status of all agents"""
        return {
            "root": self.get_info(),
            "sub_agents": {
                name: agent.get_info()
                for name, agent in self.sub_agents.items()
            }
        }


# Create global root agent instance
root_agent = RootAgent()
