"""Real PS5 remote stream capture worker (Phase 3 pilot).

TODO(P3-1): Define `BaseStreamWorker` protocol shared with `MockConsoleWorker`.
TODO(P3-2): Implement 1–2 real PS5 stream capture enforcing resolution and FPS caps.
"""

from __future__ import annotations


class StreamWorker:
    """Captures and downscales live PS5 remote feeds for Monitor cards."""

    def connect(self, console_id: int, host_address: str) -> None:
        """Attach to a PS5 remote stream."""
        _ = (console_id, host_address)
        raise NotImplementedError("TODO(P3-2): Implement real PS5 stream worker.")
