from fastapi import APIRouter
from app.db.redis_client import redis_client
from app.db.qdrant_client import qdrant_client
from app.core.logging import logger

router = APIRouter()

@router.get("/health")
def health_check():
    health_status = {
        "status": "ok",
        "qdrant": "disconnected",
        "redis": "disconnected",
    }
    
    # Check Redis
    try:
        if redis_client.ping():
            health_status["redis"] = "connected"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        health_status["status"] = "degraded"

    # Check Qdrant
    try:
        collections = qdrant_client.get_collections()
        health_status["qdrant"] = "connected"
    except Exception as e:
        logger.error(f"Qdrant health check failed: {e}")
        health_status["status"] = "degraded"

    # TODO: Add Celery health check in the future once tasks are imported

    return health_status
