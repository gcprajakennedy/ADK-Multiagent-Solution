"""
Test script for Conversational AI Homepage
Verifies the chat interface connects to Vertex AI Reasoning Engine correctly
"""
import asyncio
import httpx
import json
from datetime import datetime

API_BASE = "http://localhost:8000"

print("=" * 80)
print("🧪 Testing Conversational AI Homepage Integration")
print("=" * 80)
print()

async def test_health():
    """Test 1: Backend health check"""
    print("📋 Test 1: Backend Health Check")
    print("-" * 80)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{API_BASE}/health")
            if response.status_code == 200:
                data = response.json()
                print(f"  ✅ Backend is healthy")
                print(f"     Status: {data.get('status')}")
                print(f"     Service: {data.get('service')}")
                return True
            else:
                print(f"  ❌ Health check failed: {response.status_code}")
                return False
    except Exception as e:
        print(f"  ❌ Connection error: {e}")
        print(f"     Make sure backend is running: python -m uvicorn main:app --reload --port 8000")
        return False
    print()

async def test_reasoning_query():
    """Test 2: Simple reasoning query"""
    print("\n📋 Test 2: Simple Reasoning Query")
    print("-" * 80)
    
    test_prompt = "What is the best time to visit Manali?"
    print(f"  📝 Prompt: {test_prompt}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            start_time = datetime.now()
            
            response = await client.post(
                f"{API_BASE}/api/v1/reasoning/query",
                json={"prompt": test_prompt}
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '')
                session_id = data.get('session_id', '')
                
                print(f"  ✅ Query successful")
                print(f"     Response time: {duration:.2f} seconds")
                print(f"     Response length: {len(ai_response)} characters")
                print(f"     Session ID: {session_id}")
                print(f"\n  📄 Response Preview:")
                print(f"     {ai_response[:200]}...")
                
                return session_id
            else:
                print(f"  ❌ Query failed: {response.status_code}")
                print(f"     Error: {response.text}")
                return None
                
    except asyncio.TimeoutError:
        print(f"  ❌ Timeout: Query took longer than 30 seconds")
        print(f"     This might be normal for first query (cold start)")
        return None
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return None

async def test_session_continuity(session_id):
    """Test 3: Conversation with session continuity"""
    print("\n📋 Test 3: Session Continuity (Follow-up Question)")
    print("-" * 80)
    
    if not session_id:
        print("  ⚠️  Skipped: No session ID from previous test")
        return False
    
    follow_up = "What about weather conditions?"
    print(f"  📝 Follow-up: {follow_up}")
    print(f"  🔗 Using Session ID: {session_id}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            start_time = datetime.now()
            
            response = await client.post(
                f"{API_BASE}/api/v1/reasoning/query",
                json={
                    "prompt": follow_up,
                    "session_id": session_id
                }
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '')
                
                print(f"  ✅ Follow-up query successful")
                print(f"     Response time: {duration:.2f} seconds")
                print(f"     Response length: {len(ai_response)} characters")
                print(f"\n  📄 Response Preview:")
                print(f"     {ai_response[:200]}...")
                
                # Check if response refers to previous context
                if 'manali' in ai_response.lower():
                    print(f"\n  ✅ Context maintained! AI remembered Manali from previous message.")
                else:
                    print(f"\n  ⚠️  Context unclear. AI may or may not remember previous message.")
                
                return True
            else:
                print(f"  ❌ Follow-up failed: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

async def test_complex_planning():
    """Test 4: Complex trip planning query"""
    print("\n📋 Test 4: Complex Trip Planning")
    print("-" * 80)
    
    complex_prompt = """Plan a 3-day budget trip to Goa for 2 people with ₹20,000 budget. 
    Include beaches, water sports, and nightlife. We prefer mid-range hotels."""
    
    print(f"  📝 Complex Prompt:")
    print(f"     {complex_prompt[:100]}...")
    
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            start_time = datetime.now()
            
            response = await client.post(
                f"{API_BASE}/api/v1/reasoning/query",
                json={"prompt": complex_prompt}
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '')
                
                print(f"  ✅ Complex query successful")
                print(f"     Response time: {duration:.2f} seconds")
                print(f"     Response length: {len(ai_response)} characters")
                
                # Check for key elements in response
                has_days = 'day 1' in ai_response.lower() or 'day 2' in ai_response.lower()
                has_budget = '₹' in ai_response or 'budget' in ai_response.lower()
                has_activities = any(word in ai_response.lower() for word in ['beach', 'water', 'night'])
                
                print(f"\n  📊 Response Quality Check:")
                print(f"     {'✅' if has_days else '❌'} Contains day-by-day breakdown")
                print(f"     {'✅' if has_budget else '❌'} Includes budget information")
                print(f"     {'✅' if has_activities else '❌'} Mentions requested activities")
                
                print(f"\n  📄 Full Response:")
                print(f"     {'-' * 76}")
                # Print first 500 chars nicely formatted
                lines = ai_response[:500].split('\n')
                for line in lines:
                    print(f"     {line}")
                if len(ai_response) > 500:
                    print(f"     ... ({len(ai_response) - 500} more characters)")
                print(f"     {'-' * 76}")
                
                return True
            else:
                print(f"  ❌ Complex query failed: {response.status_code}")
                print(f"     Error: {response.text[:200]}")
                return False
                
    except asyncio.TimeoutError:
        print(f"  ❌ Timeout: Complex query took longer than 45 seconds")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

async def main():
    """Run all tests"""
    results = {}
    
    # Test 1: Health check
    results['health'] = await test_health()
    
    if not results['health']:
        print("\n" + "=" * 80)
        print("⚠️  BACKEND NOT RUNNING - Cannot proceed with tests")
        print("=" * 80)
        print("\nStart backend with:")
        print("  cd backend")
        print("  python -m uvicorn main:app --reload --port 8000")
        return
    
    # Test 2: Simple query
    session_id = await test_reasoning_query()
    results['simple_query'] = session_id is not None
    
    # Test 3: Session continuity
    if session_id:
        results['session'] = await test_session_continuity(session_id)
    else:
        results['session'] = False
    
    # Test 4: Complex planning
    results['complex'] = await test_complex_planning()
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 Test Summary")
    print("=" * 80)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"  {status}: {test_name.replace('_', ' ').title()}")
    
    print(f"\n  Total: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed! Your conversational homepage is ready!")
        print("\n🚀 Next Steps:")
        print("  1. Start frontend: cd frontend && npm run dev")
        print("  2. Open browser: http://localhost:5173")
        print("  3. Start chatting with the AI!")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
        print("\n🔧 Common fixes:")
        print("  • Ensure backend is running on port 8000")
        print("  • Verify GCP credentials are configured")
        print("  • Check that Vertex AI Reasoning Engine is deployed")
        print("  • Review backend logs for errors")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
