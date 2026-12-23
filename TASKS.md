# TASKS.md — PlayerAuctions Phased Implementation Plan

> **Scope & Strategy:** Incremental delivery of the **PlayerAuctions** Windows desktop application (Python + PostgreSQL) for managing ~32 PS5 consoles, CSV accounts, telemetry, and automation policies. HTML wireframes remain isolated under `docs/wireframes/` as visual reference only.
>
> **Rule:** Do not begin **Phase 3** (real PS5 hardware) until **Phases 0–2** pass cleanly against the 32-console mock harness.

## Phase Overview

| Phase | Focus | Tasks | Gate to Next Phase |
| :--- | :--- | :--- | :--- |
| **Phase 0** | PostgreSQL Foundation & Mock 32-Console UI | `P0-1` → `P0-7` | App boots with 5 tabs, Alembic migrations pass, 32 mock cards run smoothly |
| **Phase 1** | Accounts, CSV Import, Vault & Consoles CRUD | `P1-1` → `P1-5` | 721-row CSV imports idempotently, secrets masked/encrypted, staggered start works |
| **Phase 2** | Telemetry, Live Logs & Policy Engine | `P2-1` → `P2-4` | 5s health polling, redacted async logs, policies enforced by workers |
| **Phase 3** | Real PS5 Pilot (1–2 Consoles → 32 Scale) | `P3-1` → `P3-4` | 24h soak test passes, `.exe` packaged without `docs/wireframes/` |

---

## Phase 0 — PostgreSQL Foundation, Config & Mock 32-Console UI Shell

**Goal:** Bootable Python desktop shell with all 5 tabs wired to PostgreSQL (local or remote DSN), Alembic migrations, connection pooling, and a 32-console mock worker driving the Monitor grid without UI freezing.

- [ ] **P0-1 — Project Scaffolding & Dependency Lock**
  - **Deps:** None
  - **Deliverables:** `pyproject.toml`, `src/playerauctions/` layout matching `ARCHITECTURE.md`, `.env.example` (`PA_DATABASE_URL`, `PA_DB_POOL_SIZE`, `PA_DB_MAX_OVERFLOW`, `PA_VAULT_KEY`, `PA_MODE=mock`).
  - **Verify:** `pytest` runs cleanly; `python -m playerauctions.main --version` exits `0`; `docs/wireframes/` is excluded from packaging config.

- [ ] **P0-2 — PostgreSQL Engine, Pool & Health Check**
  - **Deps:** `P0-1`
  - **Deliverables:** `storage/db.py` using SQLAlchemy 2.0 + `psycopg` (v3) with `QueuePool`, `pool_pre_ping=True`, SSL/TLS DSN support (`sslmode`), and startup connectivity check.
  - **Verify:** Integration test connects to local PostgreSQL via `PA_DATABASE_URL`, verifies pool checkout/checkin under 10 concurrent threads, and surfaces a clear error on unreachable DSN.

- [ ] **P0-3 — Alembic Migrations & Initial Schema**
  - **Deps:** `P0-2`
  - **Deliverables:** `storage/migrations/` (Alembic) with revision `0001_initial_schema` creating `consoles`, `accounts`, `account_secrets`, `csv_import_batches`, `policies`, `console_telemetry_latest`, `console_logs`, `batch_runs`, `batch_run_items` + indexes.
  - **Verify:** `alembic upgrade head` and `alembic downgrade base && alembic upgrade head` succeed cleanly on a fresh PostgreSQL database; schema matches domain models.

- [ ] **P0-4 — Domain Models & Seed Script (32 Consoles)**
  - **Deps:** `P0-3`
  - **Deliverables:** `domain/models.py` (dataclasses/Pydantic DTOs + ORM mappings) and idempotent seed CLI/helper populating consoles `1..32` (`PS5-01`..`PS5-32`) and default singleton `policies` row.
  - **Verify:** Running seed twice produces exactly 32 `consoles` rows and 1 `policies` row with zero duplicates; unit tests validate state enum constraints.

- [ ] **P0-5 — Desktop Shell Window & 5-Tab Navigation**
  - **Deps:** `P0-1`
  - **Deliverables:** `ui/shell_window.py` with dark theme tokens from wireframes, top status bar (`online`, console count, version, account slots), and 5 tabs: `Accounts`, `Monitor`, `Consoles`, `Status`, `Policies`.
  - **Verify:** App launches on Windows, switches smoothly across all 5 tabs, and cleanly shuts down DB pool and worker threads on window close.

- [ ] **P0-6 — Shared Dashboard State & 32-Card Mock Monitor**
  - **Deps:** `P0-4`, `P0-5`
  - **Deliverables:** `ui/viewmodels/dashboard_state.py`, `workers/mock_console_worker.py`, `ui/widgets/monitor_grid.py`, `ui/widgets/console_card.py` (6-column responsive grid, status filter pills `All/Running/Paused/Off`, per-card `Start/Stop/Pause`, task mode dropdown, `SBC/SQ/PE/RIV` toggles, `Show/Hide window`).
  - **Verify:** Mock worker simulates 32 consoles emitting status + synthetic thumbnails at `3 FPS` (policy cap); UI remains responsive (< 16 ms frame jank, < 15% CPU on dev host); filter pills and counts stay accurate.

