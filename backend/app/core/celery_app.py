from __future__ import annotations

import os
from celery import Celery
from celery.schedules import crontab

# Broker and backend both use Redis in dev
BROKER_URL = os.getenv("REDIS_URL") or os.getenv("CELERY_BROKER_URL") or "redis://localhost:6379/0"
RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND") or BROKER_URL

# Create Celery application
celery_app = Celery(
    "martechengine",
    broker=BROKER_URL,
    backend=RESULT_BACKEND,
    include=[
        "app.tasks.billing_tasks",
        "app.tasks.scheduled_tasks",
    ],
)

# Reasonable defaults; tweak if needed later
celery_app.conf.task_acks_late = True
celery_app.conf.result_expires = 3600
celery_app.conf.worker_prefetch_multiplier = 1

# Periodic task schedule (Celery Beat)
celery_app.conf.beat_schedule = {
    # Trial expiration check daily at 03:15 UTC
    "trial-expiration-daily": {
        "task": "app.tasks.scheduled_tasks.run_trial_expiration_check",
        "schedule": crontab(minute=15, hour=3),
    },
    # Monthly refill runner executes daily at 03:45 UTC; logic enforces 30-day cadence
    "monthly-refill-daily": {
        "task": "app.tasks.scheduled_tasks.run_monthly_refill",
        "schedule": crontab(minute=45, hour=3),
    },
}
