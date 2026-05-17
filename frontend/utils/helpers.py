# =============================================================================
# helpers.py — Shared utility functions
# =============================================================================

import time
import uuid
import streamlit as st
from utils.constants import STATUS_COLORS


def generate_session_id() -> str:
    """Generate a unique session ID for a new chat conversation."""
    return str(uuid.uuid4())


def format_badge(label: str, color: str) -> str:
    """Return an HTML inline badge with the given label and background color."""
    return (
        f'<span style="background:{color};color:#fff;padding:2px 10px;'
        f'border-radius:12px;font-size:12px;font-weight:600;">{label}</span>'
    )


def status_badge(status: str) -> str:
    """Return a coloured HTML badge for a given status string."""
    color = STATUS_COLORS.get(status.lower(), STATUS_COLORS["unknown"])
    return format_badge(status.upper(), color)


def dot_indicator(status: str, label: str) -> str:
    """Return an HTML coloured dot + label pair for system health panels."""
    color = STATUS_COLORS.get(status.lower(), STATUS_COLORS["unknown"])
    return (
        f'<span style="display:inline-flex;align-items:center;gap:6px;">'
        f'<span style="width:10px;height:10px;border-radius:50%;'
        f'background:{color};display:inline-block;"></span>'
        f'<span style="font-weight:500;">{label}</span></span>'
    )


def render_html(html: str):
    """Shorthand for st.markdown with unsafe_allow_html."""
    st.markdown(html, unsafe_allow_html=True)


def elapsed_since(ts: float) -> str:
    """Return human-readable elapsed time string from a Unix timestamp."""
    secs = int(time.time() - ts)
    if secs < 60:
        return f"{secs}s ago"
    elif secs < 3600:
        return f"{secs // 60}m {secs % 60}s ago"
    else:
        return f"{secs // 3600}h {(secs % 3600) // 60}m ago"


def truncate(text: str, max_len: int = 120) -> str:
    """Truncate a string to max_len characters."""
    return text if len(text) <= max_len else text[:max_len] + "…"
