"""Consoles tab 32-row configuration and batch control table.

TODO(P1-4): Implement 32-row table with `Monitor` tickbox, `Remote account` dropdown,
`SBC/SQ/PE/RIV` toggles, state pills, and per-row `Start/Stop/Pause/Show-Hide`.
TODO(P1-5): Add explicit `Start selected` button alongside `Stop selected`.
"""

from __future__ import annotations


class ConsolesTableWidget:
    """Stub widget for the Consoles tab."""

    def refresh(self) -> None:
        """Refresh console rows from `DashboardState`."""
        raise NotImplementedError("TODO(P1-4): Implement ConsolesTableWidget.")
