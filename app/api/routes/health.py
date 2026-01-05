"""
Health check endpoint.
"""

from fastapi import APIRouter

from app.db.mongodb import mongodb
from app.db.redis import redis_client

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    health = {
        "status": "healthy",
        "services": {
            "api": True,
            "mongodb": False,
            "redis": False,
        },
    }

    # Check MongoDB
    try:
        if mongodb.client:
            await mongodb.client.admin.command("ping")
            health["services"]["mongodb"] = True
    except Exception:
        pass

    # Check Redis
    try:
        if redis_client.client:
            await redis_client.client.ping()
            health["services"]["redis"] = True
    except Exception:
        pass

    # Overall health
    all_healthy = all(health["services"].values())
    health["status"] = "healthy" if all_healthy else "degraded"

    return health


@router.get("/ready")
async def readiness_check():
    """Readiness check for Kubernetes."""
    return {"ready": True}


@router.get("/live")
async def liveness_check():
    """Liveness check for Kubernetes."""
    return {"live": True}
