import logging
import sys
from app.core.config import settings

def setup_logging():
    """Configure structured logging for the application."""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # Basic configuration with string formatting (JSON formatting could be added via python-json-logger if needed)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )

    logger = logging.getLogger("rag_app")
    return logger

logger = setup_logging()
