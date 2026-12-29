#!/usr/bin/env python3
"""Preflight and run a local Actual-to-Wave mapping/export adapter."""
import argparse
import csv
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
import time
from datetime import date, timedelta
from typing import Any


class Blocked(Exception):
    pass


def load_adapter(path):
    spec = importlib.util.spec_from_file_location('local_wave_adapter', path)
    if spec is None or spec.loader is None:
        raise Blocked('Local Wave adapter is not a loadable Python module.')
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    return adapter


def ro(path):
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)


def snapshot(cfg, adapter, temp, start, end):
    root = Path(cfg['actual_data_dir'])
    with ro(root / 'server-files/account.sqlite') as registry:
        files = registry.execute(
            'SELECT id, group_id, encrypt_keyid FROM files WHERE name = ? AND COALESCE(deleted,0) = 0',
            (cfg['budget_name'],),
        ).fetchall()
    if len(files) != 1 or not all(files[0][:2]) or files[0][2]:
        raise Blocked('Expected one active, unencrypted Actual budget matching configuration.')
    file_id, group_id, _ = files[0]
    adapter.BLOB = root / 'user-files' / f'file-{file_id}.blob'
    adapter.GROUP = root / 'user-files' / f'group-{group_id}.sqlite'
    adapter.TMP = temp
    rows, applied, skipped, _ = adapter.actual_rows(start.isoformat(), end.isoformat())
    if skipped:
        raise Blocked('Actual sync replay skipped messages; source coverage is unknown.')
    with ro(temp / 'db.sqlite') as db:
        accounts = db.execute(
            'SELECT id, account_sync_source, last_sync, bank_sync_status FROM accounts '
            'WHERE name = ? AND COALESCE(tombstone,0) = 0 AND COALESCE(closed,0) = 0',
            (cfg['account_name'],),
        ).fetchall()
        if len(accounts) != 1 or accounts[0][1] != 'simpleFin':
            raise Blocked('Expected one open Actual checking account linked to SimpleFIN.')
        account_id, _, last_sync, status = accounts[0]
        latest = db.execute(
            'SELECT MAX(date) FROM transactions WHERE acct = ? AND COALESCE(tombstone,0) = 0 '
            'AND COALESCE(isChild,0) = 0 AND COALESCE(starting_balance_flag,0) = 0', (account_id,),
        ).fetchone()[0]
        account_txns = {r[0] for r in db.execute(
            'SELECT id FROM transactions WHERE acct = ? AND date BETWEEN ? AND ?',
            (account_id, int(start.strftime('%Y%m%d')), int(end.strftime('%Y%m%d'))),
        )}
    return dict(group_id=group_id, account_id=account_id, last_sync=int(last_sync or 0),
                status=status, latest=adapter.ymd(latest) if latest else None, applied=applied,
                rows=[r for r in rows if r['actual_transaction_id'] in account_txns])


def actual_password(cfg):
    try:
        path = Path(cfg['actual_password_file'])
        if path.stat().st_mode & 0o077:
            raise Blocked('Actual password file must not be readable by group or others (chmod 600).')
        password = path.read_text()
    except (KeyError, OSError):
        raise Blocked('Actual password file missing. Configure it locally before enabling bank sync.') from None
    if path.suffix == '.env':
        matches = [m.group(1).strip() for line in password.splitlines()
                   if (m := re.fullmatch(r'\s*(?:export\s+)?ACTUAL_PASSWORD\s*=(.*)', line))]
        if len(matches) != 1:
            raise Blocked('Actual credential .env must contain one ACTUAL_PASSWORD assignment.')
        password = matches[0]
        if len(password) >= 2 and password[0] in "'\"" and password[-1] == password[0]:
            password = password[1:-1]
    if not password.strip():
        raise Blocked('Actual password file is empty.')
    return password


def sync_bank(cfg, before, cache):
    password = actual_password(cfg)
    helper = Path(__file__).resolve().parent / 'actual_sync/sync.cjs'
    env = {key: os.environ[key] for key in ('HOME', 'PATH', 'TZ', 'NODE_EXTRA_CA_CERTS', 'TMPDIR') if key in os.environ}
    try:
        proc = subprocess.run([cfg.get('node', 'node'), str(helper), str(cache), cfg['server_url'],
                               before['group_id'], before['account_id']], input=password, text=True,
                              capture_output=True, timeout=180, check=False, env=env)
    except (OSError, subprocess.TimeoutExpired):
        raise Blocked('Actual bank sync worker failed to start or timed out.') from None
    messages = [s.removeprefix('ACTUAL_SYNC_RESULT ') for s in proc.stdout.splitlines()
                if s.startswith('ACTUAL_SYNC_RESULT ')]
    try:
        result = json.loads(messages[0]) if len(messages) == 1 else {}
    except ValueError:
        result = {}
    if proc.returncode or result.get('ok') is not True:
        stage = result.get('stage')
        stage = stage if stage in {'login', 'download', 'account', 'bank-sync', 'publish', 'shutdown'} else 'worker'
        raise Blocked(f'Actual bank sync failed at {stage}. Wave upload skipped.')


