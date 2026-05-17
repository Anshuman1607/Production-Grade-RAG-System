# =============================================================================
# pages/1_Upload.py — Document ingestion page
# =============================================================================

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import streamlit as st
from utils.session import init_session_state, add_ingestion_job
from utils.constants import APP_ICON, ACCEPTED_FILE_TYPES
from utils.helpers import status_badge, render_html, elapsed_since
from components.sidebar import render_sidebar
from services.api_client import ingest_file
from services.polling import poll_job_to_completion

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Upload — CodeRAG",
    page_icon="📤",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
render_sidebar()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
      #MainMenu, footer, header {visibility: hidden;}
      .upload-hero {
        background: linear-gradient(135deg,#1e1b4b,#0f172a);
        border: 1px solid #4f46e530;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
      }
      .job-row {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        justify-content: space-between;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="upload-hero">
      <h2 style="margin:0 0 6px;font-weight:800;">📤 Document Ingestion</h2>
      <p style="color:#9ca3af;margin:0;font-size:0.9rem;">
        Upload your codebase documentation. The system will chunk, embed,
        and index it into the vector store automatically.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Upload widget ─────────────────────────────────────────────────────────────
col_up, col_jobs = st.columns([3, 2], gap="large")

with col_up:
    st.markdown("#### Upload a File")
    uploaded = st.file_uploader(
        label="Drag & drop or click to browse",
        type=ACCEPTED_FILE_TYPES,
        help="Supported formats: PDF, TXT, Markdown",
        label_visibility="collapsed",
    )

    if uploaded:
        st.markdown(
            f"""
            <div style="background:#0f172a;border:1px solid #4f46e540;
                        border-radius:10px;padding:14px 18px;margin-top:8px;">
              <strong>📄 {uploaded.name}</strong><br>
              <span style="color:#9ca3af;font-size:0.8rem;">
                {uploaded.size / 1024:.1f} KB · {uploaded.type or 'unknown type'}
              </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("")

        if st.button("🚀 Start Ingestion", use_container_width=True, type="primary"):
            with st.spinner("Uploading file to backend…"):
                try:
                    result = ingest_file(uploaded.read(), uploaded.name)
                    job_id = result["job_id"]
                    add_ingestion_job(job_id, uploaded.name)
                    st.success(f"✅ Accepted — Job ID: `{job_id[:8]}…`")
                except Exception as e:
                    st.error(f"❌ Upload failed: {e}")
                    st.stop()

            # Inline status polling
            st.markdown("#### ⚙️ Ingestion Progress")
            status_ph   = st.empty()
            progress_ph = st.empty()
            poll_job_to_completion(job_id, status_ph, progress_ph)

with col_jobs:
    st.markdown("#### 📋 Ingestion History")
    jobs = st.session_state.get("ingestion_jobs", [])
    if not jobs:
        st.caption("No jobs yet. Upload a file to get started.")
    else:
        for job in reversed(jobs):
            badge_html = status_badge(job["status"])
            chunks_str = f" · {job['num_chunks']} chunks" if job.get("num_chunks") else ""
            render_html(
                f"""
                <div class="job-row">
                  <div>
                    <strong style="font-size:0.85rem;">📄 {job['filename']}</strong><br>
                    <span style="color:#6b7280;font-size:0.75rem;">
                      {elapsed_since(job['ts'])}{chunks_str}
                    </span>
                  </div>
                  <div>{badge_html}</div>
                </div>
                """
            )

        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.ingestion_jobs = []
            st.rerun()

# ── Tips ──────────────────────────────────────────────────────────────────────
st.divider()
with st.expander("💡 Tips for best results"):
    st.markdown(
        """
        - **README files** work best — they give the RAG system high-level context.
        - **Keep files under 5 MB** for fast processing.
        - **Markdown is preferred** over plain text because headings help chunking.
        - Upload multiple files one at a time — each gets its own job.
        - After ingestion, switch to the **Chat** page to query your documents.
        """
    )
