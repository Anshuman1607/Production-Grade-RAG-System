from fastapi import APIRouter, UploadFile, File
from app.models.response_models import IngestResponse
from app.services.ingestion_service import ingestion_service

router = APIRouter()

@router.post("/ingest", response_model=IngestResponse, status_code=202)
async def ingest_file(file: UploadFile = File(...)):
    # Delegate to the business logic layer
    job_id = ingestion_service.handle_upload(file)
    
    return IngestResponse(
        job_id=job_id,
        status="pending",
        message="File accepted. Processing started."
    )
