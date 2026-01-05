"""
Redis connection management for conversation state.
"""

import json
from typing import Any

import redis.asyncio as redis

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class RedisClient:
    """Redis connection manager."""

    pool: redis.ConnectionPool | None = None
    client: redis.Redis | None = None


redis_client = RedisClient()


async def connect_to_redis() -> None:
    """Connect to Redis."""
    logger.info("connecting_to_redis", url=settings.redis_url[:20] + "...")

    redis_client.pool = redis.ConnectionPool.from_url(
        settings.redis_url,
        max_connections=50,
        decode_responses=True,
    )
    redis_client.client = redis.Redis(connection_pool=redis_client.pool)

    # Verify connection
    try:
        await redis_client.client.ping()
        logger.info("redis_connected")
    except Exception as e:
        logger.error("redis_connection_failed", error=str(e))
        raise


async def close_redis_connection() -> None:
    """Close Redis connection."""
    if redis_client.client:
        await redis_client.client.close()
    if redis_client.pool:
        await redis_client.pool.disconnect()
    logger.info("redis_disconnected")


def get_redis() -> redis.Redis:
    """Get the Redis client instance."""
    if redis_client.client is None:
        raise RuntimeError("Redis not connected. Call connect_to_redis first.")
    return redis_client.client


class StateStore:
    """
    Conversation state storage using Redis.
    Stores ephemeral conversation state with TTL.
    """

    KEY_PREFIX = "call_state:"

    def __init__(self, redis_instance: redis.Redis | None = None):
        self._redis = redis_instance

    @property
    def redis(self) -> redis.Redis:
        return self._redis or get_redis()

    def _key(self, call_id: str) -> str:
        """Generate Redis key for a call."""
        return f"{self.KEY_PREFIX}{call_id}"

    async def get(self, call_id: str) -> dict[str, Any] | None:
        """Get conversation state for a call."""
        key = self._key(call_id)
        data = await self.redis.get(key)

        if data is None:
            return None

        return json.loads(data)

    async def set(
        self,
        call_id: str,
        state: dict[str, Any],
        ttl: int | None = None,
    ) -> None:
        """Set conversation state for a call."""
        key = self._key(call_id)
        ttl = ttl or settings.redis_state_ttl

        await self.redis.set(key, json.dumps(state, default=str), ex=ttl)

    async def delete(self, call_id: str) -> None:
        """Delete conversation state for a call."""
        key = self._key(call_id)
        await self.redis.delete(key)

    async def exists(self, call_id: str) -> bool:
        """Check if state exists for a call."""
        key = self._key(call_id)
        return bool(await self.redis.exists(key))

    async def extend_ttl(self, call_id: str, ttl: int | None = None) -> None:
        """Extend TTL for a call's state."""
        key = self._key(call_id)
        ttl = ttl or settings.redis_state_ttl
        await self.redis.expire(key, ttl)


# Singleton instance
_state_store: StateStore | None = None


def get_state_store() -> StateStore:
    """Get the state store singleton."""
    global _state_store
    if _state_store is None:
        _state_store = StateStore()
    return _state_store
