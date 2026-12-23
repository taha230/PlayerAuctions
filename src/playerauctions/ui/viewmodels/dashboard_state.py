"""Shared in-memory dashboard state synchronized across Monitor, Consoles, and Status tabs.

TODO(P0-6): Add Qt signals / observer callbacks for throttled 32-card UI updates
without direct PostgreSQL polling from widgets.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from playerauctions.domain.models import ConsoleRecord, PolicyConfig


@dataclass(slots=True)
class DashboardState:
    """Single source of truth for UI state in memory."""

    consoles: dict[int, ConsoleRecord] = field(default_factory=dict)
    policy: PolicyConfig = field(default_factory=PolicyConfig)
    registered_slots: int = 0
    total_accounts: int = 0
