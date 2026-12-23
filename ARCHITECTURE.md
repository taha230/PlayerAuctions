# ARCHITECTURE.md — PlayerAuctions Windows Desktop App

## 1. Overview

**PlayerAuctions** یک اپلیکیشن دسکتاپ ویندوزی مبتنی بر پایتون برای مدیریت، پایش و اجرای دسته‌جمعی وظایف روی حدود ۳۲ کنسول PS5، مدیریت اکانت‌های CSV و کنترل وضعیت/قوانین سیستم است.

> **Contract Scope:** این سند مرجع نگاشت ۵ وایرفریم استخراج‌شده از Stitch به معماری ماژولار پایتون است و **فقط برای قرارداد معماری و مرز ماژول‌ها** استفاده می‌شود. فایل‌های HTML خام به‌عنوان منبع مرجع در ریپو ایزوله می‌مانند و مستقیم وارد بیلد `.exe` نمی‌شوند.

---

## 2. Wireframe Isolation & Repository Layout

تمام خروجی‌های اکسترکت‌شده از Stitch (شامل `.html` و CSS/JS/assets همراه هر صفحه) باید در پوشه `docs/wireframes/` ایزوله شوند:

```text
playerauctions-desktop/
├── ARCHITECTURE.md
├── TASKS.md
├── docs/
│   └── wireframes/
│       ├── monitor/
│       │   └── index.html
│       ├── accounts/
│       │   └── index.html
│       ├── consoles/
│       │   └── index.html
│       ├── status/
│       │   └── index.html
│       └── policies/
│           └── index.html
├── src/
│   └── playerauctions/
│       ├── main.py
│       ├── ui/
│       │   ├── shell_window.py
│       │   ├── widgets/
│       │   │   ├── monitor_grid.py
│       │   │   ├── console_card.py
│       │   │   ├── accounts_table.py
│       │   │   ├── consoles_table.py
│       │   │   ├── status_panel.py
│       │   │   └── policies_form.py
│       │   └── viewmodels/
│       │       └── dashboard_state.py
│       ├── services/
│       │   ├── account_service.py
│       │   ├── csv_importer.py
│       │   ├── secret_vault.py
│       │   ├── console_manager.py
│       │   ├── telemetry_service.py
│       │   ├── policy_service.py
│       │   └── log_bus.py
│       ├── workers/
│       │   ├── stream_worker.py
│       │   ├── control_worker.py
│       │   └── mock_console_worker.py
│       ├── storage/
│       │   ├── db.py
│       │   └── migrations/
│       └── domain/
│           └── models.py
└── tests/
```

---

## 3. Database, Storage & Credential Vault (PostgreSQL)

PlayerAuctions uses **PostgreSQL** (replacing earlier SQLite assumptions) as its single source of truth for fleet state, accounts, policies, telemetry snapshots, and operational logs. Both **local** (same Windows host) and **remote** (LAN/cloud PostgreSQL with TLS) deployments are supported.

### 3.1 Connection Management & Configuration

- **Driver & Pooling:** `SQLAlchemy 2.0` + `psycopg` (v3) using `QueuePool` (`pool_pre_ping=True`, configurable `pool_size` and `max_overflow`) inside `src/playerauctions/storage/db.py`.
- **UI Thread Isolation:** UI widgets (`monitor_grid.py`, `accounts_table.py`, `consoles_table.py`, `status_panel.py`, `policies_form.py`) **never** execute synchronous SQL queries on the main GUI thread. All DB I/O flows through services (`account_service.py`, `console_manager.py`, `policy_service.py`, `telemetry_service.py`, `log_bus.py`) using background worker pools and batched writes.

| Environment Variable | Default | Description |
| :--- | :--- | :--- |
| `PA_DATABASE_URL` | *(required)* | PostgreSQL DSN (e.g. `postgresql+psycopg://user:pass@localhost:5432/playerauctions?sslmode=prefer`, or `sslmode=require` for remote hosts) |
| `PA_DB_POOL_SIZE` | `5` | Minimum/persistent connections kept in `QueuePool` |
| `PA_DB_MAX_OVERFLOW` | `10` | Burst connections allowed above `pool_size` |
| `PA_DB_POOL_TIMEOUT` | `30` | Seconds to wait for a pooled connection before raising |
| `PA_VAULT_KEY` | *(optional)* | Base64 32-byte Fernet master key (falls back to Windows DPAPI / `keyring` on single-host setups) |

### 3.2 Schema Migrations

- **Tool:** **Alembic** under `src/playerauctions/storage/migrations/`.
- **Dynamic DSN:** Migrations read `PA_DATABASE_URL` from the environment at runtime (no hardcoded credentials in `alembic.ini`).
- **Startup Guard:** App startup verifies schema revision parity and fails fast with an actionable prompt if pending migrations exist.

### 3.3 Core Tables & Write Patterns

| Table | Purpose | Write Pattern |
| :--- | :--- | :--- |
| `consoles` | 32-row fleet registry (`id`, `remote_code`, `console_name`, `host_address`, `tier`, `is_monitored`, `active_account_id`, `task_mode`, `flag_sbc`/`sq`/`pe`/`riv`, `runtime_state`, `sbc_done`/`sbc_total`, `window_visible`) | Batched async updates from `console_manager.py` |
| `accounts` | Imported CSV registry (`console_id`, `gamertag`, `ms_email`, `ea_email`, `platform`, `is_remote_primary`, `website_status`, `is_registered_slot`) | Idempotent `ON CONFLICT` upserts via `csv_importer.py` |
| `account_secrets` | Isolated 1:1 encrypted credentials (`ms_pass_enc`, `ms_gauth_enc`, `ea_pass_enc`, `ea_gauth_enc`, `key_version`, `encryption_mode`) | Written on import; read only on explicit reveal or login |
| `csv_import_batches` | Audit log of CSV imports (`filename`, `file_sha256`, row counts, `error_summary`) | Append-only per import run |
| `policies` | Singleton (`id = 1`) system settings for Startup & Staggering, Error Handling & Retry, Remote Stream Quality, and Active Hours | Single-row update on `Save Policies` / `Reset to Default` |
| `console_telemetry_latest` | 1-row-per-console latest health snapshot (`stream_fps`, `latency_ms`, `last_heartbeat_at`, `reconnect_attempts`, `health_status`) | Batch upsert every 5 seconds |
| `console_logs` | Operational & audit log (`level`, `console_id`, `source`, `message`, `context`) | Async batched flush from `log_bus.py` + rolling retention pruning |
| `batch_runs` & `batch_run_items` | Execution & cancellation tracking for staggered batch jobs (`Start selected`, `Stop selected`, `Stop all`, `Pause all`) | Updated as queued items execute or cancel |

### 3.4 Optional Encrypted Credential Vault (`services/secret_vault.py`)

- **Encryption at Rest:** All password and 2FA/Gauth fields are encrypted before writing to PostgreSQL (`Fernet` / AES-GCM via `PA_VAULT_KEY`, or OS-protected key via Windows DPAPI / `keyring`).
- **Masked UI Rendering:** `accounts_table.py` renders static masks (`••••••••••`) without querying or decrypting `account_secrets`. Enabling **Show secrets** decrypts only visible rows on demand, logs an audit event, and auto-relocks after an idle TTL.
- **Worker Isolation:** `control_worker.py` decrypts credentials strictly in-memory for the active login attempt and scrubs references immediately afterward.
