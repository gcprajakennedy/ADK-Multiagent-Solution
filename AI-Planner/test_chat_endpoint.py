"""Test the /api/chat/query endpoint to see response structure"""
import requests
import json

url = "http://localhost:8000/api/chat/query"
payload = {"message": "test"}

print("Testing /api/chat/query endpoint...")
print(f"URL: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print()

try:
    response = requests.post(url, json=payload, timeout=15)
    print(f"Status: {response.status_code}")
    print(f"Response:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")
    if hasattr(e, 'response'):
        print(f"Response text: {e.response.text}")
