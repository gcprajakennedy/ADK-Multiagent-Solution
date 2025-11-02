"""Quick test to see the exact error"""
import sys
sys.path.insert(0, 'backend')

import asyncio
import logging

logging.basicConfig(level=logging.INFO)

async def test():
    from app.models.trip import TripRequest
    from app.api.v1.trips import generate_trip
    
    # Create test request
    trip_request = TripRequest(
        destination="Kolkata",
        start_date="2025-11-01",
        end_date="2025-11-03",
        budget=20000,
        num_travelers=1,
        preferences={
            "themes": ["adventure"],
            "accommodation_type": "hotel",
            "pace": "relaxed",
            "group_type": "solo"
        }
    )
    
    print("🧪 Testing trip generation...")
    try:
        result = await generate_trip(trip_request, authorization=None, use_vertex_ai=True)
        print("✅ Success!")
        print(result)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
