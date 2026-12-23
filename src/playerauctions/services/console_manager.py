"""Fleet console CRUD, runtime state transitions, and batch command coordination.

TODO(P0-7): Implement batched async PostgreSQL persistence for Monitor state changes.
TODO(P1-4): Implement Consoles CRUD, remote account assignment, and flag syncing.
"""

from __future__ import annotations

from playerauctions.domain.models import ConsoleRecord, ConsoleRuntimeState


class ConsoleManager:
    """Coordinates console registry state across Monitor, Consoles, and workers."""

    def list_consoles(self) -> list[ConsoleRecord]:
        """Return all managed console records (1..32)."""
        raise NotImplementedError("TODO(P0-7): Load consoles from PostgreSQL.")

    def set_runtime_state(self, console_id: int, state: ConsoleRuntimeState) -> None:
        """Update a console's runtime state and schedule async DB persistence."""
        _ = (console_id, state)
        raise NotImplementedError("TODO(P0-7): Persist console runtime state.")
