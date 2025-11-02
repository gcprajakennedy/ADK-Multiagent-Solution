"""
Quick script to check if backend is running and what routes are available
"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 80)
print("🔍 Checking Backend Server Status")
print("=" * 80)
print()

# Test 1: Check if server is running
print("1️⃣  Testing if backend is running...")
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    if response.status_code == 200:
        print("   ✅ Backend is running!")
        print(f"   📊 Response: {response.json()}")
    else:
        print(f"   ⚠️  Backend responded with status: {response.status_code}")
except requests.exceptions.ConnectionError:
    print("   ❌ Backend is NOT running!")
    print("   💡 Start it with: cd backend && python -m uvicorn main:app --reload --port 8000")
    exit(1)
except Exception as e:
    print(f"   ❌ Error: {e}")
    exit(1)

print()

# Test 2: Check docs to see available routes
print("2️⃣  Checking available routes from OpenAPI docs...")
try:
    response = requests.get(f"{BASE_URL}/openapi.json", timeout=5)
    if response.status_code == 200:
        openapi = response.json()
        paths = openapi.get('paths', {})
        
        print(f"   ✅ Found {len(paths)} endpoint(s):")
        for path in sorted(paths.keys()):
            methods = list(paths[path].keys())
            print(f"      • {path} [{', '.join(m.upper() for m in methods)}]")
        
        # Check if reasoning endpoint exists
        if '/api/v1/reasoning/query' in paths:
            print("\n   ✅ Reasoning endpoint found!")
        else:
            print("\n   ❌ Reasoning endpoint NOT found!")
            print("   🔍 Available /api/v1 endpoints:")
            for path in paths:
                if path.startswith('/api/v1'):
                    print(f"      • {path}")
    else:
        print(f"   ⚠️  Could not get OpenAPI docs: {response.status_code}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print()

# Test 3: Try to access reasoning endpoint directly
print("3️⃣  Testing reasoning endpoint directly...")
try:
    test_payload = {"prompt": "Hello, test"}
    response = requests.post(
        f"{BASE_URL}/api/v1/reasoning/query",
        json=test_payload,
        timeout=10
    )
    
    if response.status_code == 200:
        print("   ✅ Reasoning endpoint is working!")
        data = response.json()
        print(f"   📊 Response: {json.dumps(data, indent=2)[:200]}...")
    elif response.status_code == 404:
        print("   ❌ 404 Not Found - Endpoint doesn't exist!")
        print("   🔧 This is the error you're seeing in the frontend.")
        print()
        print("   🔍 Possible causes:")
        print("      1. Backend needs to be restarted")
        print("      2. Import error in main.py")
        print("      3. Router not properly mounted")
    elif response.status_code == 503:
        print("   ⚠️  503 Service Unavailable - ADK service not initialized")
        print("   💡 Check backend logs for ADK initialization errors")
    else:
        print(f"   ⚠️  Endpoint responded with: {response.status_code}")
        print(f"   📄 Response: {response.text[:200]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print()
print("=" * 80)
print("📋 Summary")
print("=" * 80)

print("\n💡 If reasoning endpoint is not found:")
print("   1. Stop the backend (Ctrl+C)")
print("   2. Restart it: cd backend && python -m uvicorn main:app --reload --port 8000")
print("   3. Watch for errors during startup")
print("   4. Look for: '✅ ADK Reasoning Engine initialized successfully'")
print()
print("📚 Check backend terminal output for import errors or warnings")
print()