def verify_refresh(before, after, started_ms):
    if (any(before[k] != after[k] for k in ('group_id', 'account_id')) or after['status'] != 'ok'
            or after['last_sync'] <= before['last_sync'] or after['last_sync'] < started_ms
            or after['last_sync'] > time.time_ns() // 1_000_000 + 60_000):
        raise Blocked('Successful checking refresh could not be verified on the Actual server. Wave upload skipped.')


def key_for(row):
    return row['financial_id'] or row['actual_transaction_id']


def run(cfg, args):
    adapter = load_adapter(cfg['adapter'])
    end = args.through or date.today()
    start = args.start or end - timedelta(days=29)
    if start > end or end > date.today():
        raise Blocked('Invalid export date range.')
    work = Path(cfg['work_dir'])
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (work / 'actual-wave.lock').open('a') as lock, tempfile.TemporaryDirectory(dir=work) as scratch:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Blocked('Another Actual-to-Wave run is active.') from None
        scratch = Path(scratch)
        src = snapshot(cfg, adapter, scratch / 'before', start, end)
        if not args.dry_run:
            cache = scratch / 'client'
            cache.mkdir()
            started_ms = time.time_ns() // 1_000_000
            sync_bank(cfg, src, cache)
            fresh = snapshot(cfg, adapter, scratch / 'after', start, end)
            verify_refresh(src, fresh, started_ms)
            src = fresh
        if getattr(args, 'sync_only', False):
            return dict(status='bank_refresh_verified', errors=0, bank_refresh_verified=True,
                        source_latest_transaction_date=src['latest'],
                        message='Actual checking refreshed and verified; no Wave calls.')
        if not args.dry_run and not adapter.STATE.is_file():
            raise Blocked('Existing Wave deduplication state missing; refusing ledger writes.')
        rows = src['rows']
        state = adapter.load_state()
        uploaded = set(state['uploaded_keys'])
        keys = [key_for(r) for r in rows]
        if any(not k for k in keys) or len(keys) != len(set(keys)):
            raise Blocked('Missing or duplicate transaction key; review Actual rows before uploading.')
        pending = [r for r in rows if key_for(r) not in uploaded]
        summary: dict[str, Any] = dict(mode='dry_run' if args.dry_run else 'live', date_range=[str(start), str(end)],
                       source_latest_transaction_date=src['latest'], bank_refresh_verified=not args.dry_run,
                       source_rows=len(rows), already_uploaded=len(rows)-len(pending), pending=len(pending),
                       created=0, errors=0)
        # Confirm artifacts can be written before attempting any ledger changes.
        out = Path(cfg['output_dir']) / f"{summary['mode']}-{start}-through-{end}"
        out.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not args.dry_run and pending:
            with tempfile.NamedTemporaryFile(dir=out):
                pass
        if args.dry_run:
            summary.update(status='dry_run', message='Source-only dry run; no bank sync or Wave calls. Compare coverage and duplicates against statements and Wave before backfill.')
        elif not pending:
            summary.update(status='no_new_transactions', message='No new transactions to upload to Wave.')
        else:
            try:
                adapter.load_env(adapter.SECRET)
                accounts = adapter.wave_accounts()
                payloads = [adapter.build_payload(row, accounts) for row in pending]
            except Exception:
                raise Blocked('Wave account or mapping preflight failed. No Wave writes attempted.') from None
            for payload in payloads:
                try:
                    outcome = adapter.upload(payload)
                    if not outcome.get('didSucceed') or not (outcome.get('transaction') or {}).get('id'):
                        raise ValueError('Wave did not confirm create')
                    uploaded.add(payload['upload_key'])
                    state['uploaded_keys'] = sorted(uploaded)
                    adapter.save_state(state)
                    summary['created'] += 1
                except Exception:
                    summary['errors'] += 1
                    break  # do not retry an ambiguous ledger write blindly
            summary.update(status='upload_error' if summary['errors'] else 'uploaded',
                           message='Wave upload failed or could not be confirmed. Check Wave before rerunning.'
                           if summary['errors'] else 'Wave upload completed.')
        # Keep legacy run artifacts intact; restrict new transaction-level output.
        fields = ['date', 'actual_account', 'payee', 'imported_description', 'notes', 'amount',
                  'amount_cents', 'actual_category', 'actual_category_group', 'actual_transaction_id',
                  'financial_id', 'status']
        with (out / 'actual.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
            writer.writeheader()
            writer.writerows({**r, 'status': 'already_uploaded_or_created' if key_for(r) in uploaded
                              else 'pending_review'} for r in rows)
        (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        return summary


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--dry-run', action='store_true')
    modes.add_argument('--sync-only', action='store_true', help='Refresh and verify Actual without Wave calls')
    parser.add_argument('--from', type=date.fromisoformat, dest='start')
    parser.add_argument('--through', type=date.fromisoformat)
    args = parser.parse_args()
    if (args.start or args.through) and not (args.dry_run and args.start and args.through):
        parser.error('historical ranges require --dry-run and both date bounds')
    try:
        summary = run(json.loads(args.config.read_text()), args)
    except Blocked as err:
        summary = dict(status='blocked', errors=1, message=str(err))
    except Exception as err:
        summary = dict(status='error', errors=1, message=f'Unexpected {type(err).__name__}; inspect local state before rerun.')
    print(json.dumps(summary, indent=2))
    return 2 if summary['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
