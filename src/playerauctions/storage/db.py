"""PostgreSQL connection configuration and pooling boundary.

TODO(P0-2): Implement SQLAlchemy 2.0 `create_engine` + `QueuePool` (`psycopg` v3),
`pool_pre_ping=True`, and startup connectivity/health checks.
TODO(P0-3): Add Alembic revision parity check helper.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/playerauctions"


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """PostgreSQL DSN and connection pool configuration."""

    database_url: str
    pool_size: int = 5
    max_overflow: int = 10
    pool_timeout: int = 30

    @classmethod
    def from_env(cls) -> DatabaseConfig:
        """Load PostgreSQL settings from environment variables."""
        dsn = os.getenv("DATABASE_URL") or os.getenv("PA_DATABASE_URL") or DEFAULT_DATABASE_URL
        if not dsn.startswith("postgresql"):
            raise ValueError("DATABASE_URL must be a PostgreSQL DSN (e.g. postgresql+psycopg://...)")
        return cls(
            database_url=dsn,
            pool_size=int(os.getenv("PA_DB_POOL_SIZE", "5")),
            max_overflow=int(os.getenv("PA_DB_MAX_OVERFLOW", "10")),
            pool_timeout=int(os.getenv("PA_DB_POOL_TIMEOUT", "30")),
        )


def check_database_connection(config: DatabaseConfig) -> bool:
    """Verify PostgreSQL connectivity using the configured pool.

    TODO(P0-2): Execute `SELECT 1` through the SQLAlchemy engine.
    """
    _ = config
    raise NotImplementedError("TODO(P0-2): Implement PostgreSQL health check.")
