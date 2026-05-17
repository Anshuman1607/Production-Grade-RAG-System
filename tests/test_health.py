import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from fastapi.testclient import TestClient
from main import app
from unittest.mock import patch

client = TestClient(app)

@patch("app.api.health.redis_client")
@patch("app.api.health.qdrant_client")
def test_health_check_ok(mock_qdrant, mock_redis):
    # Mock successful connections
    mock_redis.ping.return_value = True
    mock_qdrant.get_collections.return_value = None
    
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "qdrant": "connected",
        "redis": "connected",
    }

@patch("app.api.health.redis_client")
@patch("app.api.health.qdrant_client")
def test_health_check_degraded(mock_qdrant, mock_redis):
    # Mock failed connections
    mock_redis.ping.side_effect = Exception("Connection refused")
    mock_qdrant.get_collections.side_effect = Exception("Timeout")
    
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "degraded",
        "qdrant": "disconnected",
        "redis": "disconnected",
    }
