"""
Quick fix script to update .env file with new Pinecone index name
"""
import os

env_path = ".env"

if os.path.exists(env_path):
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Replace the old index name with new one
    content = content.replace(
        'PINECONE_INDEX_NAME=rbac-diagnosis-index',
        'PINECONE_INDEX_NAME=medical-diagnosis-hf'
    )
    
    with open(env_path, 'w') as f:
        f.write(content)
    
    print("✅ Updated .env file with new Pinecone index name: medical-diagnosis-hf")
    print("This will create a fresh index with correct dimensions (384 for HuggingFace)")
else:
    print("❌ .env file not found!")
