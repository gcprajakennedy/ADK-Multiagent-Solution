"""
Test different payload formats for Vertex AI Reasoning Engine
Run this to find the correct format
"""
import asyncio
import httpx
from google.auth import default
from google.auth.transport.requests import Request

async def test_formats():
    # Get auth token
    credentials, _ = default()
    if credentials.expired or not credentials.valid:
        credentials.refresh(Request())
    token = credentials.token
    
    endpoint = "https://us-central1-aiplatform.googleapis.com/v1/projects/integral-accord-472414-t0/locations/us-central1/reasoningEngines/4021982748079030272:query"
    
    # Different formats to try
    formats = [
        ("Format 1: input", {"input": "Hello"}),
        ("Format 2: prompt", {"prompt": "Hello"}),
        ("Format 3: query", {"query": "Hello"}),
        ("Format 4: message", {"message": "Hello"}),
        ("Format 5: text", {"text": "Hello"}),
        ("Format 6: instances", {"instances": [{"content": "Hello"}]}),
        ("Format 7: content", {"content": "Hello"}),
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for name, payload in formats:
            print(f"\n{'='*60}")
            print(f"Testing: {name}")
            print(f"Payload: {payload}")
            print('='*60)
            
            try:
                response = await client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json"
                    },
                    json=payload
                )
                
                print(f"✅ SUCCESS! Status: {response.status_code}")
                print(f"Response: {response.text[:200]}")
                break  # Found it!
                
            except httpx.HTTPStatusError as e:
                print(f"❌ Failed: {e.response.status_code}")
                print(f"Error: {e.response.text[:200]}")
            except Exception as e:
                print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("Testing Vertex AI Reasoning Engine formats...")
    print("This will help us find the correct payload format\n")
    asyncio.run(test_formats())
