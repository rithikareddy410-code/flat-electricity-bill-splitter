
import os
import smtplib
import logging

from datetime import datetime, timezone
from email.message import EmailMessage

from .database import database

logger = logging.getLogger(__name__)


def send_email(to_email: str, subject: str, body: str, bill_id: str):
    """Send an email through the local Mailpit SMTP server."""

    message = EmailMessage()
    message["From"] = os.getenv("EMAIL_FROM", "flat-bills@example.com")
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    smtp_host = os.getenv("SMTP_HOST", "localhost")
    smtp_port = int(os.getenv("SMTP_PORT", "1025"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.send_message(message)

        logger.info("Email sent successfully. bill_id=%s", bill_id)
        return True

    except Exception:
        logger.exception("Email sending failed. bill_id=%s", bill_id)
        raise


def send_sms(to_phone: str, message: str, bill_id: str):
    """Save an SMS message to MongoDB instead of using a paid SMS service."""

    sms_record = {
        "phone_number": to_phone,
        "message": message,
        "bill_id": bill_id,
        "status": "QUEUED",
        "created_at": datetime.now(timezone.utc)
    }

    result = database.sms_outbox.insert_one(sms_record)

    logger.info(
        "SMS saved to outbox successfully. bill_id=%s",
        bill_id
    )

    return str(result.inserted_id)
