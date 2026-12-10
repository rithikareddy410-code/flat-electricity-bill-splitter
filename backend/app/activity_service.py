
from datetime import datetime, timezone
from typing import Any

from .database import database


def log_activity(
    user_id: str | None,
    action: str,
    details: dict[str, Any] | None = None
):
    """
    Record an important user or system activity in MongoDB.
    """

    activity_record = {
        "user_id": user_id,
        "action": action,
        "details": details or {},
        "created_at": datetime.now(timezone.utc)
    }

    result = database.activity_logs.insert_one(activity_record)

    return str(result.inserted_id)
