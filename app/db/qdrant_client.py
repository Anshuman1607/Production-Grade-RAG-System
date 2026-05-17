from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct
from app.core.config import settings
from app.core.logging import logger

class QdrantManager:
    def __init__(self):
        try:
            self.client = QdrantClient(url=settings.QDRANT_URL)
            self.collection_name = settings.QDRANT_COLLECTION_NAME
            self._ensure_collection()
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant at {settings.QDRANT_URL}: {e}")
            raise

    def _ensure_collection(self):
        try:
            collections = [c.name for c in self.client.get_collections().collections]
            if self.collection_name not in collections:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
                )
                logger.info(f"Created Qdrant collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to ensure Qdrant collection: {e}")
            raise

    def upsert(self, points: list[PointStruct]):
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
        except Exception as e:
            logger.error(f"Failed to upsert points to Qdrant: {e}")
            raise

    def search(self, query_vector: list[float], limit: int = 20):
        try:
            return self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                with_payload=True
            )
        except Exception as e:
            logger.error(f"Failed to search in Qdrant: {e}")
            raise

    def get_collections(self):
        return self.client.get_collections()

qdrant_client = QdrantManager()
