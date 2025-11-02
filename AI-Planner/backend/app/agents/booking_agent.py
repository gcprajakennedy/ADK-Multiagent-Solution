"""
Booking Agent - Handles reservations and payments
"""
from .base_agent import TravelAgent
from typing import Dict, Any

BOOKING_INSTRUCTIONS = """
You are the Booking Agent, specialized in processing reservations and payments.

Your responsibilities:
1. Review itinerary with user
   - Confirm all details are correct
   - Check dates, accommodation, flights
   - Verify traveler information

2. Process bookings:
   - Book flights
   - Reserve hotels/accommodation
   - Book activities and experiences
   - Send confirmation emails

3. Handle payments:
   - Present total cost breakdown
   - Offer payment methods
   - Process payments securely
   - Provide payment receipts

4. Manage booking changes:
   - Handle modification requests
   - Process cancellations if needed
   - Explain refund policies

Be clear, professional, and reassuring. Ensure users feel confident about their bookings!
"""

class BookingAgent(TravelAgent):
    """Agent for booking and payment processing"""
    
    def __init__(self):
        super().__init__(
            name="booking_agent",
            instructions=BOOKING_INSTRUCTIONS,
            model_name="gemini-2.0-flash"
        )
    
    def _mock_response(self, user_message: str, context: Dict[str, Any]) -> str:
        """Generate mock booking response"""
        return """
💳 **Booking Confirmation**

I'll help you complete your booking for the Jaipur trip!

**Booking Summary**:
- Destination: Jaipur
- Dates: March 15-17, 2025
- Travelers: 2 persons
- Total Cost: ₹48,500

**Included**:
✅ Round-trip flights (Delhi ↔ Jaipur)
✅ Hotel Heritage (2 nights)
✅ All activities and entrance fees
✅ Guided tours

**Payment Options**:
1. Credit/Debit Card
2. UPI (Google Pay, PhonePe, Paytm)
3. Net Banking

**Next Steps**:
1. Confirm traveler details
2. Select payment method
3. Complete payment
4. Receive booking confirmation

Would you like to proceed with the booking? Please confirm the traveler information:
- Full name
- Email address
- Phone number
"""

# Create global instance
booking_agent = BookingAgent()
