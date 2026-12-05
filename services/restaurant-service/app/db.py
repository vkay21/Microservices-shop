import os

from pymongo import MongoClient

# Set MONGO_URL in Docker/Kubernetes. "mongomock://" gives an in-memory database for tests.
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "restaurants")

if MONGO_URL.startswith("mongomock://"):
    import mongomock

    client = mongomock.MongoClient()
else:
    client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=3000)

db = client[MONGO_DB]
restaurants = db["restaurants"]  # one document per restaurant, menu stored inside it
