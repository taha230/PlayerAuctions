"""Accounts tab registry table with CSV import and masked secrets.

TODO(P1-3): Implement virtualized 11-column table, `Import CSV` / `CSV template` actions,
static secret masking (`••••••••••`), and TTL-guarded `Show secrets` toggle.
"""

from __future__ import annotations


class AccountsTableWidget:
    """Stub widget for the Accounts tab."""

    def __init__(self) -> None:
        self.show_secrets: bool = False
