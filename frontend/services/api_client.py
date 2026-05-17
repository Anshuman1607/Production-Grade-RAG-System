# =============================================================================
# api_client.py — Thin wrapper around all backend HTTP calls
# =============================================================================

import requests
from utils.constants import API_BASE_URL


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _url(path: str) -> str:
    return f"{API_BASE_URL}{path}"


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

def get_health() -> dict:
    """
    GET /health
    Returns: {"status": "ok"|"degraded", "redis": "connected"|"disconnected",
              "qdrant": "connected"|"disconnected"}
    """
    try:
        r = requests.get(_url("/health"), timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"status": "unreachable", "error": str(e)}


# ---------------------------------------------------------------------------
# Ingest
# ---------------------------------------------------------------------------

def ingest_file(file_bytes: bytes, filename: str) -> dict:
    """
    POST /ingest  (multipart/form-data)
    Returns: {"job_id": str, "status": str, "message": str}
    """
    files = {"file": (filename, file_bytes)}
    r = requests.post(_url("/ingest"), files=files, timeout=30)
    r.raise_for_status()
    return r.json()


# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------

def get_status(job_id: str) -> dict:
    """
    GET /status/{job_id}
    Returns: {"job_id": str, "status": str, "num_chunks": int|None,
              "error": str|None}
    """
    r = requests.get(_url(f"/status/{job_id}"), timeout=10)
    r.raise_for_status()
    return r.json()


# ---------------------------------------------------------------------------
# Chat (streaming)
# The /chat endpoint returns Server-Sent Events. We use requests with
# stream=True and yield decoded lines. The actual SSE parsing lives in
# services/streaming.py — this module just owns the HTTP transport.
# ---------------------------------------------------------------------------

def stream_chat(session_id: str, query: str):
    """
    POST /chat  — returns a raw streaming requests.Response.
    Callers must iterate over response.iter_lines() themselves.
    Use services/streaming.py's parse_sse_stream() for that.
    """
    payload = {"session_id": session_id, "query": query}
    headers = {"Accept": "text/event-stream", "Content-Type": "application/json"}
    response = requests.post(
        _url("/chat"),
        json=payload,
        headers=headers,
        stream=True,
        timeout=120,
    )
    response.raise_for_status()
    return response