- [ ] **P0-7 — Bulk Monitor Controls & Persistence Sync**
  - **Deps:** `P0-6`
  - **Deliverables:** Wire `Stop all`, `Pause all`, `Show browser on login`, and per-card flag/task edits to `console_manager.py` with batched async PostgreSQL writes.
  - **Verify:** Clicking `Pause all` transitions all running mock consoles to `paused` in UI and persists to `consoles.runtime_state`; restarting the app restores saved flags and task modes.

---

## Phase 1 — Accounts Registry, CSV Import, Credential Vault & Consoles CRUD

**Goal:** Full Accounts & Consoles management backed by PostgreSQL with encrypted credential storage, masked UI rendering, CSV import/template export, and Staggered Start queue orchestration.

- [ ] **P1-1 — Encrypted Credential Vault (`secret_vault.py`)**
  - **Deps:** `P0-3`
  - **Deliverables:** `services/secret_vault.py` implementing Fernet (AES-128-CBC + HMAC-SHA256) envelope encryption keyed via `PA_VAULT_KEY` (or Windows DPAPI / `keyring` fallback), key versioning, and optional dev-bypass guard.
  - **Verify:** Unit tests verify encrypt/decrypt round-trip, wrong-key failure, key-version tagging, and that raw passwords never appear in `account_secrets` DB columns or logs.

- [ ] **P1-2 — CSV Importer & Template Generator**
  - **Deps:** `P0-4`, `P1-1`
  - **Deliverables:** `services/csv_importer.py` parsing the 11 wireframe columns (`Console`, `Gamertag`, `MicrosoftEmail`, `MicrosoftPass`, `MicrosoftGauth`, `EAEmail`, `EAPass`, `EAGauth`, `Platform`, `Remote`, `Website`), atomic upsert into `accounts` + `account_secrets`, audit row in `csv_import_batches`, and `CSV template` exporter.
  - **Verify:** Importing a 721-row CSV completes in < 2s, sets `is_registered_slot` accurately (`687/687`), handles re-imports idempotently without duplicating rows, and reports malformed rows cleanly.

- [ ] **P1-3 — Accounts Service & Masked Table UI**
  - **Deps:** `P1-2`, `P0-5`
  - **Deliverables:** `services/account_service.py` and `ui/widgets/accounts_table.py` (virtualized/paginated table model, default static masking `••••••••••`, `Import CSV` dialog, `CSV template` save dialog, `Show secrets` toggle with auto-relock timer + audit log).
  - **Verify:** Default table load never queries/decrypts `account_secrets`; toggling `Show secrets` reveals visible rows only and auto-masks after timeout (e.g., 60s); header slot counter updates live after import.

