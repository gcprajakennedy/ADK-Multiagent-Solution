"""
Application configuration and settings
"""
import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings"""
    
    # GCP Configuration
    GCP_PROJECT_ID: str = Field(default="integral-accord-472414-t0")
    GCP_LOCATION: str = Field(default="us-central1")  # Use us-central1 for latest Gemini 2.0 models
    GOOGLE_APPLICATION_CREDENTIALS: str = Field(default="./service-account-key.json")
    USE_MOCK_PAYMENTS: bool = True
    ENVIRONMENT: str = "development"
    
    # API Keys
    GOOGLE_MAPS_API_KEY: str = Field(default="")
    GEMINI_API_KEY: str = Field(default="")
    WEATHER_API_KEY: str = Field(default="")
    
    # Firebase Configuration
    FIREBASE_PROJECT_ID: str = Field(default="integral-accord-472414-t0")
    
    # Backend Configuration
    BACKEND_URL: str = Field(default="http://localhost:8000")
    FRONTEND_URL: str = Field(default="http://localhost:5173")
    
    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://localhost:3000",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:59418",
            "http://127.0.0.1:59419",
            "https://integral-accord-472414-t0.web.app",
            "https://integral-accord-472414-t0.firebaseapp.com"
        ]
    )
    CORS_ALLOW_ALL: bool = Field(default=True)  # Allow all origins in development
    
    # Payment Gateway
    RAZORPAY_KEY_ID: str = Field(default="")
    RAZORPAY_KEY_SECRET: str = Field(default="")
    
    # BigQuery
    BIGQUERY_DATASET: str = Field(default="trip_planner_data")
    
    # API Configuration
    API_VERSION: str = Field(default="v1")
    RATE_LIMIT_PER_MINUTE: int = Field(default=60)
    
    # Security
    JWT_SECRET: str = Field(default="your-secret-key-change-in-production")
    JWT_EXPIRY_HOURS: int = Field(default=24)
    SESSION_SECRET: str = Field(default="your-session-secret-change-in-production")
    
    # Gemini AI Configuration
    GEMINI_MODEL: str = Field(default="gemini-2.0-flash")
    GEMINI_TEMPERATURE: float = Field(default=0.7)
    GEMINI_MAX_TOKENS: int = Field(default=16384)  # Increased to handle detailed itineraries
    
    # Vertex AI Agent Engine (deployed ADK agent)
    VERTEX_AGENT_RESOURCE_ID: str = Field(default="")  # Set to use deployed agent
    USE_VERTEX_AI_FOR_TRIPS: bool = Field(default=True)  # Use Vertex AI for trip generation ✅ ENABLED
    
    # MCP (Model Context Protocol) Configuration
    USE_MCP_CULTURAL: bool = Field(default=False)  # Use MCP server for cultural insights (DISABLED - causes hanging)
    
    # Weather Configuration
    USE_WEATHER_ADK_AGENT: bool = Field(default=False)  # Use ADK Agent for live weather data (disabled for stability)
    
    # Travel Concierge Multi-Agent System
    USE_TRAVEL_CONCIERGE: bool = Field(default=False)  # Use multi-agent travel concierge system (disabled for faster generation)
    
    # Email Configuration
    SMTP_HOST: str = Field(default="smtp.gmail.com")
    SMTP_PORT: int = Field(default=587)
    SMTP_USER: str = Field(default="")
    SMTP_PASSWORD: str = Field(default="")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()
