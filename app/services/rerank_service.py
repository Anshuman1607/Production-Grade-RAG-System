from app.utils.reranker import reranker
from app.models.response_models import ScoredChunk
from app.core.config import settings
from app.core.logging import logger

class RerankService:
    def rerank_candidates(self, query: str, candidates: list[ScoredChunk]) -> list[ScoredChunk]:
        logger.info(f"Reranking {len(candidates)} candidates for query: {query}")
        top_chunks = reranker.rerank(query, candidates, top_k=settings.TOP_K_FINAL)
        logger.info(f"Selected top {len(top_chunks)} chunks after reranking.")
        return top_chunks

rerank_service = RerankService()
