

import os

from celery import Celery
from celery.schedules import crontab


REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)


celery_app = Celery(
    "flat_electricity_bill_splitter",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["backend.app.tasks"]
)


celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    broker_connection_retry_on_startup=True
)


# Schedule electricity bill reminders every day at 9 AM
celery_app.conf.beat_schedule = {
    "daily-electricity-bill-reminders": {
        "task": "backend.app.tasks.scan_split_bills_for_reminders",
        "schedule": crontab(hour=9, minute=0)
    }
}
