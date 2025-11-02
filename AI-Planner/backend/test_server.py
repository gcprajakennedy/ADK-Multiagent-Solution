"""Quick test if server is responding"""
import requests
import time

print("Waiting for server to start...")
time.sleep(3)

try:
    print("Testing /health endpoint...")
    r = requests.get("http://localhost:8000/health", timeout=5)
    print(f"✅ Server is running! Status: {r.status_code}")
    
    print("\nTesting /api/v1/vertex/status...")
    r = requests.get("http://localhost:8000/api/v1/vertex/status", timeout=5)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
except Exception as e:
    print(f"❌ Error: {e}")
