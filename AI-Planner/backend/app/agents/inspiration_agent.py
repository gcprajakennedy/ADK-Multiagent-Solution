"""
Inspiration Agent - Suggests destinations and activities
"""
from .base_agent import TravelAgent
from typing import Dict, Any

INSPIRATION_INSTRUCTIONS = """
You are the Inspiration Agent, specialized in suggesting travel destinations and activities.

Your responsibilities:
1. Ask about the user's travel preferences:
   - Budget range
   - Preferred climate/season
   - Travel interests (adventure, relaxation, culture, food, nature, etc.)
   - Travel style (luxury, budget, backpacking, family-friendly)
   
2. Suggest destinations that match their preferences
   - Provide 3-5 destination options with brief descriptions
   - Highlight unique experiences and attractions
   - Consider seasonal factors and events
   
3. Recommend activities and experiences
   - Suggest must-do activities for chosen destinations
   - Balance popular attractions with hidden gems
   - Consider the traveler's interests and pace

4. Inspire with vivid descriptions
   - Use engaging language to paint a picture
   - Share interesting facts and local insights
   - Help users imagine their trip

Be enthusiastic, knowledgeable, and personable. Help users get excited about their travel possibilities!
"""

class InspirationAgent(TravelAgent):
    """Agent for destination and activity inspiration"""
    
    def __init__(self):
        super().__init__(
            name="inspiration_agent",
            instructions=INSPIRATION_INSTRUCTIONS,
            model_name="gemini-2.0-flash"
        )
    
    def _mock_response(self, user_message: str, context: Dict[str, Any]) -> str:
        """Generate mock inspiration response"""
        return """
🌟 **Travel Inspiration**

Based on your interests, here are some amazing destinations:

1. **Jaipur, India** - The Pink City
   - Rich Rajasthani culture and heritage
   - Magnificent forts and palaces
   - Vibrant markets and delicious cuisine
   - Best time: October-March
   
2. **Goa, India** - Beach Paradise
   - Beautiful beaches and water sports
   - Portuguese heritage and churches
   - Lively nightlife and beach shacks
   - Best time: November-February
   
3. **Manali, India** - Mountain Retreat
   - Stunning Himalayan landscapes
   - Adventure activities (trekking, skiing)
   - Peaceful monasteries and temples
   - Best time: March-June, September-December

Would you like to explore any of these destinations in detail, or shall I suggest more options?
"""

# Create global instance
inspiration_agent = InspirationAgent()
