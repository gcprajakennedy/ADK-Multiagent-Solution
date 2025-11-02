"""Check if app loads correctly"""
import sys

print("Loading app...")
try:
    from main import app
    print("✅ App loaded successfully")
    
    print("\nChecking vertex routes...")
    vertex_routes = [r for r in app.routes if hasattr(r, 'path') and '/vertex' in r.path]
    
    if vertex_routes:
        print(f"✅ Found {len(vertex_routes)} vertex routes:")
        for route in vertex_routes:
            print(f"  - {route.path}")
    else:
        print("❌ No vertex routes found!")
        print("\nAll routes:")
        for route in app.routes:
            if hasattr(route, 'path'):
                print(f"  - {route.path}")
    
except Exception as e:
    print(f"❌ Error loading app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
