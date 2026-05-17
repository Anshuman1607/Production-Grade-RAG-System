from app.models.response_models import ScoredChunk

def reciprocal_rank_fusion(
    dense_results: list[ScoredChunk],
    sparse_results: list[ScoredChunk],
    k: int = 60,
    top_k: int = 20
) -> list[ScoredChunk]:
    """
    Reciprocal Rank Fusion algorithm to merge dense and sparse results.
    """
    scores = {}
    
    # Process dense results
    for rank, chunk in enumerate(dense_results):
        scores[chunk.id] = scores.get(chunk.id, 0) + 1 / (k + rank + 1)
        
    # Process sparse results
    for rank, chunk in enumerate(sparse_results):
        scores[chunk.id] = scores.get(chunk.id, 0) + 1 / (k + rank + 1)
        
    # Sort by RRF score
    sorted_ids = sorted(scores, key=scores.get, reverse=True)
    
    # Map back to ScoredChunk objects
    all_chunks = {c.id: c for c in dense_results + sparse_results}
    
    # Return top_k unique chunks, updating their scores to the RRF score
    fused_results = []
    for chunk_id in sorted_ids[:top_k]:
        chunk = all_chunks[chunk_id]
        fused_results.append(
            ScoredChunk(id=chunk.id, text=chunk.text, score=scores[chunk_id])
        )
        
    return fused_results
