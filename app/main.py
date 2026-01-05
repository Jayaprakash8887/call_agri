"""
Voice-based Crop & Input Readiness System
Main application entry point
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import calls, agent, advisory, channels, health, simulate
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.mongodb import connect_to_mongo, close_mongo_connection
from app.db.redis import connect_to_redis, close_redis_connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown events."""
    # Startup
    setup_logging()
    await connect_to_mongo()
    await connect_to_redis()
    yield
    # Shutdown
    await close_mongo_connection()
    await close_redis_connection()


app = FastAPI(
    title="Voice Crop Readiness API",
    description="Telephony-first, Agent-driven Voice AI for Small & Marginal Farmers",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(calls.router, prefix="/calls", tags=["Calls"])
app.include_router(agent.router, prefix="/agent", tags=["Agent"])
app.include_router(advisory.router, prefix="/advisory", tags=["Advisory"])
app.include_router(channels.router, prefix="/channel", tags=["Channels"])
app.include_router(simulate.router, prefix="/simulate", tags=["Simulation"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Voice Crop Readiness API",
        "version": "0.1.0",
        "status": "running",
    }
