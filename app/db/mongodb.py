"""
MongoDB/DocumentDB connection management.
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class MongoDB:
    """MongoDB/DocumentDB connection manager."""

    client: AsyncIOMotorClient | None = None
    db: AsyncIOMotorDatabase | None = None


mongodb = MongoDB()


async def connect_to_mongo() -> None:
    """Connect to MongoDB/DocumentDB."""
    logger.info("connecting_to_mongodb", uri=settings.mongodb_uri[:30] + "...")

    mongodb.client = AsyncIOMotorClient(
        settings.mongodb_uri,
        maxPoolSize=50,
        minPoolSize=10,
        serverSelectionTimeoutMS=5000,
    )
    mongodb.db = mongodb.client[settings.mongodb_database]

    # Verify connection
    try:
        await mongodb.client.admin.command("ping")
        logger.info("mongodb_connected", database=settings.mongodb_database)
    except Exception as e:
        logger.error("mongodb_connection_failed", error=str(e))
        raise


async def close_mongo_connection() -> None:
    """Close MongoDB connection."""
    if mongodb.client:
        mongodb.client.close()
        logger.info("mongodb_disconnected")


def get_database() -> AsyncIOMotorDatabase:
    """Get the database instance."""
    if mongodb.db is None:
        raise RuntimeError("MongoDB not connected. Call connect_to_mongo first.")
    return mongodb.db


def get_collection(name: str):
    """Get a collection by name."""
    db = get_database()
    return db[name]
