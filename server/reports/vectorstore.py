import os
import time
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from tqdm.auto import tqdm
from pinecone import Pinecone, ServerlessSpec
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from ..config.db import reports_collection
from typing import List
from fastapi import UploadFile

load_dotenv()

# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # No longer needed
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV", "us-east-1")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "rbac-diagnosis-index")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploaded_reports")

# os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY  # No longer needed
os.makedirs(UPLOAD_DIR, exist_ok=True)

# initialize pinecone
try:
    pc=Pinecone(api_key=PINECONE_API_KEY)
    spec=ServerlessSpec(cloud="aws",region=PINECONE_ENV)
    existing_indexes=[i["name"] for i in pc.list_indexes()]

    if PINECONE_INDEX_NAME not in existing_indexes:
        pc.create_index(name=PINECONE_INDEX_NAME,dimension=384,metric="cosine",spec=spec)
        while not pc.describe_index(PINECONE_INDEX_NAME).status["ready"]:
            time.sleep(1)

    index=pc.Index(PINECONE_INDEX_NAME)
    print(f"Pinecone initialized successfully with index: {PINECONE_INDEX_NAME}")
except Exception as e:
    print(f"WARNING: Pinecone initialization failed: {e}")
    print("The application will start but file uploads will fail.")
    index = None


async def load_vectorstore(uploaded_files:List[UploadFile],uploaded:str,doc_id:str):
    """
        Save files, chunk texts, embed texts, upsert in Pinecone and write metadata to Mongo
    """

    # Use FREE HuggingFace embeddings instead of Google
    embed_model=HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    all_documents = []
    filenames = []
    
    # Save and load all files
    for file in uploaded_files:
        filename=Path(file.filename).name
        filenames.append(filename)
        save_path=Path(UPLOAD_DIR)/ f"{doc_id}_{filename}"
        content=await file.read()
        with open(save_path,"wb") as f:
            f.write(content)
        
        # load pdf pages for this file
        loader=PyPDFLoader(str(save_path))
        documents=loader.load()
        all_documents.extend(documents)
    
    # Split all documents
    splitter=RecursiveCharacterTextSplitter(chunk_size=500,chunk_overlap=100)
    chunks= splitter.split_documents(all_documents)

    texts=[chunk.page_content for chunk in chunks]
    ids=[f"{doc_id}-{i}" for i in range(len(chunks))]
    metadatas=[
            {
                "source": chunk.metadata.get("source", "unknown"),
                "doc_id": doc_id,
                "uploader": uploaded,
                "page": chunk.metadata.get("page", None),
                "text": chunk.page_content[:2000]  # store snippet in metadata (avoid huge fields)
            }
            for chunk in chunks
    ]

    # get embeddings in thread
    embeddings=await asyncio.to_thread(embed_model.embed_documents,texts)
    # upsert - run in thread to avoid blocking
    def upsert():
        index.upsert(vectors=list(zip(ids,embeddings,metadatas)))


    await asyncio.to_thread(upsert)

    # save report  metadata in mongo 
    reports_collection.insert_one({
                "doc_id": doc_id,
                "filenames": filenames,
                "uploader": uploaded,
                "num_chunks":len(chunks),
                "uploaded_at":time.time()
                
    })