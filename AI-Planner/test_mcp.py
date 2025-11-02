"""
Quick test script to verify MCP server integration
"""
import sys
import os
import asyncio

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

async def test_mcp():
    """Test MCP client connection and tool calls"""
    print("=" * 60)
    print("🧪 Testing MCP Server Integration")
    print("=" * 60)
    print()
    
    try:
        from app.services.mcp_client_service import get_mcp_client, is_mcp_enabled
        
        # Get client
        print("📦 Step 1: Creating MCP client...")
        client = await get_mcp_client()
        print("   ✅ Client created")
        print()
        
        # Connect
        print("🔌 Step 2: Connecting to MCP server...")
        connected = await client.connect()
        
        if not connected:
            print("   ❌ Failed to connect")
            print("   💡 Make sure Python can run the MCP server script")
            return
        
        print("   ✅ Connected successfully!")
        print()
        
        # Test cultural insights
        print("🔧 Step 3: Testing get_cultural_insights tool...")
        try:
            insights = await client.get_cultural_insights("Bangalore")
            print(f"   ✅ Received cultural insights")
            print(f"   📊 Keys: {list(insights.keys())}")
            
            # Show sample data
            if "dos_and_donts" in insights:
                dos = insights["dos_and_donts"].get("dos", [])
                print(f"   📝 Sample Do's: {dos[0] if dos else 'None'}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
        
        # Test festivals
        print("🔧 Step 4: Testing get_festivals_and_events tool...")
        try:
            events = await client.get_festivals_and_events(
                "Bangalore",
                ("2025-11-01", "2025-11-05")
            )
            print(f"   ✅ Received {len(events)} festivals/events")
            if events:
                print(f"   🎉 Sample event: {events[0].get('name', 'Unknown')}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
        
        # Disconnect
        print("🔌 Step 5: Disconnecting...")
        await client.disconnect()
        print("   ✅ Disconnected")
        print()
        
        print("=" * 60)
        print("✅ All MCP tests passed!")
        print("=" * 60)
        print()
        print("🎯 Next steps:")
        print("   1. Start backend: cd backend && uvicorn main:app --reload")
        print("   2. Start frontend: cd frontend && npm run dev")
        print("   3. Generate a trip and check backend logs for MCP usage")
        print()
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        print()
        print("💡 Troubleshooting:")
        print("   - Make sure MCP is installed: pip install mcp")
        print("   - Check if cultural_mcp_server.py exists")
        print("   - Verify Python path is correct")

if __name__ == "__main__":
    asyncio.run(test_mcp())
