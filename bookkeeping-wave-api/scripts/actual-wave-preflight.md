# Headless Actual → Wave bank preflight

For a self-hosted Actual 26.10.0 instance with one SimpleFIN-linked business checking account. Use Node 22+ and Python 3.10+. Install the pinned client with `npm ci --prefix actual_sync` from this directory. Upgrade/test the client alongside the Actual server; database layout and the local export adapter are version-specific.

Create a private JSON config outside Git with these fields:

| Key | Value |
|---|---|
| `actual_data_dir` | Absolute path to local Actual server data (`server-files` and `user-files`) |
| `server_url` | Actual server URL; use loopback HTTP locally or trusted HTTPS remotely |
| `budget_name`, `account_name` | Exact names of the active budget and linked checking account |
| `actual_password_file` | Absolute path to a local `0600` file containing only the password, or a `0600` `.env` file with one `ACTUAL_PASSWORD=...` assignment (literal; no shell expansion). Never commit it. |
| `node` | Optional absolute Node executable for cron's restricted PATH |
| `adapter` | Absolute path to existing local Python export/map/upload adapter |
| `work_dir`, `output_dir` | Private local dirs for unique snapshots/cron lock and protected export artifacts |

Adapter contract: `actual_rows(start, end)` replays `BLOB` and `GROUP` into `TMP/db.sqlite` and returns `(rows, applied, skipped, latest_date)`; rows include `financial_id`, `actual_transaction_id`, and CSV fields. The worker reuses `ymd`, `STATE`, `load_state`, `save_state`, `SECRET`, `load_env`, `wave_accounts`, `build_payload`, and `upload`. Retain the existing deduplication state during cutover. This repo does not contain site-specific mapping, credentials, or Wave configuration.

## Cutover

1. Run `python actual_wave_preflight.py --config /path/to/config.json --sync-only`. This refreshes Actual; it never calls Wave. Require `bank_refresh_verified` before changing cron. It compares checking's server-side `last_sync` before/after and requires `bank_sync_status=ok`; the newest transaction can legitimately be old. A recent successful pull does not prove the bank provider sent complete history.
2. Dry-run any missed dates: `python actual_wave_preflight.py --config /path/to/config.json --dry-run --from YYYY-MM-DD --through YYYY-MM-DD`. It uses the server snapshot without pulling the bank or calling Wave. Compare CSV against statements and Wave. Backfill posting is separate, with owner approval; use statements to fill any history the bank feed cannot recover. Do not treat an empty dry run as a clean reconciliation.
3. Replace the existing cron entry point with a launcher calling `python actual_wave_preflight.py --config /path/to/config.json` from a stable checkout. Do not leave the legacy job running in parallel. Verify launcher path, arguments, schedule and delivery, without triggering a live Wave write as a test.
4. Exit `0` means either uploaded or `no_new_transactions` after verification. Exit `2` blocks on missing config, unsuccessful/unverified sync, or upload failure. After an upload error compare Wave against Actual and local deduplication state before retrying: a response can be lost after a write commits. Routine live runs retain the legacy 30-day window; explicitly reconcile earlier gaps.

Tests: `python -m unittest -v test_actual_wave_preflight` from this directory.
