"""
Main FastAPI application - Vertex AI Reasoning Engine Edition
This is a clean version that ONLY loads the Vertex AI reasoning endpoint
"""
import warnings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import logging

# Suppress warnings
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    logger.info("=" * 80)
    logger.info("🚀 Starting AI Trip Planner with Vertex AI Reasoning Engine")
    logger.info("=" * 80)
    
    # Initialize ADK service for deployed reasoning engine
    from app.services.vertex_adk_service import initialize_adk_service
    
    # Your deployed reasoning engine details
    project_id = "integral-accord-472414-t0"
    location = "us-central1"
    resource_name = f"projects/{project_id}/locations/{location}/reasoningEngines/4021982748079030272"
    
    logger.info(f"📍 Project: {project_id}")
    logger.info(f"📍 Location: {location}")
    logger.info(f"📍 Reasoning Engine ID: 4021982748079030272")
    logger.info(f"📍 Full Resource: {resource_name}")
    
    try:
        initialize_adk_service(project_id, location, resource_name)
        logger.info("✅ Vertex AI Reasoning Engine initialized successfully!")
        logger.info("✅ ADK agents are ready to use")
    except Exception as e:
        logger.error(f"❌ Failed to initialize Reasoning Engine: {e}")
        logger.error("⚠️  Application will start but AI features won't work")
        import traceback
        traceback.print_exc()
    
    logger.info("=" * 80)
    
    yield
    
    logger.info("Shutting down AI Trip Planner...")

# Create FastAPI app
app = FastAPI(
    title="AI Trip Planner - Vertex AI Edition",
    description="Conversational AI powered by Vertex AI Reasoning Engine with ADK agents",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# Configure CORS - allow all for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    from app.services.vertex_adk_service import is_adk_available
    
    return {
        "status": "healthy",
        "service": "AI Trip Planner - Vertex AI Edition",
        "version": "2.0.0",
        "vertex_ai_reasoning_engine": "connected" if is_adk_available() else "unavailable",
        "reasoning_engine_id": "4021982748079030272"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "🤖 AI Trip Planner - Vertex AI Conversational Edition",
        "docs": "/api/docs",
        "endpoints": {
            "chat": "/api/v1/reasoning/query",
            "health": "/health"
        },
        "version": "2.0.0",
        "powered_by": "Google Vertex AI Reasoning Engine with ADK Agents"
    }

# Import and include the reasoning router
logger.info("📦 Loading reasoning router...")
try:
    from app.api.v1 import reasoning
    
    app.include_router(
        reasoning.router,
        prefix="/api/v1/reasoning",
        tags=["vertex-ai-reasoning"]
    )
    logger.info("✅ Reasoning router loaded at /api/v1/reasoning")
except Exception as e:
    logger.error(f"❌ Failed to load reasoning router: {e}")
    import traceback
    traceback.print_exc()

# Add a simple test endpoint
@app.get("/api/v1/reasoning/status")
async def reasoning_status():
    """Check if reasoning engine is available"""
    from app.services.vertex_adk_service import is_adk_available, get_adk_service
    
    available = is_adk_available()
    
    if available:
        service = get_adk_service()
        return {
            "status": "operational",
            "reasoning_engine_id": "4021982748079030272",
            "project": service.project_id,
            "location": service.location,
            "enabled": service.enabled,
            "message": "Vertex AI Reasoning Engine with ADK agents is ready"
        }
    else:
        return {
            "status": "unavailable",
            "message": "Reasoning engine not initialized"
        }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting server with uvicorn...")
    uvicorn.run(
        "main_vertex:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
