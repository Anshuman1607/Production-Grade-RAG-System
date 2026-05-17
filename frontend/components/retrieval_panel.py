# =============================================================================
# retrieval_panel.py — Display retrieved chunks / sources from RAG pipeline
# =============================================================================

import streamlit as st


def render_retrieval_panel(sources: list[dict]):
    """
    Render the source retrieval panel below the chat response.

    Each source dict may contain:
      page_content / text : str   — the chunk text
      score               : float — similarity / rerank score
      metadata            : dict  — {"source": filename, ...}
    """
    if not sources:
        st.caption("No context chunks were retrieved for this query.")
        return

    st.markdown(
        f"**📚 Retrieved Context** — {len(sources)} chunk(s)",
        help="These are the document chunks the RAG pipeline used to generate the answer.",
    )

    for i, src in enumerate(sources):
        # Support both key naming conventions from backend
        text  = src.get("page_content") or src.get("text", "")
        score = src.get("score")
        meta  = src.get("metadata", {})
        filename = meta.get("source", f"Chunk {i + 1}")

        score_str = f"  `score: {score:.4f}`" if score is not None else ""
        header = f"📄 **{filename}**{score_str}"

        with st.expander(header, expanded=(i == 0)):
            if text:
                st.code(text, language="markdown")
            else:
                st.caption("No text content available.")

            if meta:
                st.json(meta, expanded=False)
