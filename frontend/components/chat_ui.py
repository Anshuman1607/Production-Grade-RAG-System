# =============================================================================
# chat_ui.py — Chat message rendering helpers
# =============================================================================

import streamlit as st


def render_message(role: str, content: str):
    """
    Render a single chat message using st.chat_message.
    role: "user" | "assistant"
    """
    avatar = "🧑‍💻" if role == "user" else "🧠"
    with st.chat_message(role, avatar=avatar):
        st.markdown(content)


def render_history(messages: list[dict]):
    """Render all messages in the conversation history."""
    for msg in messages:
        render_message(msg["role"], msg["content"])


def render_typing_indicator():
    """Return a placeholder that shows a typing animation."""
    with st.chat_message("assistant", avatar="🧠"):
        placeholder = st.empty()
        placeholder.markdown("▌")
    return placeholder


def render_empty_state():
    """Render the empty chat state with suggestions."""
    st.markdown(
        """
        <div style="
          display:flex;flex-direction:column;align-items:center;
          justify-content:center;padding:60px 20px;text-align:center;
          opacity:0.7;
        ">
          <div style="font-size:3rem;margin-bottom:12px;">🧠</div>
          <h3 style="margin:0 0 8px;font-weight:700;">Ask anything about your codebase</h3>
          <p style="color:#9ca3af;max-width:420px;font-size:0.9rem;line-height:1.6;">
            Upload your README, code files, or documentation using the 
            <strong>Upload</strong> page, then start asking questions here.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
