"""Core domain entities and enums shared across services, storage, and UI.

TODO(P0-4): Add SQLAlchemy 2.0 ORM mappings aligned with Alembic revision 0001.
TODO(P1-2): Add CSV row validation schemas for the 11 Accounts columns.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time
from enum import StrEnum


class ConsoleRuntimeState(StrEnum):
    """Unified runtime state across Monitor and Consoles views."""

    IDLE = "idle"
    STARTING = "starting"
    RUNNING = "running"
    PAUSED = "paused"
    DISCONNECTED = "disconnected"
    ERROR = "error"


class TaskMode(StrEnum):
    """Selectable task mode per console card."""

    AUTO = "auto"
    SBC = "sbc"
    SQ = "sq"
    RIV = "riv"


@dataclass(slots=True)
class ConsoleRecord:
    """Represents one managed PS5 console slot (1..32)."""

    id: int
    remote_code: str
    console_name: str
    host_address: str | None = None
    tier: str = "One"
    is_monitored: bool = True
    active_account_id: int | None = None
    task_mode: TaskMode = TaskMode.AUTO
    flag_sbc: bool = True
    flag_sq: bool = False
    flag_pe: bool = False
    flag_riv: bool = False
    runtime_state: ConsoleRuntimeState = ConsoleRuntimeState.IDLE
    sbc_done: int = 0
    sbc_total: int = 7
    window_visible: bool = False


@dataclass(slots=True)
class AccountRecord:
    """Non-secret account metadata imported from CSV."""

    id: int
    console_id: int | None
    gamertag: str
    ms_email: str
    ea_email: str
    platform: str
    is_remote_primary: bool = False
    website_status: str = "Registered"
    is_registered_slot: bool = True


@dataclass(slots=True)
class PolicyConfig:
    """Singleton system policy configuration."""

    start_delay_sec: int = 10
    max_concurrent_logins: int = 4
    auto_reconnect: bool = True
    show_browser_on_login: bool = True
    max_retries_before_pause: int = 3
    cooldown_minutes: int = 15
    login_failure_action: str = "pause_console"
    thumbnail_fps: int = 3
    stream_resolution_cap: str = "480p"
    hardware_decoding: bool = True
    active_start_time: time = time(6, 0)
    active_end_time: time = time(23, 30)
    timezone: str = "America/Los_Angeles"
    auto_pause_outside_hours: bool = False


@dataclass(slots=True)
class ConsoleTelemetrySnapshot:
    """Latest health metrics for a single console."""

    console_id: int
    stream_fps: float = 0.0
    latency_ms: int | None = None
    last_heartbeat_at: datetime | None = None
    reconnect_attempts: int = 0
    health_status: str = "disconnected"
