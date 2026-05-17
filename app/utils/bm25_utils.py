import pickle
from rank_bm25 import BM25Okapi
from app.db.redis_client import redis_client_bytes
from app.core.logging import logger

BM25_REDIS_KEY = "bm25_index_data"
CORPUS_REDIS_KEY = "bm25_corpus_data"

def build_and_save_index(chunks: list[str]) -> BM25Okapi:
    """
    Builds the BM25 index and serializes it to Redis.
    In a real system, you might save this to disk or use Qdrant Sparse Vectors.
    """
    tokenized = [chunk.lower().split() for chunk in chunks]
    index = BM25Okapi(tokenized)
    
    # Save to Redis
    try:
        redis_client_bytes.set(BM25_REDIS_KEY, pickle.dumps(index))
        redis_client_bytes.set(CORPUS_REDIS_KEY, pickle.dumps(chunks))
        logger.info(f"Saved BM25 index with {len(chunks)} chunks to Redis.")
    except Exception as e:
        logger.error(f"Failed to save BM25 index: {e}")
        
    return index

def load_index() -> tuple[BM25Okapi | None, list[str] | None]:
    """
    Loads the BM25 index and corpus from Redis.
    """
    try:
        index_data = redis_client_bytes.get(BM25_REDIS_KEY)
        corpus_data = redis_client_bytes.get(CORPUS_REDIS_KEY)
        
        if index_data and corpus_data:
            index = pickle.loads(index_data)
            corpus = pickle.loads(corpus_data)
            return index, corpus
        return None, None
    except Exception as e:
        logger.error(f"Failed to load BM25 index: {e}")
        return None, None
