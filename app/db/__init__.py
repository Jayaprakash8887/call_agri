"""Database module exports."""

from app.db.mongodb import (
    connect_to_mongo,
    close_mongo_connection,
    get_database,
    get_collection,
)
from app.db.redis import (
    connect_to_redis,
    close_redis_connection,
    get_redis,
    get_state_store,
    StateStore,
)
from app.db.repositories import (
    CallSessionRepository,
    FarmerResponseRepository,
    ConsentLogRepository,
    AdvisoryDeliveryRepository,
)

__all__ = [
    # MongoDB
    "connect_to_mongo",
    "close_mongo_connection",
    "get_database",
    "get_collection",
    # Redis
    "connect_to_redis",
    "close_redis_connection",
    "get_redis",
    "get_state_store",
    "StateStore",
    # Repositories
    "CallSessionRepository",
    "FarmerResponseRepository",
    "ConsentLogRepository",
    "AdvisoryDeliveryRepository",
]
