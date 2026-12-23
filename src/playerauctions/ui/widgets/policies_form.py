"""Policies tab configuration form (4 settings cards + Save / Reset).

TODO(P2-1): Implement Startup & Staggering, Error Handling & Retry, Remote Stream Quality,
and Active Hours & Scheduling cards with dirty indicator and full `Reset to Default`.
"""

from __future__ import annotations


class PoliciesFormWidget:
    """Stub widget for the Policies tab."""

    def __init__(self) -> None:
        self.is_dirty: bool = False
