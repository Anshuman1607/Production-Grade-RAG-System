# =============================================================================
# constants.py — Central configuration and constants for the frontend
# =============================================================================

# Backend base URL (override via environment variable for Docker deployments)
import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Polling configuration
POLL_INTERVAL_SECONDS = 2
POLL_MAX_RETRIES = 60  # max 2 minutes total

# Accepted file types for ingestion
ACCEPTED_FILE_TYPES = ["pdf", "txt", "md"]

# Chat config
MAX_HISTORY_MESSAGES = 100

# Status terminal states
TERMINAL_STATUSES = {"completed", "failed"}

# UI strings
APP_TITLE = "CodeRAG"
APP_SUBTITLE = "Enterprise Codebase Documentation Intelligence"
APP_ICON = "🧠"

# Status colours (used in st.markdown badges)
STATUS_COLORS = {
    "connected": "#22c55e",   # green
    "disconnected": "#ef4444", # red
    "ok": "#22c55e",
    "degraded": "#f59e0b",    # amber
    "unknown": "#6b7280",     # gray
    "pending": "#f59e0b",
    "completed": "#22c55e",
    "failed": "#ef4444",
    "processing": "#3b82f6",  # blue
}
