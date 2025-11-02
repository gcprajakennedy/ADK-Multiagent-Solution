"""
MCP Server for Cultural Insights Service
Provides cultural information, customs, and local insights via Model Context Protocol
"""
import sys
import os
import asyncio
import logging
from typing import Any

# Add parent directory to path to import from backend
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

# Import the existing cultural service
from app.services.cultural_service import cultural_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server
app = Server("cultural-insights-server")

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """List available tools in this MCP server"""
    return [
        types.Tool(
            name="get_cultural_insights",
            description="Get comprehensive cultural insights for a destination including customs, etiquette, dos and donts, and hidden gems",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "Destination city or region (e.g., 'Bangalore', 'Kolkata')"
                    }
                },
                "required": ["location"]
            }
        ),
        types.Tool(
            name="get_festivals_and_events",
            description="Get festivals and events during travel dates",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "Destination city or region"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Travel start date (YYYY-MM-DD)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Travel end date (YYYY-MM-DD)"
                    }
                },
                "required": ["location", "start_date", "end_date"]
            }
        ),
        types.Tool(
            name="get_shopping_tips",
            description="Get shopping recommendations and bargaining tips for a location",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "Destination city or region"
                    }
                },
                "required": ["location"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """Handle tool calls from MCP clients"""
    
    logger.info(f"🔧 MCP Tool called: {name} with args: {arguments}")
    
    try:
        if name == "get_cultural_insights":
            location = arguments.get("location", "")
            insights = await cultural_service.get_cultural_insights(location)
            
            return [
                types.TextContent(
                    type="text",
                    text=f"Cultural Insights for {location}:\n\n{format_cultural_insights(insights)}"
                )
            ]
        
        elif name == "get_festivals_and_events":
            location = arguments.get("location", "")
            start_date = arguments.get("start_date", "")
            end_date = arguments.get("end_date", "")
            
            events = cultural_service.get_festivals_and_events(
                location=location,
                travel_dates=(start_date, end_date)
            )
            
            return [
                types.TextContent(
                    type="text",
                    text=f"Festivals & Events in {location}:\n\n{format_events(events)}"
                )
            ]
        
        elif name == "get_shopping_tips":
            location = arguments.get("location", "")
            tips = cultural_service.get_shopping_tips(location)
            
            return [
                types.TextContent(
                    type="text",
                    text=f"Shopping Tips for {location}:\n\n{format_shopping_tips(tips)}"
                )
            ]
        
        else:
            return [
                types.TextContent(
                    type="text",
                    text=f"Unknown tool: {name}"
                )
            ]
    
    except Exception as e:
        logger.error(f"❌ Error in tool {name}: {str(e)}")
        return [
            types.TextContent(
                type="text",
                text=f"Error: {str(e)}"
            )
        ]

def format_cultural_insights(insights: dict) -> str:
    """Format cultural insights as readable text"""
    output = []
    
    # Customs
    if "local_customs" in insights:
        output.append("📜 LOCAL CUSTOMS:")
        for custom in insights["local_customs"][:3]:
            output.append(f"  • {custom.get('title')}: {custom.get('description')}")
    
    # Dos and Don'ts
    if "dos_and_donts" in insights:
        output.append("\n✅ DO's:")
        for do in insights["dos_and_donts"].get("dos", [])[:3]:
            output.append(f"  • {do}")
        
        output.append("\n❌ DON'Ts:")
        for dont in insights["dos_and_donts"].get("donts", [])[:3]:
            output.append(f"  • {dont}")
    
    # Hidden Gems
    if "hidden_gems" in insights:
        output.append("\n💎 HIDDEN GEMS:")
        for gem in insights["hidden_gems"]:
            output.append(f"  • {gem.get('name')}: {gem.get('description')}")
    
    # Language
    if "local_language" in insights:
        output.append("\n🗣️ USEFUL PHRASES:")
        phrases = insights["local_language"].get("phrases", {}).get("hindi", {})
        for key, value in list(phrases.items())[:3]:
            output.append(f"  • {key.replace('_', ' ').title()}: {value}")
    
    return "\n".join(output)

def format_events(events: list) -> str:
    """Format events as readable text"""
    if not events:
        return "No specific events found for these dates."
    
    output = []
    for event in events:
        output.append(f"🎉 {event.get('name')}")
        output.append(f"   Type: {event.get('type')}")
        output.append(f"   Date: {event.get('date')}")
        output.append(f"   {event.get('description')}")
        output.append(f"   Location: {event.get('location')}")
        if not event.get('free'):
            output.append(f"   Price: ₹{event.get('ticket_price', 0)}")
        output.append("")
    
    return "\n".join(output)

def format_shopping_tips(tips: dict) -> str:
    """Format shopping tips as readable text"""
    output = []
    
    output.append("🛍️ BEST BUYS:")
    for item in tips.get("best_buys", []):
        output.append(f"  • {item}")
    
    output.append("\n🏪 MARKETS:")
    for market in tips.get("markets", []):
        output.append(f"  • {market.get('name')} ({market.get('type')})")
        output.append(f"    Best for: {market.get('best_for')}")
    
    output.append("\n💰 BARGAINING TIPS:")
    for tip in tips.get("bargaining_tips", []):
        output.append(f"  • {tip}")
    
    return "\n".join(output)

async def main():
    """Run the MCP server"""
    logger.info("🚀 Starting Cultural Insights MCP Server...")
    logger.info("📡 Server name: cultural-insights-server")
    logger.info("🔧 Available tools: get_cultural_insights, get_festivals_and_events, get_shopping_tips")
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
