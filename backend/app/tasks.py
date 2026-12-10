

from datetime import datetime
from zoneinfo import ZoneInfo

from .celery_app import celery_app
from .database import database
from .reminder_dispatcher import process_bill_reminders
from .holiday_service import is_public_holiday

@celery_app.task(
    name="backend.app.tasks.celery_health_check"
)
def celery_health_check():
    """Check whether the Celery worker is running."""

    return {
        "status": "success",
        "message": "Celery worker is running!"
    }


@celery_app.task(
    name="backend.app.tasks.process_bill_reminders_task"
)
def process_bill_reminders_task(bill_id: str):
    """Process reminders for one electricity bill."""

    return process_bill_reminders(bill_id)


@celery_app.task(
    name="backend.app.tasks.scan_split_bills_for_reminders"
)

def scan_split_bills_for_reminders():
    """Find split bills and skip reminder scanning on public holidays."""

    today = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).date()

    try:
        holiday = is_public_holiday(today)

    except Exception as error:
        print(f"Holiday API warning: {error}")
        holiday = {"is_holiday": False}

    if holiday["is_holiday"]:
        return {
            "status": "skipped",
            "reason": "public_holiday",
            "date": today.isoformat(),
            "holiday_name": holiday.get("name"),
            "queued_count": 0,
            "queued_tasks": []
        }

    bills = database.bills.find(
        {"status": "SPLIT"},
        {"_id": 1}
    )

    queued_tasks = []

    for bill in bills:
        bill_id = str(bill["_id"])

        task = process_bill_reminders_task.delay(bill_id)

        queued_tasks.append({
            "bill_id": bill_id,
            "task_id": task.id
        })

    return {
        "status": "success",
        "queued_count": len(queued_tasks),
        "queued_tasks": queued_tasks
    }

@celery_app.task(
    name="backend.app.tasks.process_sms_outbox"
)
def process_sms_outbox():
    """Inspect queued SMS messages without falsely marking them delivered."""

    queued_count = database.sms_outbox.count_documents({
        "status": "QUEUED"
    })

    return {
        "status": "success",
        "message": "SMS outbox checked. No SMS gateway is configured.",
        "queued_count": queued_count,
        "delivered_count": 0
    }
