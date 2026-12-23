"""Application entry point for PlayerAuctions desktop app.

TODO(P0-1): Wire CLI flags (`--version`, `--mode`) and `.env` loading.
TODO(P0-2): Verify PostgreSQL connectivity and Alembic revision parity on startup.
TODO(P0-5): Launch `ShellWindow` and manage graceful pool/worker shutdown.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from playerauctions import __version__


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the desktop entry point."""
    parser = argparse.ArgumentParser(
        prog="playerauctions",
        description="PlayerAuctions Desktop App",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Print application version and exit.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the PlayerAuctions entry point."""
    args = build_parser().parse_args(argv)
    if args.version:
        print(f"playerauctions {__version__}")
        return 0
    # TODO(P0-5): Initialize Qt application, PostgreSQL pool, and ShellWindow.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
