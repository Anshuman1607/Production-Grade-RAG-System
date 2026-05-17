# =============================================================================
# streaming.py — SSE parsing for the /chat streaming endpoint
#
# The backend sends newline-delimited SSE events in this format:
#
#   data: {"token": "<chunk>"}\n\n
#   data: {"token": "[DONE]"}\n\n      ← signals end of stream
#   data: {"error": "<msg>"}\n\n       ← backend exception
#   data: {"sources": [...]}\n\n       ← (future) retrieved chunks
#
# We expose a single generator parse_sse_stream() that yields tokens as
# plain strings. Streamlit callers use st.write_stream() or manual loops.
# =============================================================================

import json
from typing import Generator
import requests


def parse_sse_stream(response: requests.Response) -> Generator[str, None, None]:
    """
     Parse SSE stream from FastAPI EventSourceResponse.

    Yields:
        token strings one by one

    Raises:
        RuntimeError if backend sends error event
    """
    buffer = ""

    for line in response.iter_lines(decode_unicode=True):

        # Skip empty keep-alive lines
        if not line:
            continue

        # SSE payload lines begin with "data:"
        if line.startswith("data:"):

            data_str = line[len("data:"):].strip()

            try:
                payload = json.loads(data_str)

            except json.JSONDecodeError:
                continue

            # Handle backend error
            if "error" in payload:
                raise RuntimeError(payload["error"])

            token = payload.get("token", "")

            # Stream completed
            if token == "[DONE]":
                return

            # Yield streamed token
            if token:
                yield token

def collect_stream(response: requests.Response) -> tuple[str, list]:
    """
    Consume full stream and return final text.
    Useful for non-streaming UI usage.
    """
    full_response = ""

    for token in parse_sse_stream(response):
        full_response += token

    return full_response
