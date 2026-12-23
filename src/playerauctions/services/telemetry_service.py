"""Host and per-console telemetry aggregation service.

TODO(P2-3): Collect host CPU/RAM (`psutil`), network throughput, and 5-second batched
upserts into PostgreSQL `console_telemetry_latest`.
"""

from __future__ import annotations

from playerauctions.domain.models import ConsoleTelemetrySnapshot


class TelemetryService:
    """Aggregates live health metrics for the Status tab."""

    def get_latest_snapshots(self) -> list[ConsoleTelemetrySnapshot]:
        """Return the latest telemetry snapshot for each console."""
        raise NotImplementedError("TODO(P2-3): Implement telemetry aggregation.")
