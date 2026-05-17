from sentence_transformers import CrossEncoder
from app.models.response_models import ScoredChunk
from app.core.config import settings
from app.core.logging import logger

class Reranker:
    def __init__(self):
        try:
            logger.info(f"Loading CrossEncoder model: {settings.CROSS_ENCODER_MODEL}")
            self.model = CrossEncoder(settings.CROSS_ENCODER_MODEL)
            logger.info("CrossEncoder model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load CrossEncoder model: {e}")
            raise

    def rerank(self, query: str, chunks: list[ScoredChunk], top_k: int = 5) -> list[ScoredChunk]:
        """
        Rerank a list of ScoredChunks against a query using the CrossEncoder.
        """
        if not chunks:
            return []
            
        pairs = [(query, chunk.text) for chunk in chunks]
        scores = self.model.predict(pairs)
        
        # Zip scores with chunks and sort
        ranked_pairs = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)
        
        # Return top_k, updating the score
        top_chunks = []
        for score, chunk in ranked_pairs[:top_k]:
            top_chunks.append(ScoredChunk(id=chunk.id, text=chunk.text, score=float(score)))
            
        return top_chunks

# Create a singleton instance
reranker = Reranker()
