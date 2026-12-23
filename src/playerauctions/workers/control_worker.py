"""Batch orchestration and per-console control worker (Staggered Start / Stop).

TODO(P1-5): Implement cancellable staggered start queue respecting `start_delay_sec`
and `max_concurrent_logins`, persisting `batch_runs` & `batch_run_items`.
TODO(P3-3): Integrate real PS5 login/control automation and window visibility toggling.
"""

from __future__ import annotations

from collections.abc import Sequence


class ControlWorker:
    """Executes single-console and staggered batch start/pause/stop operations."""

    def start_staggered(self, console_ids: Sequence[int], delay_sec: int) -> None:
        """Queue ticked consoles for staggered startup."""
        _ = (console_ids, delay_sec)
        raise NotImplementedError("TODO(P1-5): Implement staggered start queue.")

    def stop_consoles(self, console_ids: Sequence[int]) -> None:
        """Cancel pending launches and stop active consoles."""
        _ = console_ids
        raise NotImplementedError("TODO(P1-5): Implement batch stop & cancellation.")
