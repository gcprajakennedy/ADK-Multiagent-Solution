"""Test if reasoning module can be imported"""
try:
    from app.api.v1 import reasoning
    print("✅ reasoning module imported successfully")
    print(f"   Router: {reasoning.router}")
    print(f"   Routes: {[route.path for route in reasoning.router.routes]}")
except Exception as e:
    print(f"❌ Failed to import reasoning: {e}")
    import traceback
    traceback.print_exc()
