from app.utils.file_loader import load_file
from app.utils.chunker import chunk_text
from app.services.embedding_service import embedding_service
from app.db.qdrant_client import qdrant_client
from app.utils.bm25_utils import build_and_save_index, load_index
from app.core.logging import logger
from qdrant_client.http.models import PointStruct
import uuid
import hashlib
from pathlib import Path

def run_ingestion(file_path: str | Path):
    """
    Synchronous end-to-end ingestion pipeline: load -> chunk -> embed -> store
    """
    logger.info(f"Starting ingestion for file: {file_path}")
    
    # Calculate file hash to prevent duplicate ingestion
    file_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            file_hash.update(byte_block)
    file_hash_hex = file_hash.hexdigest()

    if qdrant_client.document_exists(file_hash_hex):
        logger.info(f"Document already exists in Qdrant (hash: {file_hash_hex}). Skipping ingestion.")
        return {"num_chunks": 0, "status": "skipped", "message": "Document already exists"}
    
    # 1. Load File
    text = load_file(file_path)
    
    # 2. Chunk
    chunks = chunk_text(text)
    if not chunks:
        logger.warning("No text chunks generated.")
        return {"num_chunks": 0}
        
    logger.info(f"Generated {len(chunks)} chunks.")

    # 3. Embed
    # Embedding might fail or rate limit, so in a production system we'd batch this
    vectors = embedding_service.embed_documents(chunks)

    # 4. Store in Qdrant
    points = []
    chunk_ids = []
    for chunk, vector in zip(chunks, vectors):
        chunk_id = str(uuid.uuid4())
        chunk_ids.append(chunk_id)
        points.append(
            PointStruct(
                id=chunk_id,
                vector=vector,
                payload={"text": chunk, "source": str(file_path), "file_hash": file_hash_hex}
            )
        )
    qdrant_client.upsert(points)
    logger.info("Upserted dense vectors into Qdrant.")

    # 5. Update BM25 Index
    # In a simple setup, we just rebuild the index with the new corpus.
    # We load the existing corpus, append the new chunks, and rebuild.
    _, existing_corpus = load_index()
    if existing_corpus is None:
        existing_corpus = []
        
    updated_corpus = existing_corpus + chunks
    build_and_save_index(updated_corpus)

    return {"num_chunks": len(chunks)}
