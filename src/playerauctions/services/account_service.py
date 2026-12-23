"""Account registry service (non-secret listing + on-demand secret reveal).

TODO(P1-3): Implement paginated/filtered account queries against PostgreSQL `accounts`
without touching `account_secrets` unless explicitly requested.
"""

from __future__ import annotations

from playerauctions.domain.models import AccountRecord


class AccountService:
    """Manages account queries and registered slot counts."""

    def list_accounts(self, console_id: int | None = None) -> list[AccountRecord]:
        """Return account metadata rows, optionally filtered by console ID."""
        _ = console_id
        raise NotImplementedError("TODO(P1-3): Implement PostgreSQL account listing.")

    def count_registered_slots(self) -> tuple[int, int]:
        """Return `(registered_slots, total_accounts)` for header/toolbar counters."""
        raise NotImplementedError("TODO(P1-3): Implement registered slot count query.")
