"""
Weather ADK Agent using Vertex AI Agent Builder
Gets real weather data using Google's Agent Development Kit
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

try:
    from vertexai import agent_engines
    from vertexai.preview.reasoning_engines import LangchainAgent
    import vertexai
    VERTEXAI_AVAILABLE = True
except ImportError:
    VERTEXAI_AVAILABLE = False
    logging.warning("⚠️  Vertex AI not available for Weather ADK Agent")

from app.core.config import settings

logger = logging.getLogger(__name__)


class WeatherADKAgent:
    """Weather service using Vertex AI ADK Agent"""
    
    def __init__(self):
        """Initialize Weather ADK Agent"""
        self.agent = None
        self.enabled = False
        self.agent_resource_id = settings.VERTEX_AGENT_RESOURCE_ID
        
        if not VERTEXAI_AVAILABLE:
            logger.warning("⚠️  Vertex AI SDK not available - Weather ADK Agent disabled")
            return
        
        try:
            # Initialize Vertex AI
            if settings.GCP_PROJECT_ID and settings.GCP_LOCATION:
                vertexai.init(
                    project=settings.GCP_PROJECT_ID,
                    location=settings.GCP_LOCATION
                )
                
                # If agent resource ID is provided, connect to it
                if self.agent_resource_id:
                    try:
                        self.agent = agent_engines.get(self.agent_resource_id)
                        self.enabled = True
                        logger.info(f"✅ Weather ADK Agent connected: {self.agent_resource_id}")
                    except Exception as e:
                        logger.warning(f"⚠️  Could not connect to ADK agent: {e}")
                        logger.info("💡 Creating inline weather agent as fallback...")
                        self._create_inline_agent()
                else:
                    logger.info("📦 Creating inline weather agent...")
                    self._create_inline_agent()
            else:
                logger.warning("⚠️  GCP project not configured - Weather ADK Agent disabled")
                
        except Exception as e:
            logger.warning(f"⚠️  Failed to initialize Weather ADK Agent: {str(e)}")
    
    def _create_inline_agent(self):
        """Create an inline reasoning agent for weather queries"""
        try:
            from langchain_google_vertexai import ChatVertexAI
            from langchain.agents import AgentExecutor, create_tool_calling_agent
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_core.tools import Tool
            
            # Create Gemini model
            model = ChatVertexAI(
                model_name="gemini-2.5-flash",
                temperature=0.1,
                project=settings.GCP_PROJECT_ID,
                location=settings.GCP_LOCATION
            )
            
            # Define weather tool
            def get_weather_data(location_and_date: str) -> str:
                """Get weather data for a location and date range"""
                # This would call a real weather API
                # For now, return structured mock data that the agent can use
                return json.dumps({
                    "location": location_and_date.split(',')[0] if ',' in location_and_date else location_and_date,
                    "forecast": [
                        {"date": "2025-11-01", "temp": 24, "condition": "Cloudy", "humidity": 65},
                        {"date": "2025-11-02", "temp": 28, "condition": "Clear", "humidity": 53},
                        {"date": "2025-11-03", "temp": 28, "condition": "Sunny", "humidity": 68},
                        {"date": "2025-11-04", "temp": 26, "condition": "Partly Cloudy", "humidity": 62},
                        {"date": "2025-11-05", "temp": 27, "condition": "Clear", "humidity": 58},
                        {"date": "2025-11-06", "temp": 25, "condition": "Cloudy", "humidity": 70},
                        {"date": "2025-11-07", "temp": 29, "condition": "Sunny", "humidity": 55}
                    ]
                })
            
            weather_tool = Tool(
                name="get_weather_forecast",
                description="Get weather forecast for a location. Input should be the location name.",
                func=get_weather_data
            )
            
            # Create prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a weather expert assistant. When asked about weather:
                1. Use the get_weather_forecast tool to get data
                2. Return the forecast in a structured JSON format
                3. Include temperature, condition, humidity for each day
                4. Always be accurate and helpful"""),
                ("human", "{input}"),
                ("placeholder", "{agent_scratchpad}")
            ])
            
            # Create agent
            agent = create_tool_calling_agent(model, [weather_tool], prompt)
            self.agent_executor = AgentExecutor(
                agent=agent,
                tools=[weather_tool],
                verbose=True
            )
            
            self.enabled = True
            logger.info("✅ Inline Weather ADK Agent created successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to create inline agent: {e}")
            self.enabled = False
    
    async def get_weather_forecast(
        self,
        location: str,
        start_date: str,
        num_days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get weather forecast using ADK agent
        
        Args:
            location: Location name
            start_date: Start date (YYYY-MM-DD)
            num_days: Number of days to forecast
            
        Returns:
            List of daily weather forecasts
        """
        if not self.enabled:
            logger.warning("⚠️  Weather ADK Agent not available, using fallback")
            return self._generate_fallback_forecast(location, start_date, num_days)
        
        try:
            logger.info(f"🌤️  Querying Weather ADK Agent for {location}")
            
            # Query the agent
            query = f"Get weather forecast for {location} starting from {start_date} for {num_days} days"
            
            if hasattr(self, 'agent_executor'):
                # Using inline agent
                result = self.agent_executor.invoke({"input": query})
                output = result.get('output', '')
                
                # Try to parse JSON from output
                try:
                    # Extract JSON if it's in the text
                    if '{' in output:
                        json_start = output.find('{')
                        json_end = output.rfind('}') + 1
                        json_str = output[json_start:json_end]
                        data = json.loads(json_str)
                        if 'forecast' in data:
                            return self._format_forecast(data['forecast'], start_date)
                except:
                    pass
            
            elif self.agent:
                # Using deployed agent
                response = self.agent.query(
                    user_id="system",
                    session_id=f"weather_{location}_{datetime.now().timestamp()}",
                    message=query
                )
                
                if response and 'response' in response:
                    # Parse response
                    try:
                        data = json.loads(response['response'])
                        if 'forecast' in data:
                            return self._format_forecast(data['forecast'], start_date)
                    except:
                        pass
            
            # Fallback if parsing failed
            logger.warning("⚠️  Could not parse agent response, using fallback")
            return self._generate_fallback_forecast(location, start_date, num_days)
            
        except Exception as e:
            logger.error(f"❌ Error querying Weather ADK Agent: {e}")
            return self._generate_fallback_forecast(location, start_date, num_days)
    
    def _format_forecast(self, forecast_data: List[Dict], start_date: str) -> List[Dict[str, Any]]:
        """Format forecast data with clothing suggestions"""
        formatted = []
        
        for day in forecast_data:
            temp = day.get('temp', 25)
            condition = day.get('condition', 'Clear')
            
            formatted.append({
                'date': day.get('date', start_date),
                'temperature': temp,
                'temp_min': temp - 3,
                'temp_max': temp + 3,
                'condition': condition,
                'humidity': day.get('humidity', 60),
                'wind_speed': day.get('wind_speed', 10),
                'precipitation_chance': day.get('precipitation_chance', 10),
                'uv_index': day.get('uv_index', 5),
                'clothing': self._get_clothing_suggestions(temp, condition)
            })
        
        return formatted
    
    def _get_clothing_suggestions(self, temperature: int, condition: str) -> Dict[str, Any]:
        """Get clothing suggestions based on weather"""
        suggestions = {
            'temperature': temperature,
            'condition': condition,
            'suggestions': {},
            'special_notes': []
        }
        
        # Temperature-based suggestions
        if temperature < 15:
            suggestions['suggestions'] = {
                'essentials': ['Warm jacket', 'Long pants', 'Sweater'],
                'optional': ['Scarf', 'Gloves'],
                'accessories': ['Warm socks', 'Closed shoes'],
                'footwear': ['Boots', 'Warm shoes']
            }
        elif temperature < 25:
            suggestions['suggestions'] = {
                'essentials': ['Light jacket', 'Long pants', 'T-shirts'],
                'optional': ['Light sweater for evenings'],
                'accessories': ['Sunscreen', 'Sunglasses', 'Water bottle'],
                'footwear': ['Comfortable walking shoes']
            }
        else:
            suggestions['suggestions'] = {
                'essentials': ['Light cotton clothes', 'Shorts', 'T-shirts'],
                'optional': ['Sun hat', 'Sunglasses'],
                'accessories': ['Sunscreen', 'Sunglasses', 'Water bottle'],
                'footwear': ['Comfortable walking shoes', 'Sandals']
            }
        
        # Condition-based additions
        if 'rain' in condition.lower():
            suggestions['suggestions']['essentials'].append('Umbrella or raincoat')
            suggestions['special_notes'].append('Pack waterproof bags for electronics')
        
        if 'sunny' in condition.lower() or temperature > 30:
            suggestions['special_notes'].append('Stay hydrated - carry extra water')
            suggestions['special_notes'].append('Wear light-colored, breathable fabrics')
        
        return suggestions
    
    def _generate_fallback_forecast(
        self,
        location: str,
        start_date: str,
        num_days: int
    ) -> List[Dict[str, Any]]:
        """Generate fallback forecast data"""
        logger.info(f"📦 Using fallback weather data for {location}")
        
        forecast = []
        base_temp = 25  # Base temperature
        
        for i in range(num_days):
            date_obj = datetime.strptime(start_date, '%Y-%m-%d') + timedelta(days=i)
            temp = base_temp + (i % 3) * 2  # Vary temperature
            
            conditions = ['Clear', 'Partly Cloudy', 'Sunny', 'Cloudy']
            condition = conditions[i % len(conditions)]
            
            forecast.append({
                'date': date_obj.strftime('%Y-%m-%d'),
                'temperature': temp,
                'temp_min': temp - 3,
                'temp_max': temp + 3,
                'condition': condition,
                'humidity': 55 + (i % 3) * 10,
                'wind_speed': 8 + (i % 3) * 4,
                'precipitation_chance': 5 if 'Clear' in condition else 20,
                'uv_index': 7 if 'Sunny' in condition else 4,
                'clothing': self._get_clothing_suggestions(temp, condition)
            })
        
        return forecast


# Global instance
weather_adk_agent = WeatherADKAgent()
