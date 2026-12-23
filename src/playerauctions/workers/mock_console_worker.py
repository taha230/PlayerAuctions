"""32-console mock worker used during Phases 0–2 before real PS5 integration.

TODO(P0-6): Emit simulated console state transitions and policy-capped thumbnails (1–5 FPS).
TODO(P2-4): Simulate disconnects/high-latency events to verify retry and active-hour policies.
"""

from __future__ import annotations


class MockConsoleWorker:
    """Simulates up to 32 PS5 consoles without requiring physical hardware."""

    def __init__(self, console_count: int = 32) -> None:
        self.console_count = console_count
        self._running = False

    def start(self) -> None:
        """Start the background mock simulation loop."""
        # TODO(P0-6): Spawn non-blocking worker thread/timer.
        self._running = True

    def stop(self) -> None:
        """Stop the mock simulation loop cleanly."""
        self._running = False

    @property
    def is_running(self) -> bool:
        """Return whether the mock worker is currently active."""
        return self._running
