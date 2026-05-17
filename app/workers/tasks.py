from app.core.celery_app import celery_app
from app.pipelines.ingestion_pipeline import run_ingestion
from app.db.redis_client import redis_client
from app.core.logging import logger
import os

@celery_app.task(bind=True, max_retries=3)
def ingest_document_task(self, file_path: str, job_id: str):
    try:
        redis_client.set(f"job:{job_id}:status", "processing")
        logger.info(f"Task started: Ingesting document {file_path} (Job ID: {job_id})")
        
        result = run_ingestion(file_path)
        
        redis_client.set(f"job:{job_id}:status", "completed")
        redis_client.set(f"job:{job_id}:chunks", result["num_chunks"])
        logger.info(f"Task completed successfully (Job ID: {job_id})")
    except Exception as exc:
        logger.error(f"Task failed (Job ID: {job_id}): {exc}")
        redis_client.set(f"job:{job_id}:status", "failed")
        redis_client.set(f"job:{job_id}:error", str(exc))
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)
    finally:
        # Clean up temporary file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                logger.error(f"Failed to clean up temp file {file_path}: {e}")
