"""
Script to delete and recreate Pinecone index with correct dimensions
Run this once to fix the dimension mismatch error
"""
import os
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
import time

load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV", "us-east-1")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "rbac-diagnosis-index")

print(f"Connecting to Pinecone...")
pc = Pinecone(api_key=PINECONE_API_KEY)

# Check if index exists
existing_indexes = [i["name"] for i in pc.list_indexes()]
print(f"Existing indexes: {existing_indexes}")

if PINECONE_INDEX_NAME in existing_indexes:
    print(f"Deleting old index: {PINECONE_INDEX_NAME}")
    pc.delete_index(PINECONE_INDEX_NAME)
    print("Waiting for deletion to complete...")
    time.sleep(10)  # Increased wait time
    
    # Wait until index is fully deleted
    while True:
        existing = [i["name"] for i in pc.list_indexes()]
        if PINECONE_INDEX_NAME not in existing:
            break
        print("Still deleting...", end="", flush=True)
        time.sleep(2)
    print("\n✅ Index deleted successfully")

# Create new index with correct dimension (384 for HuggingFace embeddings)
print(f"Creating new index: {PINECONE_INDEX_NAME} with dimension 384")
spec = ServerlessSpec(cloud="aws", region=PINECONE_ENV)

try:
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=384,  # HuggingFace all-MiniLM-L6-v2 dimension
        metric="cosine",
        spec=spec
    )
except Exception as e:
    if "ALREADY_EXISTS" in str(e):
        print("Index already exists with correct settings!")
    else:
        raise

print("Waiting for index to be ready...")
while not pc.describe_index(PINECONE_INDEX_NAME).status["ready"]:
    time.sleep(1)
    print(".", end="", flush=True)

print(f"\n✅ Index {PINECONE_INDEX_NAME} created successfully with dimension 384!")
print("You can now restart the backend and upload files.")
