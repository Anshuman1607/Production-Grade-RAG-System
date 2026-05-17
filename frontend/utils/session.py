# =============================================================================
# session.py — Centralised st.session_state management
# =============================================================================

import time
import streamlit as st
from utils.helpers import generate_session_id


def init_session_state():
    """
    Initialise all session_state keys with safe defaults.
    Call this at the top of every page so state is always present.
    """

    # ── Chat ─────────────────────────────────────────────────────────────────
    if "session_id" not in st.session_state:
        st.session_state.session_id = generate_session_id()

    # List of dicts: {"role": "user"|"assistant", "content": str}
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Retrieved chunks from the last query (list of dicts)
    if "last_sources" not in st.session_state:
        st.session_state.last_sources = []

    # Query timing data for analytics
    if "query_timings" not in st.session_state:
        # List of dicts: {"query": str, "latency_ms": float, "timestamp": float}
        st.session_state.query_timings = []

    # ── Upload / Ingestion ────────────────────────────────────────────────────
    # List of dicts: {"job_id": str, "filename": str, "status": str,
    #                 "num_chunks": int|None, "error": str|None, "ts": float}
    if "ingestion_jobs" not in st.session_state:
        st.session_state.ingestion_jobs = []

    # ── Analytics accumulators ────────────────────────────────────────────────
    if "total_queries" not in st.session_state:
        st.session_state.total_queries = 0

    if "total_tokens_streamed" not in st.session_state:
        st.session_state.total_tokens_streamed = 0


def reset_chat():
    """Start a brand-new conversation (new session_id, clear history)."""
    st.session_state.session_id = generate_session_id()
    st.session_state.messages = []
    st.session_state.last_sources = []


def add_message(role: str, content: str):
    """Append a message to the current conversation history."""
    st.session_state.messages.append({"role": role, "content": content})


def record_query_timing(query: str, latency_ms: float):
    """Store timing info for the analytics dashboard."""
    st.session_state.query_timings.append({
        "query": query,
        "latency_ms": latency_ms,
        "timestamp": time.time(),
    })
    st.session_state.total_queries += 1


def add_ingestion_job(job_id: str, filename: str):
    """Track a newly submitted ingestion job."""
    st.session_state.ingestion_jobs.append({
        "job_id": job_id,
        "filename": filename,
        "status": "pending",
        "num_chunks": None,
        "error": None,
        "ts": time.time(),
    })


def update_ingestion_job(job_id: str, **kwargs):
    """Patch fields on an existing tracked job by job_id."""
    for job in st.session_state.ingestion_jobs:
        if job["job_id"] == job_id:
            job.update(kwargs)
            break
