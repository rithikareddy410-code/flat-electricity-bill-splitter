
import pymupdf as fitz
import re
from datetime import datetime


def extract_bill_details(text: str) -> dict:
    """
    Extract electricity bill details from PDF text.
    Validates dates before returning them.
    """

    details = {
        "billing_period_start": None,
        "billing_period_end": None,
        "units_consumed": None,
        "total_amount": None,
        "due_date": None
    }

    units = re.search(
        r"(?:units consumed|consumed units|total units)\s*[:\-]?\s*(\d+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )

    if units:
        details["units_consumed"] = float(units.group(1))

    amount = re.search(
        r"(?:total amount|bill amount|amount payable)\s*[:\-]?\s*₹?\s*(\d+(?:\.\d{1,2})?)",
        text,
        re.IGNORECASE
    )

    if amount:
        details["total_amount"] = float(amount.group(1))

    dates = re.findall(
        r"\b\d{2}-\d{2}-\d{4}\b",
        text
    )

    valid_dates = []

    for value in dates:
        try:
            parsed_date = datetime.strptime(value, "%d-%m-%Y")
            if parsed_date.year >= 2000:
                valid_dates.append(parsed_date.strftime("%d-%m-%Y"))
        except ValueError:
            continue

    if len(valid_dates) >= 3:
        details["billing_period_start"] = valid_dates[0]
        details["billing_period_end"] = valid_dates[1]
        details["due_date"] = valid_dates[2]

    return details


def read_pdf_text(file_path: str) -> str:
    text = ""

    with fitz.open(file_path) as pdf:
        for page in pdf:
            text += page.get_text()

    return text


def read_pdf_text_from_bytes(pdf_bytes: bytes) -> str:
    text = ""

    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        for page in pdf:
            text += page.get_text()

    return text
