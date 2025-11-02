"""
Main FastAPI application entry point for AI Trip Planner
"""
import os
import warnings
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import logging

# Suppress known warnings
warnings.filterwarnings('ignore', category=FutureWarning, module='google.cloud.aiplatform')
warnings.filterwarnings('ignore', category=UserWarning, module='vertexai.generative_models')

from app.api.v1 import payments, reasoning
from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# No global services needed - all handled in endpoints

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting AI Trip Planner API...")
    
    # Initialize ADK service for deployed reasoning engine
    from app.services.vertex_adk_service import initialize_adk_service
    
    # Your deployed reasoning engine details
    project_id = "integral-accord-472414-t0"
    location = "us-central1"
    resource_name = f"projects/{project_id}/locations/{location}/reasoningEngines/4021982748079030272"
    
    logger.info(f"🚀 Initializing Vertex AI Reasoning Engine (ADK)...")
    logger.info(f"📍 Project: {project_id}")
    logger.info(f"📍 Location: {location}")
    logger.info(f"📍 Resource: {resource_name}")
    
    try:
        initialize_adk_service(project_id, location, resource_name)
        logger.info("✅ ADK Reasoning Engine initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize ADK Reasoning Engine: {e}")
        logger.warning("⚠️  Application will continue but AI features may not work")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Trip Planner API...")

# Create FastAPI app
app = FastAPI(
    title="AI Trip Planner API",
    description="Personalized trip planning with Google AI technologies",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.CORS_ALLOW_ALL else settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Trip Planner API",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to AI Trip Planner API",
        "docs": "/api/docs",
        "version": "1.0.0"
    }

# Include API routers - Only reasoning engine and payments
app.include_router(
    reasoning.router,
    prefix="/api/v1/reasoning",
    tags=["reasoning-engine"]
)

app.include_router(
    payments.router,
    prefix="/api/v1/payments",
    tags=["payments"]
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all uncaught exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
