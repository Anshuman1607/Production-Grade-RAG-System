# =============================================================================
# app.py — Landing page / Home
# Run with: streamlit run app.py
# =============================================================================

import sys, pathlib
# Make sure sibling packages (services/, utils/, components/) are importable
sys.path.insert(0, str(pathlib.Path(__file__).parent))

import streamlit as st
from utils.session import init_session_state
from utils.constants import APP_TITLE, APP_ICON, APP_SUBTITLE
from components.sidebar import render_sidebar

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=f"{APP_TITLE} — Home",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
render_sidebar()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
      /* Hide Streamlit default header & footer */
      #MainMenu, footer, header {visibility: hidden;}

      /* Hero gradient text */
      .hero-title {
        font-size: clamp(2rem, 5vw, 3.5rem);
        font-weight: 900;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.15;
        margin-bottom: 0.5rem;
      }
      .hero-sub {
        font-size: 1.1rem;
        color: #9ca3af;
        max-width: 580px;
      }
      .feature-card {
        background: linear-gradient(145deg, #1e1b4b22, #1e1b4b44);
        border: 1px solid #4f46e520;
        border-radius: 14px;
        padding: 22px;
        height: 100%;
        transition: border-color 0.2s;
      }
      .feature-card:hover { border-color: #6366f160; }
      .arch-step {
        background: #111827;
        border-left: 3px solid #6366f1;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 8px;
        font-size: 0.9rem;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Hero ──────────────────────────────────────────────────────────────────────
col_hero, col_img = st.columns([3, 2], gap="large")

with col_hero:
    st.markdown(
        f"""
        <div class="hero-title">{APP_TITLE}</div>
        <div class="hero-title" style="font-size:clamp(1.2rem,3vw,2rem);
             -webkit-text-fill-color:#c4b5fd;">
          {APP_SUBTITLE}
        </div>
        <p class="hero-sub">
          A production-grade Retrieval-Augmented Generation platform for your
          codebase. Upload docs, chat with your code, and get transparent,
          source-grounded answers — streamed token by token.
        </p>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("")
    c1, c2, c3 = st.columns(3)
    c1.page_link("pages/1_Upload.py", label="📤 Upload Docs")
    c2.page_link("pages/2_Chat.py",   label="💬 Start Chatting")
    c3.page_link("pages/4_System_Status.py", label="🖥️ System Status")

with col_img:
    st.markdown(
        """
        <div style="
          background:linear-gradient(135deg,#1e1b4b,#0f172a);
          border:1px solid #4f46e540;border-radius:18px;
          padding:30px;text-align:center;font-size:5rem;
          box-shadow:0 20px 60px #6366f120;
        ">
          🧠<br>
          <span style="font-size:0.9rem;color:#818cf8;font-weight:600;">
            Hybrid RAG · Cross-Encoder · Streaming
          </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ── Feature Cards ─────────────────────────────────────────────────────────────
st.markdown("### ⚡ Platform Features")
f1, f2, f3, f4 = st.columns(4, gap="medium")

features = [
    ("🔍", "Hybrid Retrieval",
     "Dense embeddings + BM25 sparse search fused for maximum recall."),
    ("🏆", "Cross-Encoder Reranking",
     "Sentence-Transformers reranker re-scores chunks for precision."),
    ("🌊", "Token Streaming",
     "Responses stream token-by-token via SSE — no waiting."),
    ("📊", "Full Observability",
     "Every retrieval, rerank score, and timing is surfaced in the UI."),
]
for col, (icon, title, desc) in zip([f1, f2, f3, f4], features):
    with col:
        st.markdown(
            f"""<div class="feature-card">
              <div style="font-size:2rem;margin-bottom:8px;">{icon}</div>
              <div style="font-weight:700;margin-bottom:6px;">{title}</div>
              <div style="color:#9ca3af;font-size:0.85rem;line-height:1.5;">{desc}</div>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── Architecture Overview ─────────────────────────────────────────────────────
st.markdown("### 🏗️ System Architecture")
arch_col, detail_col = st.columns([1, 2], gap="large")

with arch_col:
    steps = [
        ("📄", "Document Upload", "PDF / TXT / MD via FastAPI"),
        ("⚙️", "Celery Worker",   "Background chunking & embedding"),
        ("🗄️", "Qdrant",         "Vector store with dense index"),
        ("🔎", "Hybrid Search",   "Dense + BM25 fusion retrieval"),
        ("🏅", "Reranking",       "Cross-Encoder re-scores results"),
        ("✨", "LLM Generation",  "OpenAI streams the final answer"),
    ]
    for icon, title, sub in steps:
        st.markdown(
            f"""<div class="arch-step">
              <strong>{icon} {title}</strong><br>
              <span style="color:#9ca3af;font-size:0.8rem;">{sub}</span>
            </div>""",
            unsafe_allow_html=True,
        )

with detail_col:
    st.markdown(
        """
        ```
        User Query
            │
            ▼
        ┌─────────────────────────────────────────┐
        │            FastAPI  /chat               │
        │  1. Embed query  (OpenAI text-embedding)│
        │  2. Dense search  (Qdrant top-K)        │
        │  3. BM25 search   (rank-bm25)           │
        │  4. Reciprocal Rank Fusion              │
        │  5. Cross-Encoder rerank (top-N)        │
        │  6. Build prompt with context           │
        │  7. Stream GPT response via SSE         │
        └─────────────────────────────────────────┘
            │
            ▼
        Streamlit frontend receives tokens
        and renders them progressively
        ```
        """
    )

st.divider()

# ── Quick Stats from session ──────────────────────────────────────────────────
st.markdown("### 📈 Session Activity")
s1, s2, s3, s4 = st.columns(4)
s1.metric("Queries This Session",  st.session_state.get("total_queries", 0))
s2.metric("Messages in History",   len(st.session_state.get("messages", [])))
s3.metric("Ingestion Jobs",        len(st.session_state.get("ingestion_jobs", [])))
s4.metric("Tokens Streamed",       st.session_state.get("total_tokens_streamed", 0))
