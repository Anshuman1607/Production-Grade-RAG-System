import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Find the project root (where .env is located)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
env_path = PROJECT_ROOT / ".env"

# Load the environment variables from the .env file
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    # API Keys (Loaded from .env)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Qdrant Database (Loaded from .env)
    QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_COLLECTION_NAME: str = "docs"
    
    # Redis (Loaded from .env)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Logging
    LOG_LEVEL: str = "INFO"

    # Cross Encoder Model
    CROSS_ENCODER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Embedding Model
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Retrieval parameters
    RRF_K: int = 60
    TOP_K_DENSE: int = 20
    TOP_K_SPARSE: int = 20
    TOP_K_FINAL: int = 5

    model_config = SettingsConfigDict(
        env_file=str(env_path), 
        env_file_encoding="utf-8", 
        extra="ignore"
    )

settings = Settings()
