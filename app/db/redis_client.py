import redis
from app.core.config import settings
from app.core.logging import logger

def get_redis_client(decode_responses: bool = True) -> redis.Redis:
    try:
        client = redis.from_url(settings.REDIS_URL, decode_responses=decode_responses)
        return client
    except Exception as e:
        logger.error(f"Failed to connect to Redis at {settings.REDIS_URL}: {e}")
        raise

redis_client = get_redis_client()
redis_client_bytes = get_redis_client(decode_responses=False)

