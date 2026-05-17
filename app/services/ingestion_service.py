import uuid
import os
import shutil
from fastapi import UploadFile
from app.workers.tasks import ingest_document_task
from app.db.redis_client import redis_client

TEMP_DIR = "temp_uploads"
os.makedirs(TEMP_DIR, exist_ok=True)

class IngestionService:
    def handle_upload(self, file: UploadFile) -> str:
        """
        Orchestrates ingestion: saves file to temp storage, creates job record in Redis,
        and dispatches Celery task. Returns the job_id.
        """
        job_id = str(uuid.uuid4())
        
        # Save file to temp storage
        temp_file_path = os.path.join(TEMP_DIR, f"{job_id}_{file.filename}")
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Create job record in Redis
        redis_client.set(f"job:{job_id}:status", "pending")
        
        # Dispatch Celery task
        ingest_document_task.delay(temp_file_path, job_id)
        
        return job_id

ingestion_service = IngestionService()
