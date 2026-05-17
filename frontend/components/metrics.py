# =============================================================================
# metrics.py — Analytics metric cards component
# =============================================================================

import streamlit as st


def render_metric_row(metrics: list[dict]):
    """
    Render a row of metric cards.

    metrics: list of dicts with keys:
      label    : str
      value    : str | int | float
      delta    : str | None   (optional)
      help     : str | None   (optional)
    """
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            st.metric(
                label=m["label"],
                value=m["value"],
                delta=m.get("delta"),
                help=m.get("help"),
            )


def render_latency_chart(query_timings: list[dict]):
    """
    Render a line chart of per-query latencies.
    query_timings: list of {"query": str, "latency_ms": float, "timestamp": float}
    """
    if not query_timings:
        st.caption("No queries recorded yet.")
        return

    import pandas as pd

    df = pd.DataFrame(query_timings)
    df["query_short"] = df["query"].apply(lambda q: q[:30] + "…" if len(q) > 30 else q)
    df = df.rename(columns={"latency_ms": "Latency (ms)"})

    st.line_chart(df.set_index("query_short")[["Latency (ms)"]])


def render_job_table(ingestion_jobs: list[dict]):
    """Render ingestion job history as a styled dataframe."""
    if not ingestion_jobs:
        st.caption("No ingestion jobs recorded.")
        return

    import pandas as pd
    from utils.helpers import elapsed_since

    rows = []
    for j in reversed(ingestion_jobs):
        rows.append({
            "File": j["filename"],
            "Status": j["status"].upper(),
            "Chunks": j["num_chunks"] or "—",
            "When": elapsed_since(j["ts"]),
            "Job ID": j["job_id"][:8] + "…",
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
