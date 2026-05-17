# =============================================================================
# pages/4_System_Status.py — Live health dashboard for all backend services
# =============================================================================

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import time
import streamlit as st
from utils.session import init_session_state
from utils.helpers import render_html, dot_indicator
from components.sidebar import render_sidebar
from services.api_client import get_health

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="System Status — CodeRAG",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
render_sidebar()

st.markdown(
    """
    <style>
      #MainMenu, footer, header {visibility: hidden;}
      .status-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 14px;
        padding: 24px;
        text-align: center;
      }
      .status-name {
        font-weight: 700;
        font-size: 1rem;
        margin: 10px 0 4px;
      }
      .status-sub {
        color: #6b7280;
        font-size: 0.8rem;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
hdr_l, hdr_r = st.columns([5, 1])
with hdr_l:
    st.markdown("## 🖥️ System Status")
    st.caption("Live health check for all services in the CodeRAG stack.")
with hdr_r:
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()

st.divider()

# ── Fetch health once ─────────────────────────────────────────────────────────
with st.spinner("Checking backend health…"):
    health = get_health()

overall = health.get("status", "unknown")
redis   = health.get("redis",  "unknown")
qdrant  = health.get("qdrant", "unknown")
api_up  = overall != "unreachable"

# ── Status cards grid ─────────────────────────────────────────────────────────
def _card(col, icon: str, name: str, status: str, subtitle: str):
    from utils.constants import STATUS_COLORS
    color = STATUS_COLORS.get(status.lower(), STATUS_COLORS["unknown"])
    with col:
        st.markdown(
            f"""
            <div class="status-card">
              <div style="font-size:2.2rem;">{icon}</div>
              <div class="status-name">{name}</div>
              <div style="margin:8px 0;">
                <span style="background:{color};color:#fff;padding:3px 14px;
                  border-radius:20px;font-size:0.8rem;font-weight:700;">
                  {status.upper()}
                </span>
              </div>
              <div class="status-sub">{subtitle}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

c1, c2, c3, c4, c5 = st.columns(5, gap="medium")

_card(c1, "🚀", "FastAPI",
      "ok" if api_up else "unreachable",
      "REST + SSE backend")

_card(c2, "🟥", "Redis",
      redis,
      "Job queue & caching")

_card(c3, "🗄️", "Qdrant",
      qdrant,
      "Vector store")

# Celery: we infer status — if Redis is connected the broker is reachable
celery_status = "ok" if redis == "connected" else "degraded"
_card(c4, "⚙️", "Celery Worker",
      celery_status,
      "Background ingestion")

# OpenAI: no dedicated endpoint — mark as assumed ok when API is reachable
_card(c5, "✨", "OpenAI API",
      "ok" if api_up else "unknown",
      "LLM & embeddings")

st.markdown("<br>", unsafe_allow_html=True)

# ── Raw health JSON ───────────────────────────────────────────────────────────
with st.expander("🔍 Raw /health response"):
    st.json(health)

st.divider()

# ── Troubleshooting guide ─────────────────────────────────────────────────────
st.markdown("### 🛠️ Troubleshooting")

with st.expander("FastAPI is unreachable"):
    st.markdown(
        """
        1. Ensure the backend is running: `uvicorn main:app --reload`  
           or via Docker: `docker-compose up api`
        2. Check that `API_BASE_URL` in `utils/constants.py` matches the
           host/port where your FastAPI is listening (default `http://localhost:8000`).
        3. Verify no firewall is blocking port 8000.
        """
    )

with st.expander("Redis is disconnected"):
    st.markdown(
        """
        1. Start Redis locally: `redis-server`  
           or via Docker: `docker-compose up redis`
        2. Check your `.env` — `REDIS_URL` should be `redis://localhost:6379/0`.
        """
    )

with st.expander("Qdrant is disconnected"):
    st.markdown(
        """
        1. Start Qdrant: `docker run -p 6333:6333 qdrant/qdrant`  
           or via Docker Compose: `docker-compose up qdrant`
        2. The API connects to `http://localhost:6333` by default.
        """
    )

with st.expander("Celery Worker is not processing jobs"):
    st.markdown(
        """
        1. Start the worker: `celery -A app.workers.celery_app worker --loglevel=info`  
           or via Docker: `docker-compose up worker`
        2. Redis must be running (the worker uses it as a broker).
        3. Check worker logs for import errors.
        """
    )

# ── Last checked timestamp ────────────────────────────────────────────────────
st.caption(f"Last checked: {time.strftime('%H:%M:%S')}")
