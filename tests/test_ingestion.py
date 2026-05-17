import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ["OPENAI_API_KEY"] = "fake-key"

import pytest
from unittest.mock import patch, MagicMock

# Mock Qdrant and Redis before importing the pipeline
patch("qdrant_client.QdrantClient").start()
patch("redis.from_url").start()

from app.pipelines.ingestion_pipeline import run_ingestion

@patch("app.pipelines.ingestion_pipeline.embedding_service")
@patch("app.pipelines.ingestion_pipeline.qdrant_client")
def test_ingestion_pipeline(mock_qdrant, mock_embedding):
    # Mock embedding output
    mock_embedding.embed_documents.return_value = [[0.1, 0.2] for _ in range(2)]
    
    # Create dummy markdown file
    test_file = "test_doc.md"
    with open(test_file, "w") as f:
        f.write("# Title\n\nThis is a test document to chunk.")
        
    try:
        result = run_ingestion(test_file)
        assert result["num_chunks"] > 0
        mock_qdrant.upsert.assert_called_once()
    finally:
        os.remove(test_file)
