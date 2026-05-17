# =============================================================================
# sidebar.py — Shared sidebar rendered on every page
# =============================================================================

import streamlit as st
from services.api_client import get_health
from utils.helpers import dot_indicator, render_html
from utils.constants import APP_TITLE, APP_ICON


def render_sidebar():
    """
    Render the persistent left sidebar with:
    - App branding
    - Navigation links
    - Live backend health summary
    """
    with st.sidebar:
        # ── Branding ─────────────────────────────────────────────────────────
        st.markdown(
            f"""
            <div style="text-align:center;padding:16px 0 8px;">
              <div style="font-size:2.4rem;">{APP_ICON}</div>
              <div style="font-size:1.3rem;font-weight:800;
                          background:linear-gradient(135deg,#6366f1,#8b5cf6);
                          -webkit-background-clip:text;
                          -webkit-text-fill-color:transparent;">
                {APP_TITLE}
              </div>
              <div style="font-size:0.7rem;color:#9ca3af;margin-top:2px;">
                RAG Intelligence Platform
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # ── Navigation ────────────────────────────────────────────────────────
        st.markdown("**Navigation**")
        st.page_link("app.py",          label="🏠 Home",          )
        st.page_link("pages/1_Upload.py",        label="📤 Upload Documents")
        st.page_link("pages/2_Chat.py",          label="💬 Chat")
        st.page_link("pages/3_Analytics.py",     label="📊 Analytics")
        st.page_link("pages/4_System_Status.py", label="🖥️ System Status")

        st.divider()

        # ── Live health summary ───────────────────────────────────────────────
        st.markdown("**Backend Health**")
        try:
            health = get_health()
            overall = health.get("status", "unknown")
            redis   = health.get("redis",  "unknown")
            qdrant  = health.get("qdrant", "unknown")

            render_html(dot_indicator(overall, f"API — {overall.upper()}"))
            render_html(dot_indicator(redis,   f"Redis — {redis}"))
            render_html(dot_indicator(qdrant,  f"Qdrant — {qdrant}"))
        except Exception:
            render_html(dot_indicator("disconnected", "Backend unreachable"))

        st.divider()

        # ── Session info ──────────────────────────────────────────────────────
        if "session_id" in st.session_state:
            st.caption(f"Session: `{st.session_state.session_id[:8]}…`")
