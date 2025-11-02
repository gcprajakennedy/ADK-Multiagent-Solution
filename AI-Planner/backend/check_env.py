"""Check environment variables"""
from dotenv import load_dotenv
import os

load_dotenv()

print("Environment variables loaded:")
print(f"VERTEX_AGENT_RESOURCE_ID = {os.getenv('VERTEX_AGENT_RESOURCE_ID')}")
print(f"GCP_PROJECT_ID = {os.getenv('GCP_PROJECT_ID')}")
print(f"GEMINI_API_KEY = {os.getenv('GEMINI_API_KEY')[:20] if os.getenv('GEMINI_API_KEY') else 'Not set'}...")

# Check if it matches the new ID
expected_id = "projects/407390072298/locations/us-central1/reasoningEngines/3239060100358340608"
actual_id = os.getenv('VERTEX_AGENT_RESOURCE_ID')

if actual_id == expected_id:
    print("✅ Correct Vertex AI resource ID loaded!")
else:
    print(f"❌ Wrong resource ID!")
    print(f"   Expected: {expected_id}")
    print(f"   Got: {actual_id}")
