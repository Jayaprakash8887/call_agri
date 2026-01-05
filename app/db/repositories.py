"""
Repository classes for data access.
Clean separation of data access logic from business logic.
"""

from datetime import datetime
from typing import Any

from app.core.logging import get_logger
from app.db.mongodb import get_collection
from app.models import (
    CallSession,
    FarmerResponse,
    ConsentLog,
    AdvisoryDelivery,
    CompletionStatus,
)

logger = get_logger(__name__)


class CallSessionRepository:
    """Repository for CallSession data."""

    COLLECTION = "call_sessions"

    @classmethod
    def _collection(cls):
        return get_collection(cls.COLLECTION)

    @classmethod
    async def create(cls, session: CallSession) -> str:
        """Create a new call session."""
        doc = session.model_dump()
        result = await cls._collection().insert_one(doc)
        logger.info("call_session_created", call_id=session.call_id)
        return str(result.inserted_id)

    @classmethod
    async def get_by_call_id(cls, call_id: str) -> CallSession | None:
        """Get a call session by call_id."""
        doc = await cls._collection().find_one({"call_id": call_id})
        if doc:
            return CallSession(**doc)
        return None

    @classmethod
    async def update(cls, call_id: str, updates: dict[str, Any]) -> bool:
        """Update a call session."""
        result = await cls._collection().update_one(
            {"call_id": call_id},
            {"$set": updates},
        )
        return result.modified_count > 0

    @classmethod
    async def end_session(
        cls,
        call_id: str,
        duration_sec: int,
        completion_status: CompletionStatus,
    ) -> bool:
        """End a call session with final status."""
        return await cls.update(
            call_id,
            {
                "end_time": datetime.utcnow(),
                "duration_sec": duration_sec,
                "completion_status": completion_status.value,
            },
        )

    @classmethod
    async def get_recent(cls, limit: int = 100) -> list[CallSession]:
        """Get recent call sessions."""
        cursor = cls._collection().find().sort("start_time", -1).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [CallSession(**doc) for doc in docs]


class FarmerResponseRepository:
    """Repository for FarmerResponse data."""

    COLLECTION = "farmer_responses"

    @classmethod
    def _collection(cls):
        return get_collection(cls.COLLECTION)

    @classmethod
    async def create(cls, response: FarmerResponse) -> str:
        """Create a new farmer response."""
        doc = response.model_dump()
        result = await cls._collection().insert_one(doc)
        return str(result.inserted_id)

    @classmethod
    async def create_many(cls, responses: list[FarmerResponse]) -> int:
        """Create multiple farmer responses."""
        if not responses:
            return 0
        docs = [r.model_dump() for r in responses]
        result = await cls._collection().insert_many(docs)
        return len(result.inserted_ids)

    @classmethod
    async def get_by_call_id(cls, call_id: str) -> list[FarmerResponse]:
        """Get all responses for a call."""
        cursor = cls._collection().find({"call_id": call_id})
        docs = await cursor.to_list(length=100)
        return [FarmerResponse(**doc) for doc in docs]

    @classmethod
    async def get_aggregated_stats(cls) -> dict[str, Any]:
        """Get aggregated statistics across all responses."""
        pipeline = [
            {
                "$group": {
                    "_id": "$question_key",
                    "count": {"$sum": 1},
                    "avg_confidence": {"$avg": "$confidence"},
                }
            }
        ]
        cursor = cls._collection().aggregate(pipeline)
        results = await cursor.to_list(length=100)
        return {r["_id"]: r for r in results}


class ConsentLogRepository:
    """Repository for consent audit logs."""

    COLLECTION = "consent_logs"

    @classmethod
    def _collection(cls):
        return get_collection(cls.COLLECTION)

    @classmethod
    async def create(cls, log: ConsentLog) -> str:
        """Create a consent log entry."""
        doc = log.model_dump()
        result = await cls._collection().insert_one(doc)
        logger.info(
            "consent_logged",
            call_id=log.call_id,
            consent=log.consent,
        )
        return str(result.inserted_id)

    @classmethod
    async def get_by_call_id(cls, call_id: str) -> ConsentLog | None:
        """Get consent log for a call."""
        doc = await cls._collection().find_one({"call_id": call_id})
        if doc:
            return ConsentLog(**doc)
        return None


class AdvisoryDeliveryRepository:
    """Repository for advisory delivery records."""

    COLLECTION = "advisory_deliveries"

    @classmethod
    def _collection(cls):
        return get_collection(cls.COLLECTION)

    @classmethod
    async def create(cls, delivery: AdvisoryDelivery) -> str:
        """Record an advisory delivery."""
        doc = delivery.model_dump()
        result = await cls._collection().insert_one(doc)
        logger.info(
            "advisory_delivered",
            call_id=delivery.call_id,
            advisory_id=delivery.advisory_id,
            channel=delivery.delivery_channel,
        )
        return str(result.inserted_id)

    @classmethod
    async def get_by_call_id(cls, call_id: str) -> list[AdvisoryDelivery]:
        """Get all advisory deliveries for a call."""
        cursor = cls._collection().find({"call_id": call_id})
        docs = await cursor.to_list(length=10)
        return [AdvisoryDelivery(**doc) for doc in docs]

    @classmethod
    async def get_delivery_stats(cls) -> dict[str, int]:
        """Get advisory delivery statistics by type."""
        pipeline = [
            {
                "$group": {
                    "_id": "$advisory_id",
                    "count": {"$sum": 1},
                }
            }
        ]
        cursor = cls._collection().aggregate(pipeline)
        results = await cursor.to_list(length=100)
        return {r["_id"]: r["count"] for r in results}
