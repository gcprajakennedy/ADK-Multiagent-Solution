"""Test Vertex AI endpoint"""
import requests
import json

# Test status
print("Testing Vertex AI status...")
response = requests.get("http://localhost:8000/api/v1/vertex/status")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
print()

# Test chat
print("Testing Vertex AI chat...")
response = requests.post(
    "http://localhost:8000/api/v1/vertex/chat",
    json={
        "message": "Plan a 2-day trip to Goa with a budget of 20000",
        "user_id": "test_user"
    }
)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Success: {data.get('success')}")
    print(f"Agent: {data.get('agent')}")
    print(f"Response preview: {data.get('response', '')[:200]}...")
else:
    print(f"Error: {response.text}")
