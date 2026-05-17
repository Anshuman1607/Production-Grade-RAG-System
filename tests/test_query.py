import os
import sys
import pytest
import asyncio
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ["OPENAI_API_KEY"] = "fake-key"

from unittest.mock import patch, MagicMock

# Mock Qdrant and Redis before importing the pipeline
patch("qdrant_client.QdrantClient").start()
patch("redis.from_url").start()

from app.pipelines.query_pipeline import query_pipeline

@pytest.mark.asyncio
@patch("app.pipelines.query_pipeline.retrieval_service")
@patch("app.pipelines.query_pipeline.rerank_service")
@patch("app.pipelines.query_pipeline.llm_service")
async def test_query_pipeline_streaming(mock_llm, mock_rerank, mock_retrieval):
    from app.models.response_models import ScoredChunk
    
    # Mock retrieval and rerank
    dummy_chunk = ScoredChunk(id="1", text="Dummy content", score=0.9)
    mock_retrieval.hybrid_search.return_value = [dummy_chunk]
    mock_rerank.rerank_candidates.return_value = [dummy_chunk]
    
    # Mock LLM stream
    async def fake_stream(*args, **kwargs):
        yield "Hello "
        yield "World"
        
    mock_llm.astream_answer.side_effect = fake_stream
    
    tokens = []
    async for token in query_pipeline.astream_query("test_session", "Hello?"):
        tokens.append(token)
        
    assert tokens == ["Hello ", "World"]
