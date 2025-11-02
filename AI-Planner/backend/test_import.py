"""Test imports"""
try:
    from app.api.v1 import vertex_chat
    print("✅ vertex_chat imported successfully")
    print(f"Router: {vertex_chat.router}")
except Exception as e:
    print(f"❌ Import error: {e}")
    import traceback
    traceback.print_exc()
