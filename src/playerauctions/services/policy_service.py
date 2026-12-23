"""Policy configuration persistence and live broadcast service.

TODO(P2-1): Load/save singleton `policies` row in PostgreSQL and reset all fields
(inputs, dropdowns, switches, timezone) to defaults.
TODO(P2-4): Broadcast `PolicyUpdated` events to active workers.
"""

from __future__ import annotations

from playerauctions.domain.models import PolicyConfig


class PolicyService:
    """Manages loading, saving, and resetting global operational policies."""

    def load_policy(self) -> PolicyConfig:
        """Load the active policy configuration from PostgreSQL."""
        raise NotImplementedError("TODO(P2-1): Load policy row from PostgreSQL.")

    def save_policy(self, policy: PolicyConfig) -> PolicyConfig:
        """Validate and persist updated policy settings."""
        _ = policy
        raise NotImplementedError("TODO(P2-1): Persist policy row to PostgreSQL.")

    def reset_to_defaults(self) -> PolicyConfig:
        """Restore default policy settings and persist them."""
        raise NotImplementedError("TODO(P2-1): Reset singleton policy row to defaults.")
