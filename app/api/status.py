from fastapi import APIRouter, HTTPException
from app.models.response_models import StatusResponse
from app.db.redis_client import redis_client

router = APIRouter()

@router.get("/status/{job_id}", response_model=StatusResponse)
def get_status(job_id: str):
    status = redis_client.get(f"job:{job_id}:status")
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
        
    num_chunks = redis_client.get(f"job:{job_id}:chunks")
    error = redis_client.get(f"job:{job_id}:error")
    
    return StatusResponse(
        job_id=job_id,
        status=status,
        num_chunks=int(num_chunks) if num_chunks else None,
        error=error
    )
