"""Smoke tests verifying the initial PlayerAuctions skeleton and PostgreSQL config guard."""

from __future__ import annotations

import pytest

from playerauctions import __version__
from playerauctions.domain.models import ConsoleRecord, ConsoleRuntimeState, PolicyConfig
from playerauctions.main import main
from playerauctions.storage.db import DatabaseConfig
from playerauctions.ui.shell_window import TAB_NAMES, ShellWindow
from playerauctions.ui.viewmodels.dashboard_state import DashboardState
from playerauctions.workers.mock_console_worker import MockConsoleWorker


def test_package_version_and_cli_smoke(capsys: pytest.CaptureFixture[str]) -> None:
    """Entry point `--version` should exit cleanly and print package version."""
    exit_code = main(["--version"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert __version__ in captured.out


def test_database_config_requires_postgresql_dsn(monkeypatch: pytest.MonkeyPatch) -> None:
    """Storage config must accept PostgreSQL DSNs and reject SQLite DSNs."""
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost:5432/pa")
    cfg = DatabaseConfig.from_env()
    assert cfg.database_url.startswith("postgresql+psycopg://")

    monkeypatch.setenv("DATABASE_URL", "sqlite:///local.db")
    with pytest.raises(ValueError, match="PostgreSQL"):
        DatabaseConfig.from_env()


def test_shell_tabs_and_mock_worker_smoke() -> None:
    """Shell exposes all 5 wireframe tabs and mock worker toggles cleanly."""
    shell = ShellWindow()
    assert shell.tabs == TAB_NAMES
    assert len(shell.tabs) == 5

    worker = MockConsoleWorker(console_count=32)
    assert not worker.is_running
    worker.start()
    assert worker.is_running
    worker.stop()
    assert not worker.is_running


def test_domain_and_dashboard_state_defaults() -> None:
    """Default domain models initialize cleanly for Phase 0."""
    console = ConsoleRecord(id=1, remote_code="PS5-01", console_name="GOne02")
    state = DashboardState(consoles={console.id: console}, policy=PolicyConfig())
    assert state.consoles[1].runtime_state is ConsoleRuntimeState.IDLE
    assert state.policy.start_delay_sec == 10
