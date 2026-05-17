# =============================================================================
# pages/3_Analytics.py — Pipeline observability dashboard
# =============================================================================

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
from utils.session import init_session_state
from components.sidebar import render_sidebar
from components.metrics import render_metric_row, render_latency_chart, render_job_table
from services.api_client import get_health

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Analytics — CodeRAG",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
render_sidebar()

st.markdown(
    """
    <style>
      #MainMenu, footer, header {visibility: hidden;}
      .section-card {
        background:#111827;border:1px solid #1f2937;
        border-radius:14px;padding:22px;margin-bottom:20px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown("## 📊 Analytics Dashboard")
st.caption("Real-time observability for your RAG pipeline — all data is local to this browser session.")

st.divider()

# ── Top-level metrics ─────────────────────────────────────────────────────────
total_queries  = st.session_state.get("total_queries", 0)
total_tokens   = st.session_state.get("total_tokens_streamed", 0)
num_jobs       = len(st.session_state.get("ingestion_jobs", []))
total_chunks   = sum(
    j.get("num_chunks") or 0
    for j in st.session_state.get("ingestion_jobs", [])
)

# Average latency
timings = st.session_state.get("query_timings", [])
avg_latency = (
    sum(t["latency_ms"] for t in timings) / len(timings) if timings else 0
)

render_metric_row([
    {"label": "Queries This Session", "value": total_queries,
     "help": "Total number of chat queries sent since page load."},
    {"label": "Tokens Streamed",      "value": f"{total_tokens:,}",
     "help": "Approximate tokens received from the streaming endpoint."},
    {"label": "Documents Ingested",   "value": num_jobs,
     "help": "Number of ingestion jobs submitted this session."},
    {"label": "Chunks Indexed",       "value": f"{total_chunks:,}",
     "help": "Total document chunks indexed across all ingestion jobs."},
    {"label": "Avg Query Latency",    "value": f"{avg_latency:.0f} ms",
     "help": "Average end-to-end latency including retrieval + generation."},
])

st.markdown("<br>", unsafe_allow_html=True)

# ── Latency chart ─────────────────────────────────────────────────────────────
st.markdown("### ⏱️ Query Latency Over Time")
render_latency_chart(timings)

st.divider()

# ── Per-query detail table ────────────────────────────────────────────────────
st.markdown("### 🗂️ Query Log")
if timings:
    import time as _time

    rows = []
    for i, t in enumerate(reversed(timings), 1):
        rows.append({
            "#": i,
            "Query": t["query"][:80] + ("…" if len(t["query"]) > 80 else ""),
            "Latency (ms)": f"{t['latency_ms']:.0f}",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.caption("No queries yet. Head to the Chat page and ask a question.")

st.divider()

# ── Ingestion job history ─────────────────────────────────────────────────────
st.markdown("### 📥 Ingestion Job History")
render_job_table(st.session_state.get("ingestion_jobs", []))

st.divider()

# ── Backend info (from /health) ────────────────────────────────────────────────
st.markdown("### 🔌 Backend Snapshot")
with st.spinner("Fetching backend health…"):
    health = get_health()

c1, c2, c3 = st.columns(3)
c1.metric("API Status",    health.get("status", "unknown").upper())
c2.metric("Redis",         health.get("redis",  "unknown"))
c3.metric("Qdrant",        health.get("qdrant", "unknown"))
