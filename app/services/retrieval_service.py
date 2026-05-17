from app.db.qdrant_client import qdrant_client
from app.services.embedding_service import embedding_service
from app.utils.bm25_utils import load_index
from app.utils.rrf import reciprocal_rank_fusion
from app.models.response_models import ScoredChunk
from app.core.config import settings
from app.core.logging import logger
import numpy as np

class RetrievalService:
    def dense_retrieve(self, query: str, top_k: int = 20) -> list[ScoredChunk]:
        try:
            query_vector = embedding_service.embed_text(query)
            results = qdrant_client.search(query_vector=query_vector, limit=top_k)
            
            return [
                ScoredChunk(id=str(r.id), text=r.payload["text"], score=r.score)
                for r in results
            ]
        except Exception as e:
            logger.error(f"Dense retrieval failed: {e}")
            return []

    def sparse_retrieve(self, query: str, top_k: int = 20) -> list[ScoredChunk]:
        try:
            index, corpus = load_index()
            if not index or not corpus:
                logger.warning("BM25 index not found. Sparse retrieval skipped.")
                return []
                
            tokens = query.lower().split()
            scores = index.get_scores(tokens)
            
            # Get top_k indices
            top_indices = np.argsort(scores)[-top_k:][::-1]
            
            return [
                ScoredChunk(id=str(i), text=corpus[i], score=float(scores[i]))
                for i in top_indices if scores[i] > 0
            ]
        except Exception as e:
            logger.error(f"Sparse retrieval failed: {e}")
            return []

    def hybrid_search(self, query: str) -> list[ScoredChunk]:
        logger.info(f"Running hybrid search for query: {query}")
        
        dense_results = self.dense_retrieve(query, top_k=settings.TOP_K_DENSE)
        sparse_results = self.sparse_retrieve(query, top_k=settings.TOP_K_SPARSE)
        
        logger.info(f"Retrieved {len(dense_results)} dense and {len(sparse_results)} sparse candidates.")
        
        fused = reciprocal_rank_fusion(
            dense_results, 
            sparse_results, 
            k=settings.RRF_K,
            top_k=settings.TOP_K_DENSE
        )
        
        logger.info(f"Fused into {len(fused)} candidates via RRF.")
        return fused

retrieval_service = RetrievalService()
