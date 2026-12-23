"""Main desktop shell window hosting the 5 primary workspace tabs.

Tabs (matching ARCHITECTURE.md & docs/wireframes/):
1. Accounts (`accounts_table.py`)
2. Monitor (`monitor_grid.py`)
3. Consoles (`consoles_table.py`)
4. Status (`status_panel.py`)
5. Policies (`policies_form.py`)

TODO(P0-5): Implement PySide6 main window, dark theme tokens, top status header,
5-tab navigation bar, and clean shutdown hooks.
"""

from __future__ import annotations

TAB_NAMES: tuple[str, ...] = ("Accounts", "Monitor", "Consoles", "Status", "Policies")


class ShellWindow:
    """Placeholder desktop shell coordinating the 5 workspace tabs."""

    def __init__(self) -> None:
        self.tabs: tuple[str, ...] = TAB_NAMES

    def show(self) -> None:
        """Display the main application window."""
        raise NotImplementedError("TODO(P0-5): Implement PySide6 ShellWindow.")
