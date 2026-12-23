"""CSV import and template export service for the Accounts tab.

TODO(P1-2): Parse the 11 wireframe CSV columns, encrypt secrets via `SecretVault`,
perform idempotent PostgreSQL upserts, and write `csv_import_batches` audit rows.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

CSV_HEADERS: tuple[str, ...] = (
    "Console",
    "Gamertag",
    "MicrosoftEmail",
    "MicrosoftPass",
    "MicrosoftGauth",
    "EAEmail",
    "EAPass",
    "EAGauth",
    "Platform",
    "Remote",
    "Website",
)


@dataclass(frozen=True, slots=True)
class CsvImportResult:
    """Summary returned after processing an accounts CSV file."""

    total_rows: int
    inserted_rows: int
    updated_rows: int
    failed_rows: int


class CsvImporter:
    """Handles streaming CSV import and blank template generation."""

    def import_file(self, path: Path) -> CsvImportResult:
        """Import accounts from a CSV file into PostgreSQL."""
        _ = path
        raise NotImplementedError("TODO(P1-2): Implement transactional CSV upsert.")

    def write_template(self, destination: Path) -> Path:
        """Write an empty CSV template with the expected 11 headers."""
        _ = destination
        raise NotImplementedError("TODO(P1-2): Implement CSV template generator.")
