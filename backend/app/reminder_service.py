
import json
from pathlib import Path


RULES_FILE = Path(__file__).with_name("reminder_rules.json")


def load_reminder_rules():
    """Load reminder rules from the JSON configuration file."""

    with open(RULES_FILE, "r", encoding="utf-8") as file:
        configuration = json.load(file)

    return configuration["rules"]


def get_reminder_rule(days_until_due: int):
    """Return the matching reminder rule for the given number of days."""

    rules = load_reminder_rules()

    for rule in rules:
        minimum = rule["min_days_until_due"]
        maximum = rule["max_days_until_due"]

        if minimum is not None and days_until_due < minimum:
            continue

        if maximum is not None and days_until_due > maximum:
            continue

        return rule

    raise ValueError("No matching reminder rule found")
