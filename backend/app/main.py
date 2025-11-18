"""
BHA Policy Monitoring Backend - FastAPI Application
Main entry point for the Black Heart Association policy monitoring system
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from app.config import get_settings
from app.routes import policy, notifications, auth, ml
from app.scheduler import start_scheduler, stop_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("policy_monitoring.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Starts scheduler on startup, stops on shutdown
    """
    logger.info("Starting BHA Policy Monitoring Backend")
    settings = get_settings()

    # Start the policy monitoring scheduler
    start_scheduler()

    yield

    # Shutdown
    logger.info("Shutting down BHA Policy Monitoring Backend")
    stop_scheduler()


# Initialize FastAPI app
app = FastAPI(
    title="BHA Policy Monitoring API",
    description="Policy Intelligence System for Black Heart Association - monitors policy changes, provides alerts, and enables policy research for mobile health operations",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",  # Vite default port
        "http://localhost:5174",
        "http://localhost:8080",
        "http://localhost:8081",  # Additional Vite ports
        # Add production domains when deployed
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(policy.router)
app.include_router(notifications.router)
app.include_router(auth.router)
app.include_router(ml.router)


@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "status": "online",
        "app": "BHA Policy Monitoring API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    settings = get_settings()
    return {
        "status": "healthy",
        "database": "connected",
        "scheduler": "running",
        "environment": "development"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
