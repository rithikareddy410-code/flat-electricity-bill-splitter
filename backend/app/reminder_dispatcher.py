

import logging

from datetime import date, datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from .database import database
from .reminder_service import get_reminder_rule
from .notification_service import send_email, send_sms
from .holiday_service import is_public_holiday


logger = logging.getLogger(__name__)


def send_once(
    bill_id,
    due_date,
    recipient_id,
    rule_name,
    notification_type,
    channel,
    recipient,
    subject,
    message
):
    """
    Prevent the same reminder from being sent
    repeatedly for the same bill and reminder rule.
    """

    log_key = {
        "bill_id": bill_id,
        "due_date": due_date,
        "recipient_id": recipient_id,
        "rule_name": rule_name,
        "notification_type": notification_type,
        "channel": channel
    }

    existing = database.notification_logs.find_one(log_key)

    if existing:
        return False

    if channel == "email":
        send_email(recipient, subject, message, bill_id)

    elif channel == "sms":
        send_sms(recipient, message, bill_id)

    else:
        raise ValueError("Unsupported notification channel")

    database.notification_logs.insert_one({
        **log_key,
        "sent_at": datetime.now(timezone.utc)
    })

    return True


def process_bill_reminders(
    bill_id: str,
    today: date = None
):
    """
    Check a bill's due date and notify unpaid members
    according to configured JSON reminder rules.

    On Indian public holidays:
    - Email reminders continue.
    - SMS reminders are skipped.

    If the holiday API fails:
    - Normal reminder behavior continues.
    - The API failure is logged.
    """

    if today is None:
        today = date.today()

    try:
        bill_object_id = ObjectId(bill_id)
    except (InvalidId, TypeError):
        raise ValueError("Invalid bill ID")

    bill = database.bills.find_one({
        "_id": bill_object_id
    })

    if not bill:
        raise ValueError("Bill not found")

    if bill.get("status") == "SETTLED":
        return {
            "message": "Bill is already settled. No reminders required."
        }

    due_date = date.fromisoformat(bill["due_date"])

    days_until_due = (due_date - today).days

    rule = get_reminder_rule(days_until_due)

    # Check public holiday status before sending reminders.
    # If the API fails, continue with normal reminder behavior.
    sms_enabled = rule["sms"]
    holiday_detected = False

    if sms_enabled:
        try:
            holiday_info = is_public_holiday(today)

            if holiday_info["is_holiday"]:
                holiday_detected = True
                sms_enabled = False

                logger.info(
                    "Public holiday detected. SMS skipped. "
                    "bill_id=%s date=%s holiday=%s",
                    bill_id,
                    today.isoformat(),
                    holiday_info.get("name")
                )

        except Exception:
            logger.exception(
                "Holiday API check failed. "
                "Continuing with normal reminder rules. bill_id=%s",
                bill_id
            )

    result = {
        "bill_id": bill_id,
        "days_until_due": days_until_due,
        "rule": rule["name"],
        "holiday_detected": holiday_detected,
        "emails_sent": 0,
        "sms_queued": 0,
        "admin_emails_sent": 0,
        "skipped_missing_phone": 0,
        "skipped_missing_email": 0
    }

    if not any([
        rule["email"],
        sms_enabled,
        rule["admin_summary_email"]
    ]):
        return result

    unpaid_members = []

    for share in bill.get("shares", []):

        if share.get("is_paid", False):
            continue

        try:
            member_object_id = ObjectId(share["member_id"])
        except (InvalidId, TypeError):
            continue

        member = database.users.find_one({
            "_id": member_object_id
        })

        if not member:
            continue

        member_name = member.get("name", "Member")
        member_email = member.get("email")
        phone_number = member.get("phone_number")

        unpaid_members.append({
            "name": member_name,
            "amount": share["amount"],
            "member_id": share["member_id"]
        })

        message = (
            f"Hello {member_name}, your electricity bill share "
            f"is Rs. {share['amount']}. "
            f"Payment due date: {due_date.isoformat()}. "
            f"Please complete your payment."
        )

        subject = "Electricity Bill Payment Reminder"

        # Send email reminders.
        if rule["email"]:

            if member_email:
                sent = send_once(
                    bill_id,
                    due_date.isoformat(),
                    share["member_id"],
                    rule["name"],
                    "member_reminder",
                    "email",
                    member_email,
                    subject,
                    message
                )

                if sent:
                    result["emails_sent"] += 1

            else:
                result["skipped_missing_email"] += 1

        # Queue SMS only when the day is not a public holiday.
        if sms_enabled:

            if phone_number:
                queued = send_once(
                    bill_id,
                    due_date.isoformat(),
                    share["member_id"],
                    rule["name"],
                    "member_reminder",
                    "sms",
                    phone_number,
                    subject,
                    message
                )

                if queued:
                    result["sms_queued"] += 1

            else:
                result["skipped_missing_phone"] += 1

    # Send overdue summary to administrators.
    if rule["admin_summary_email"] and unpaid_members:

        admins = database.users.find({
            "role": "flat_admin"
        })

        summary_lines = [
            f"{member['name']}: Rs. {member['amount']}"
            for member in unpaid_members
        ]

        summary = (
            f"Overdue electricity bill: {bill_id}\n"
            f"Due date: {due_date.isoformat()}\n"
            f"Days overdue: {abs(days_until_due)}\n"
            f"Unpaid members:\n"
            + "\n".join(summary_lines)
        )

        for admin in admins:

            if not admin.get("email"):
                continue

            sent = send_once(
                bill_id,
                due_date.isoformat(),
                str(admin["_id"]),
                rule["name"],
                "admin_summary",
                "email",
                admin["email"],
                "Overdue Electricity Bill - Admin Summary",
                summary
            )

            if sent:
                result["admin_emails_sent"] += 1

    return result
