from dotenv import load_dotenv
from pymongo import MongoClient
import os


load_dotenv()

MONGO_URI=os.getenv("MONGO_URI")
DB_NAME=os.getenv("DB_NAME","rbac-diagnosis")

try:
    client=MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info() # trigger connection check
except Exception as e:
    print(f"MongoDB connection failed: {e}. Using mongomock.")
    import mongomock
    client=mongomock.MongoClient()

db=client[DB_NAME]


users_collection=db["users"]
reports_collection=db["reports"]
diagnosis_collection=db["diagnosis_history"]