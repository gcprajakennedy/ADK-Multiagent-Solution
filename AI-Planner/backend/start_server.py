"""Start server and catch errors"""
import sys
try:
    print("Loading main app...")
    from main import app
    print("✅ App loaded successfully")
    print("Starting server...")
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
