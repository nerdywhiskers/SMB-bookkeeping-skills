# Daily Actual-only SimpleFIN sync

`actual_bank_batch.py` refreshes open, linked SimpleFIN accounts in one configured Actual budget. It does not use a Wave token, mapping adapter, or ledger API. Use the pinned client in `actual_sync/` (`npm ci --prefix actual_sync`) and Python 3.10+. The batch and account metadata calls use version-specific Actual 26.10 internal handlers; re-test on upgrade.

Use a private JSON config, outside Git. Required keys: `actual_data_dir`, `server_url`, exact `budget_name`, `actual_password_file`, and `work_dir`. Optional: `node` (absolute executable) and `status_file` (absolute path in an existing private directory). Point `work_dir` at the existing Actual-to-Wave preflight work directory when the two jobs share an Actual server; the file lock prevents concurrent bank pulls. Schedule them at different times.

- `python actual_bank_batch.py --config /path/to/config.json --probe` counts eligible accounts without a bank pull or status-file update.
- Run without `--probe` to refresh the batch and fetch the budget in a new client cache. Exit zero requires the same account set and a newly advanced successful sync timestamp for each account, plus no batch errors. Successful refresh does not prove statement coverage.
- Schedule with `--quiet`: success writes the aggregate status file without emitting a notification. Any missed, failed, or unverified refresh exits nonzero and reports sanitized aggregate counts; choose a private failure destination. Check the status file and job history independently after deployment.

Run `python -m unittest discover -v` from this directory to test both Actual workers.
