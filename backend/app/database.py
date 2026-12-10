
from pymongo import MongoClient
from .config import MONGODB_URL, DATABASE_NAME

# Connect to MongoDB
client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000
)

# Select our project database
database = client[DATABASE_NAME]


def check_database_connection():
    try:
        client.admin.command("ping")
        return True
    except Exception:
        return False
