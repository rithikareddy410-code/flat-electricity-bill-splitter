
import os

APP_NAME = "Flat Electricity Bill Splitter"

MONGODB_URL = os.getenv(
    "MONGODB_URL",
    "mongodb://localhost:27017"
)

DATABASE_NAME = "flat_electricity_db"

FAKE_LLM = os.getenv("FAKE_LLM", "true").lower() == "true"
