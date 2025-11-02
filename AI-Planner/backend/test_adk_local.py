"""
Test ADK agents locally before deploying to Vertex AI
"""
import asyncio
from google.adk import Runner
from travel_concierge.agent import root_agent


async def test_conversation():
    """Test a simple conversation with the ADK agents"""
    
    print("=" * 80)
    print("🧪 Testing ADK Agents Locally")
    print("=" * 80)
    print()
    
    # Create runner
    runner = Runner(agent=root_agent)
    
    # Test messages
    messages = [
        "I want to plan a romantic trip",
        "Suggest some destinations in India",
        "Plan a 3-day itinerary for Goa",
    ]
    
    for msg in messages:
        print(f"User: {msg}")
        print("-" * 80)
        
        # Run agent
        result = await runner.run_async(
            user_message=msg,
            user_id="test_user",
            session_id="test_session_123",
        )
        
        # Print response
        response = result.message if hasattr(result, 'message') else str(result)
        agent_name = result.agent_name if hasattr(result, 'agent_name') else "root_agent"
        
        print(f"Agent ({agent_name}): {response}")
        print()
        print("=" * 80)
        print()


async def test_simple():
    """Simple single message test"""
    print("🧪 Simple Test")
    print()
    
    runner = Runner(agent=root_agent)
    
    result = await runner.run_async(
        user_message="Hello! I need help planning a trip",
        user_id="test_user",
        session_id="simple_test",
    )
    
    print(f"Response: {result}")


if __name__ == "__main__":
    print("\n🚀 ADK Agent Local Testing\n")
    
    # Choose test type
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "simple":
        asyncio.run(test_simple())
    else:
        asyncio.run(test_conversation())
    
    print("\n✅ Test complete!")
    print("\nNext steps:")
    print("  1. If tests pass, deploy to Vertex AI:")
    print("     python deployment/deploy.py --create --project_id=YOUR_PROJECT --bucket=YOUR_BUCKET")
    print()
    print("  2. Or continue testing via FastAPI:")
    print("     python -m uvicorn main:app --reload")
    print("     Then visit: http://localhost:8000/api/docs (look for 'adk-agents' section)")
    print()
