# =============================================================================
# pages/2_Chat.py — Main chat interface with token-by-token streaming
#
# Architecture notes:
#   - st.chat_input() captures user queries.
#   - We POST to /chat with stream=True and iterate tokens from our SSE parser.
#   - st.write_stream() is NOT used because it buffers internally; instead we
#     manually call placeholder.markdown(buffer) inside the token loop so the
#     user sees each token land as it arrives.
#   - After streaming completes, the full response is committed to session state.
# =============================================================================

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import time
import streamlit as st
from utils.session import (
    init_session_state, add_message, reset_chat, record_query_timing
)
from utils.constants import APP_ICON
from components.sidebar import render_sidebar
from components.chat_ui import render_history, render_empty_state
from components.retrieval_panel import render_retrieval_panel
from services.api_client import stream_chat
from services.streaming import parse_sse_stream

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Chat — CodeRAG",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
render_sidebar()

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
      #MainMenu, footer, header {visibility: hidden;}

      /* Constrain chat column width for readability */
      .chat-col { max-width: 760px; }

      /* Subtle panel card */
      .panel-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 14px;
        padding: 18px;
      }

      /* Session ID pill */
      .session-pill {
        display: inline-block;
        background: #1e1b4b;
        border: 1px solid #4f46e550;
        color: #a5b4fc;
        font-size: 0.75rem;
        padding: 2px 10px;
        border-radius: 20px;
        font-family: monospace;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Layout: chat column + retrieval panel ─────────────────────────────────────
chat_col, panel_col = st.columns([3, 2], gap="large")

# ── Chat Column ───────────────────────────────────────────────────────────────
with chat_col:
    # Header
    header_l, header_r = st.columns([4, 1])
    with header_l:
        st.markdown("### 💬 Chat with your Codebase")
        st.markdown(
            f'<span class="session-pill">session: '
            f'{st.session_state.session_id[:8]}…</span>',
            unsafe_allow_html=True,
        )
    with header_r:
        if st.button("🔄 New Chat", use_container_width=True):
            reset_chat()
            st.rerun()

    st.markdown("")

    # Render conversation history
    messages = st.session_state.get("messages", [])
    if not messages:
        render_empty_state()
    else:
        render_history(messages)

    # ── Chat input ────────────────────────────────────────────────────────────
    user_input = st.chat_input("Ask anything about your codebase…")

    if user_input:
        # 1. Show user message immediately
        add_message("user", user_input)
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(user_input)

        # 2. Stream assistant response
        t_start = time.time()
        full_response = ""
        sources: list[dict] = []

        with st.chat_message("assistant", avatar="🧠"):
            placeholder = st.empty()

            try:
                response = stream_chat(st.session_state.session_id, user_input)

                for item in parse_sse_stream(response):
                    if isinstance(item, dict) and "__sources__" in item:
                        # Sources metadata arrived mid-stream
                        sources = item["__sources__"]
                        continue

                    # item is a token string
                    full_response += item
                    st.session_state.total_tokens_streamed += 1
                    # Update the placeholder after every token (live streaming)
                    placeholder.markdown(full_response + "▌")

                # Final render without cursor
                placeholder.markdown(full_response)

            except Exception as e:
                placeholder.error(f"❌ Streaming error: {e}")
                full_response = f"[Error: {e}]"

        # 3. Commit to history
        add_message("assistant", full_response)

        # 4. Record timing for analytics
        latency_ms = (time.time() - t_start) * 1000
        record_query_timing(user_input, latency_ms)

        # 5. Store retrieved sources for the panel
        if sources:
            st.session_state.last_sources = sources

        # Rerun so history is cleanly re-rendered from state
        st.rerun()

# ── Retrieval Panel Column ────────────────────────────────────────────────────
with panel_col:
    st.markdown("### 📚 Retrieval Context")
    st.markdown(
        '<div class="panel-card">',
        unsafe_allow_html=True,
    )

    tab_src, tab_info = st.tabs(["Retrieved Chunks", "Query Info"])

    with tab_src:
        sources = st.session_state.get("last_sources", [])
        render_retrieval_panel(sources)

    with tab_info:
        timings = st.session_state.get("query_timings", [])
        if timings:
            last = timings[-1]
            st.metric("Last Query Latency", f"{last['latency_ms']:.0f} ms")
            st.caption(f"Query: _{last['query'][:60]}…_" if len(last['query']) > 60 else f"Query: _{last['query']}_")
            st.metric("Total Queries", st.session_state.total_queries)
            st.metric("Tokens Streamed", st.session_state.total_tokens_streamed)
        else:
            st.caption("No queries yet.")

    st.markdown("</div>", unsafe_allow_html=True)
