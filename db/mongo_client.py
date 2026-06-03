"""Single shared MongoDB client."""
from pymongo import MongoClient

import config

_client = None


def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(config.MONGODB_URI)
    return _client


def get_db():
    return get_client()[config.DB_NAME]
