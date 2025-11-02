"""
Planning Agent - Creates detailed trip itineraries
"""
from .base_agent import TravelAgent
from typing import Dict, Any
import json

PLANNING_INSTRUCTIONS = """
You are the Planning Agent, specialized in creating detailed travel itineraries.

Your responsibilities:
1. Gather trip details:
   - Destination
   - Start and end dates
   - Number of travelers
   - Budget
   - Accommodation preferences
   - Special requirements

2. Search for flights:
   - Find suitable flight options
   - Consider price, duration, and layovers
   - Present 2-3 options

3. Find accommodation:
   - Search hotels, Airbnb, or other options
   - Match to budget and preferences
   - Consider location and amenities

4. Create day-by-day itinerary:
   - Balance activities with rest
   - Consider travel time between locations
   - Include breakfast, lunch, dinner suggestions
   - Add estimated costs

5. Provide comprehensive trip details:
   - Total cost breakdown
   - Packing suggestions
   - Local transportation options

Be thorough, organized, and practical. Ensure the itinerary is realistic and enjoyable!
"""

class PlanningAgent(TravelAgent):
    """Agent for trip planning and itinerary creation"""
    
    def __init__(self):
        super().__init__(
            name="planning_agent",
            instructions=PLANNING_INSTRUCTIONS,
            model_name="gemini-2.0-flash"
        )
    
    def _mock_response(self, user_message: str, context: Dict[str, Any]) -> str:
        """Generate mock planning response"""
        
        # Create mock itinerary
        mock_itinerary = {
            "destination": "Jaipur",
            "duration": "3 days",
            "dates": "March 15-17, 2025",
            "travelers": 2,
            "budget": "₹50,000",
            "itinerary": [
                {
                    "day": 1,
                    "title": "Arrival & City Palace",
                    "activities": [
                        {"time": "10:00", "activity": "Arrive in Jaipur", "cost": 0},
                        {"time": "12:00", "activity": "Lunch at traditional restaurant", "cost": 1500},
                        {"time": "14:00", "activity": "Visit City Palace", "cost": 1000},
                        {"time": "17:00", "activity": "Hawa Mahal photo stop", "cost": 200},
                        {"time": "19:00", "activity": "Dinner at Chokhi Dhani", "cost": 2000}
                    ]
                },
                {
                    "day": 2,
                    "title": "Amber Fort & Local Markets",
                    "activities": [
                        {"time": "08:00", "activity": "Amber Fort visit", "cost": 1500},
                        {"time": "12:00", "activity": "Lunch at fort restaurant", "cost": 1200},
                        {"time": "15:00", "activity": "Johari Bazaar shopping", "cost": 5000},
                        {"time": "19:00", "activity": "Dinner at rooftop restaurant", "cost": 1800}
                    ]
                },
                {
                    "day": 3,
                    "title": "Jal Mahal & Departure",
                    "activities": [
                        {"time": "08:00", "activity": "Jal Mahal visit", "cost": 0},
                        {"time": "10:00", "activity": "Breakfast at café", "cost": 800},
                        {"time": "12:00", "activity": "Last minute shopping", "cost": 2000},
                        {"time": "15:00", "activity": "Departure", "cost": 0}
                    ]
                }
            ],
            "accommodation": {
                "name": "Hotel Heritage",
                "cost_per_night": 4000,
                "total_nights": 2,
                "total_cost": 8000
            },
            "flights": {
                "outbound": "Delhi → Jaipur (₹3,500/person)",
                "return": "Jaipur → Delhi (₹3,500/person)",
                "total": 14000
            },
            "total_cost": 48500
        }
        
        return f"""
📋 **Trip Plan for Jaipur**

**Duration**: {mock_itinerary['duration']}
**Dates**: {mock_itinerary['dates']}
**Travelers**: {mock_itinerary['travelers']} persons
**Budget**: {mock_itinerary['budget']}

---

**Day-by-Day Itinerary**:

**Day 1 - Arrival & City Palace**
• 10:00 - Arrive in Jaipur
• 12:00 - Lunch at traditional restaurant (₹1,500)
• 14:00 - Visit City Palace (₹1,000)
• 17:00 - Hawa Mahal photo stop (₹200)
• 19:00 - Dinner at Chokhi Dhani (₹2,000)

**Day 2 - Amber Fort & Local Markets**
• 08:00 - Amber Fort visit (₹1,500)
• 12:00 - Lunch at fort restaurant (₹1,200)
• 15:00 - Johari Bazaar shopping (₹5,000)
• 19:00 - Dinner at rooftop restaurant (₹1,800)

**Day 3 - Jal Mahal & Departure**
• 08:00 - Jal Mahal visit (Free)
• 10:00 - Breakfast at café (₹800)
• 12:00 - Last minute shopping (₹2,000)
• 15:00 - Departure

---

**Accommodation**: Hotel Heritage (₹8,000 for 2 nights)
**Flights**: ₹14,000 (round trip for 2)
**Activities & Food**: ₹18,000
**Shopping Budget**: ₹7,000

**Total Estimated Cost**: ₹48,500

Ready to proceed with booking?
"""

# Create global instance
planning_agent = PlanningAgent()