- [ ] **P1-4 — Consoles CRUD & Remote Account Assignment**
  - **Deps:** `P1-3`, `P0-7`
  - **Deliverables:** `services/console_manager.py` and `ui/widgets/consoles_table.py` (32-row table with `Monitor` tickbox, console ID, `Remote account` dropdown filtered by console's accounts, account count, `SBC/SQ/PE/RIV` toggles, `State` pill, `Remote Show/Hide`, per-row `Start/Stop/Pause`).
  - **Verify:** Toggling `SBC/SQ/PE/RIV` or `Start/Stop/Pause` in `Consoles` immediately reflects in `Monitor` tab via `DashboardState` and persists to PostgreSQL.

- [ ] **P1-5 — Staggered Start & Batch Control Worker**
  - **Deps:** `P1-4`
  - **Deliverables:** `workers/control_worker.py` implementing `Start selected` (missing in wireframe toolbar—add explicitly alongside `Stop selected`), respecting `start_delay_sec` (default 10s) and `max_concurrent_logins` semaphore, recording `batch_runs` & `batch_run_items`, with mid-batch cancellation.
  - **Verify:** Starting 5 ticked mock consoles launches them at configured stagger intervals (verified with fast test delay e.g. 0.5s), never exceeds `max_concurrent_logins`, and halts remaining queued items immediately when `Stop selected` or `Stop all` is triggered.

---

## Phase 2 — Telemetry, Live Logs & Policy Engine

**Goal:** Real-time host + per-console observability in the Status tab, batched PostgreSQL log persistence with retention pruning, and live policy enforcement across workers.

- [ ] **P2-1 — Policy Service & Policies Form UI**
  - **Deps:** `P0-4`, `P0-5`
  - **Deliverables:** `services/policy_service.py` and `ui/widgets/policies_form.py` covering all 4 wireframe cards (Startup & Staggering, Error Handling & Retry, Remote Stream Quality, Active Hours & Scheduling), dirty-state indicator, `Save Policies`, and `Reset to Default` (resetting inputs, dropdowns, AND toggle switches).
  - **Verify:** Editing any field marks form dirty; saving persists to `policies` table and broadcasts `PolicyUpdated` event; `Reset to Default` restores all 14 fields including switches and timezone.

- [ ] **P2-2 — Central Log Bus & Async DB Writer**
  - **Deps:** `P0-3`
  - **Deliverables:** `services/log_bus.py` with in-memory ring buffer (e.g., 5,000 entries) for instant UI streaming, secret redaction filter, batched async flush to `console_logs` (every 1–2s or 100 rows), and retention cleanup job (prune logs > N days).
  - **Verify:** Burst of 1,000 log events from 32 mock workers does not block UI thread; redaction filter masks any accidental password/TOTP substring; export writes filtered `.log`/`.txt` file.

- [ ] **P2-3 — Telemetry Service & Status Panel UI**
  - **Deps:** `P2-2`, `P0-6`
  - **Deliverables:** `services/telemetry_service.py` (host CPU/RAM via `psutil`, network throughput, per-console FPS/latency/heartbeat/reconnect aggregation, 5s DB upsert to `console_telemetry_latest`) and `ui/widgets/status_panel.py` (4 KPI cards, 32-console health table, Live Logs viewer with level/console/search filters, Clear, Export).
  - **Verify:** Status tab updates KPIs and health rows on 5s poll interval; filtering logs by `Warning`/`Error`, `Console ID`, and search query returns exact matches; `Export log` saves snapshot to disk.

- [ ] **P2-4 — Policy Enforcement in Workers**
  - **Deps:** `P2-1`, `P1-5`, `P2-3`
  - **Deliverables:** Wire `auto_reconnect`, `max_retries_before_pause`, `cooldown_minutes`, `login_failure_action`, `thumbnail_fps` / `stream_resolution_cap`, and `active_start_time`–`active_end_time` + `auto_pause_outside_hours` into mock workers and `control_worker.py`.
  - **Verify:** Simulated disconnect triggers reconnect up to `max_retries_before_pause` then pauses console + logs warning; simulated clock outside active hours gracefully pauses running mock consoles when `auto_pause_outside_hours=True`.

---

## Phase 3 — Real PS5 Integration Pilot (1–2 Consoles → Scale to 32)

**Goal:** Swap mock workers for real PS5 Remote Play / stream + automation workers behind clean interfaces, validate on 1–2 physical PS5 consoles first, then scale to 32.

- [ ] **P3-1 — Worker Adapter Interface & Config Toggle**
  - **Deps:** `P2-4`
  - **Deliverables:** Abstract `BaseStreamWorker` and `BaseControlWorker` protocols; runtime switch `PA_MODE=mock|pilot|production` and per-console `host_address` configuration in Consoles tab/dialog.
  - **Verify:** App runs mixed mode (e.g., consoles 1–2 real, 3–32 disabled or mock) without code changes; existing Phase 0–2 test suite remains green.

- [ ] **P3-2 — Real Stream Worker (1–2 PS5 Pilot)**
  - **Deps:** `P3-1`
  - **Deliverables:** `workers/stream_worker.py` connecting to 1–2 real PS5 consoles (e.g., Chiaki-NG / Remote Play capture pipeline), enforcing `stream_resolution_cap` (`360p/480p/720p`), `thumbnail_fps` (`1/3/5 FPS`), and optional NVDEC/QuickSync hardware decoding.
  - **Verify:** 2 real PS5 feeds render live thumbnails in Monitor tab for 30+ minutes with stable memory (no frame buffer leak) and accurate FPS/RTT telemetry in Status tab.

- [ ] **P3-3 — Real Control & Login Worker (1–2 PS5 Pilot)**
  - **Deps:** `P3-2`, `P1-1`
  - **Deliverables:** `workers/control_worker.py` real implementation: on-demand credential decryption from `secret_vault.py`, `Show browser on login` window toggle, `Start/Pause/Stop`, `Show/Hide window`, and retry/cooldown handling on real login failures.
  - **Verify:** Staggered start of 2 real PS5 consoles succeeds end-to-end; forced network drop triggers `auto_reconnect` and logs reconnect count; `Stop` cleanly terminates child processes with zero orphan windows.

- [ ] **P3-4 — Soak Test, Performance Tuning & 32-Console Rollout**
  - **Deps:** `P3-3`
  - **Deliverables:** Stress/soak benchmark at 8 → 16 → 32 consoles; tune DB pool sizes, thumbnail decode thread pool, and Windows packaging (`PyInstaller` / `Nuitka` `.exe` excluding `docs/wireframes/`).
  - **Verify:** 24-hour soak test passes with stable RAM/CPU, zero DB connection leaks, < 100 ms UI interaction latency, and clean `.exe` build verified on target Windows host.
