# =============================================================================
# polling.py — Poll /status/{job_id} until the job reaches a terminal state
# =============================================================================

import time
import streamlit as st
from services.api_client import get_status
from utils.constants import POLL_INTERVAL_SECONDS, POLL_MAX_RETRIES, TERMINAL_STATUSES
from utils.session import update_ingestion_job


def poll_job_to_completion(
    job_id: str,
    status_placeholder,
    progress_placeholder=None,
) -> dict:
    """
    Synchronously poll /status/{job_id} until it reaches a terminal state
    ("completed" or "failed"). Updates the provided Streamlit placeholders
    on each tick.

    Args:
        job_id:               The ingestion job to poll.
        status_placeholder:   An st.empty() to write status text into.
        progress_placeholder: Optional st.empty() for a progress bar.

    Returns:
        The final status dict from the API.
    """
    for attempt in range(POLL_MAX_RETRIES):
        try:
            data = get_status(job_id)
        except Exception as e:
            status_placeholder.error(f"⚠️ Status check failed: {e}")
            time.sleep(POLL_INTERVAL_SECONDS)
            continue

        status = data.get("status", "unknown")
        num_chunks = data.get("num_chunks")
        error = data.get("error")

        # Update tracked state
        update_ingestion_job(job_id, status=status, num_chunks=num_chunks, error=error)

        # Update UI
        if status == "processing":
            status_placeholder.info(f"⚙️  Processing… (attempt {attempt + 1})")
        elif status == "completed":
            chunks_str = f" — **{num_chunks} chunks** indexed" if num_chunks else ""
            status_placeholder.success(f"✅ Completed{chunks_str}")
        elif status == "failed":
            status_placeholder.error(f"❌ Failed: {error or 'Unknown error'}")
        else:
            status_placeholder.warning(f"🕐 Status: {status}")

        if progress_placeholder:
            # Rough pseudo-progress (we don't know total work)
            frac = min(0.95, (attempt + 1) / POLL_MAX_RETRIES)
            progress_placeholder.progress(frac)

        if status in TERMINAL_STATUSES:
            if progress_placeholder:
                progress_placeholder.progress(1.0)
            return data

        time.sleep(POLL_INTERVAL_SECONDS)

    # Timed out
    update_ingestion_job(job_id, status="timeout")
    status_placeholder.warning("⚠️ Polling timed out. Check System Status for details.")
    return {"job_id": job_id, "status": "timeout"}
