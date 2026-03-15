from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "traffic_analyzer")

# Lazy initialization - connect only when needed
_client = None
_db = None

def _get_client():
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
        # Verify connection works
        try:
            _client.server_info()
        except Exception as e:
            _client = None
            raise RuntimeError(f"Failed to connect to MongoDB: {e}")
    return _client

def get_db():
    global _db
    if _db is None:
        client = _get_client()
        _db = client[DB_NAME]
    return _db