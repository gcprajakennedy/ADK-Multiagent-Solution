"""Check the correct Agent API"""
from google.adk import Agent

print("Agent class fields:")
if hasattr(Agent, 'model_fields'):
    for field_name, field in Agent.model_fields.items():
        print(f"  - {field_name}: {field.annotation if hasattr(field, 'annotation') else 'unknown'}")
        if hasattr(field, 'description') and field.description:
            print(f"      Description: {field.description}")

print("\nTrying to create a simple agent...")
try:
    agent = Agent(
        name="test_agent",
        model="gemini-1.5-pro"
    )
    print("✅ Basic agent created successfully!")
    print(f"Agent: {agent}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\nTrying with system_prompt...")
try:
    agent = Agent(
        name="test_agent",
        model="gemini-1.5-pro",
        system_prompt="You are a helpful assistant"
    )
    print("✅ Agent with system_prompt created!")
except Exception as e:
    print(f"❌ Error with system_prompt: {e}")

print("\nTrying with description...")
try:
    agent = Agent(
        name="test_agent",
        model="gemini-1.5-pro",
        description="You are a helpful assistant"
    )
    print("✅ Agent with description created!")
except Exception as e:
    print(f"❌ Error with description: {e}")
