"""
Celery application and async task definitions.
"""

from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "call_agri",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes max per task
    task_soft_time_limit=240,  # Soft limit at 4 minutes
    worker_prefetch_multiplier=1,  # One task at a time per worker
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

# Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    # Daily cleanup of expired sessions
    "cleanup-expired-sessions": {
        "task": "app.workers.tasks.cleanup_expired_sessions",
        "schedule": crontab(hour=2, minute=0),  # Run at 2 AM
    },
    # Hourly aggregation of metrics
    "aggregate-call-metrics": {
        "task": "app.workers.tasks.aggregate_call_metrics",
        "schedule": crontab(minute=0),  # Every hour
    },
    # Daily advisory delivery summary
    "daily-advisory-summary": {
        "task": "app.workers.tasks.generate_advisory_summary",
        "schedule": crontab(hour=18, minute=0),  # 6 PM daily
    },
}
