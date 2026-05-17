import json
from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse
from app.models.request_models import ChatRequest
from app.pipelines.query_pipeline import query_pipeline
from app.core.logging import logger

router = APIRouter()

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Stream a response to a chat query using Server-Sent Events (SSE).
    """
    logger.info(f"Received chat request for session: {request.session_id}")
    
    async def event_generator():
        try:
            async for token in query_pipeline.astream_query(request.session_id, request.query):
                # Yield each token in SSE format
                yield {
                    "data": json.dumps({"token": token})
                }
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield {
                "data": json.dumps({"error": str(e)})
            }
        finally:
            yield {
                "data": json.dumps({"token": "[DONE]"})
            }

    return EventSourceResponse(event_generator())
