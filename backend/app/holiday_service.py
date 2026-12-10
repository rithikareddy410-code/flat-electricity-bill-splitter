

import requests

from datetime import date
from functools import lru_cache


API_URL = "https://api.apibharat.com/v1/holidays"


@lru_cache(maxsize=10)
def get_public_holidays(year: int, country_code: str = "IN"):
    """Fetch Indian public holidays for a year."""

    if country_code.upper() != "IN":
        raise ValueError("This holiday service currently supports India only")

    url = f"{API_URL}/{year}"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        payload = response.json()

    except (requests.RequestException, ValueError) as error:
        raise RuntimeError(
            f"Unable to fetch public holidays: {error}"
        ) from error

    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise RuntimeError("Holiday API returned an unsuccessful response")

    data = payload.get("data", {})
    holidays = data.get("holidays") if isinstance(data, dict) else None

    if not isinstance(holidays, list):
        raise RuntimeError("Invalid holiday data received")

    return holidays


def is_public_holiday(
    check_date: date,
    country_code: str = "IN"
):
    """Check whether a date is an Indian public holiday."""

    holidays = get_public_holidays(
        check_date.year,
        country_code
    )

    for holiday in holidays:
        if holiday.get("holiday_date") == check_date.isoformat():
            return {
                "is_holiday": True,
                "date": holiday.get("holiday_date"),
                "name": holiday.get("name"),
                "local_name": holiday.get("name"),
                "type": holiday.get("type")
            }

    return {
        "is_holiday": False,
        "date": check_date.isoformat(),
        "name": None,
        "local_name": None,
        "type": None
    }
