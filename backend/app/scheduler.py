
import logging
from datetime import date, datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from .database import database
from .reminder_service import get_reminder_rule
from .notification_service import send_email, send_sms

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def check_payment_reminders():
    """Check unpaid bill shares and send reminders according to rules."""

    today = date.today()

    bills = database.bills.find({
        "due_date": {"$exists": True, "$ne": None},
        "shares": {"$exists": True}
    })

    for bill in bills:
        try:
            due_date = date.fromisoformat(str(bill["due_date"])[:10])
        except (ValueError, TypeError):
            logger.warning("Invalid due date for bill %s", bill.get("_id"))
            continue

        days_until_due = (due_date - today).days

        try:
            rule = get_reminder_rule(days_until_due)
        except ValueError:
            logger.warning("No reminder rule for bill %s", bill.get("_id"))
            continue

        if rule["name"] == "no_reminder":
            continue

        bill_id = str(bill["_id"])

        for share in bill.get("shares", []):
            if share.get("is_paid", False):
                continue

            member_id = share.get("member_id")

            member = database.users.find_one({
                "_id": __import__("bson").ObjectId(str(member_id))
            }) if member_id else None

            if not member:
                continue

            amount = share.get("amount", 0)
            name = member.get("name", "Member")
            email = member.get("email", "")
            phone = member.get("phone_number", "")

            message = (
                f"Hello {name}, your electricity bill share of "
                f"Rs. {amount} is unpaid. "
                f"Due date: {due_date.isoformat()}. "
                f"Please complete your payment."
            )

            # Use a unique key to prevent duplicate reminders
            reminder_key = (
                f"{bill_id}_{member_id}_{rule['name']}_{today.isoformat()}"
            )

            if rule.get("email") and email:
                already_sent = database.reminder_logs.find_one({
                    "reminder_key": reminder_key,
                    "channel": "email"
                })

                if not already_sent:
                    try:
                        send_email(
                            email,
                            "Electricity Bill Payment Reminder",
                            message,
                            bill_id
                        )

                        database.reminder_logs.insert_one({
                            "reminder_key": reminder_key,
                            "bill_id": bill_id,
                            "member_id": str(member_id),
                            "channel": "email",
                            "created_at": datetime.now(timezone.utc)
                        })
                    except Exception:
                        logger.exception(
                            "Email reminder failed for bill %s", bill_id
                        )

            if rule.get("sms") and phone:
                already_sent = database.reminder_logs.find_one({
                    "reminder_key": reminder_key,
                    "channel": "sms"
                })

                if not already_sent:
                    try:
                        send_sms(phone, message, bill_id)

                        database.reminder_logs.insert_one({
                            "reminder_key": reminder_key,
                            "bill_id": bill_id,
                            "member_id": str(member_id),
                            "channel": "sms",
                            "created_at": datetime.now(timezone.utc)
                        })
                    except Exception:
                        logger.exception(
                            "SMS reminder failed for bill %s", bill_id
                        )

            if rule.get("admin_summary_email"):
                admin = database.users.find_one({
                    "role": "flat_admin"
                })

                if admin and admin.get("email"):
                    admin_key = f"{reminder_key}_admin"

                    if not database.reminder_logs.find_one({
                        "reminder_key": admin_key,
                        "channel": "admin_email"
                    }):
                        try:
                            send_email(
                                admin["email"],
                                "Overdue Electricity Payment",
                                message,
                                bill_id
                            )

                            database.reminder_logs.insert_one({
                                "reminder_key": admin_key,
                                "bill_id": bill_id,
                                "member_id": str(member_id),
                                "channel": "admin_email",
                                "created_at": datetime.now(timezone.utc)
                            })
                        except Exception:
                            logger.exception(
                                "Admin reminder failed for bill %s", bill_id
                            )



def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            check_payment_reminders,
            trigger="interval",
            hours=24,
            id="payment_reminder_job",
            replace_existing=True
        )
        scheduler.start()
        print("SUCCESS: Payment reminder scheduler started!")
    else:
        print("Payment reminder scheduler is already running.")



def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Payment reminder scheduler stopped")
