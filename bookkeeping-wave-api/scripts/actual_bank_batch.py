#!/usr/bin/env python3
"""Refresh a configured Actual budget's SimpleFIN accounts; never calls Wave."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

from actual_wave_preflight import Blocked, actual_password, ro


STATUSES = {'ok', 'reauth-required', 'attention-required', 'rate-limit-exceeded',
            'timed-out', 'account-missing', 'failed'}
STAGES = {'login', 'download', 'inventory', 'bank-sync', 'publish', 'shutdown'}


def resolve_budget(cfg):
    with ro(Path(cfg['actual_data_dir']) / 'server-files/account.sqlite') as conn:
        rows = conn.execute('SELECT group_id, encrypt_keyid FROM files WHERE name = ? AND COALESCE(deleted,0) = 0',
                            (cfg['budget_name'],)).fetchall()
    if len(rows) != 1 or not rows[0][0] or rows[0][1]:
        raise Blocked('Expected one active, unencrypted Actual budget matching configuration.')
    return rows[0][0]


def worker(cfg, mode, cache, group, password):
    cache.mkdir()
    helper = Path(__file__).resolve().parent / 'actual_sync/bank_batch.cjs'
    env = {key: os.environ[key] for key in ('HOME', 'PATH', 'TZ', 'NODE_EXTRA_CA_CERTS', 'TMPDIR') if key in os.environ}
    try:
        proc = subprocess.run([cfg.get('node', 'node'), str(helper), mode, str(cache), cfg['server_url'], group],
                              input=password, text=True, capture_output=True, env=env,
                              timeout=150 if mode == 'refresh' else 35)
    except (OSError, subprocess.TimeoutExpired):
        raise Blocked(f'Actual {mode} process could not start or timed out.') from None
    prefix = 'ACTUAL_BATCH_RESULT '
    lines = [line[len(prefix):] for line in proc.stdout.splitlines() if line.startswith(prefix)]
    try:
        result = json.loads(lines[0]) if len(lines) == 1 else {}
    except ValueError:
        result = {}
    if proc.returncode or result.get('ok') is not True:
        stage = result.get('stage')
        raise Blocked(f"Actual {mode} failed at {stage if stage in STAGES else 'worker'}.")
    return result


def verify(before, observed, started, finished):
    baseline = {a['id']: a for a in before['accounts']}
    after = {a['id']: a for a in observed['accounts']}
    if (not baseline or baseline.keys() != after.keys() or len(baseline) != len(before['accounts'])
            or len(after) != len(observed['accounts'])):
        raise Blocked('Linked account set changed or could not be verified.')
    failures = Counter()
    for key, account in after.items():
        last = account['lastSync']
        status = account['status']
        if status != 'ok':
            failures[status if status in STATUSES else 'unknown-status'] += 1
        elif not isinstance(last, int) or not (started <= last <= finished + 60_000) or last <= baseline[key]['lastSync']:
            failures['sync-time-not-advanced'] += 1
    batch_errors = before['batchErrors']
    return dict(status='partial_or_failed' if failures or batch_errors else 'verified',
                accounts=len(baseline), verified=len(baseline)-sum(failures.values()),
                batch_errors=batch_errors, unverified_by_reason=dict(failures))


def execute(cfg, probe):
    password = actual_password(cfg)
    group = resolve_budget(cfg)
    work = Path(cfg['work_dir'])
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (work / 'actual-wave.lock').open('a') as lock, tempfile.TemporaryDirectory(dir=work) as tmp:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Blocked('Another headless Actual job is active.') from None
        tmp = Path(tmp)
        if probe:
            observed = worker(cfg, 'observe', tmp / 'probe', group, password)
            return dict(status='probe', accounts=len(observed['accounts']))
        started = time.time_ns() // 1_000_000
        before = worker(cfg, 'refresh', tmp / 'write', group, password)
        if resolve_budget(cfg) != group:
            raise Blocked('Active Actual sync group changed during refresh.')
        observed = worker(cfg, 'observe', tmp / 'verify', group, password)
        return verify(before, observed, started, time.time_ns() // 1_000_000)


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', type=Path, required=True)
    p.add_argument('--probe', action='store_true', help='Count eligible accounts without a bank pull')
    p.add_argument('--quiet', action='store_true', help='Suppress success notification, not last-run status')
    args = p.parse_args()
    cfg = {}
    try:
        cfg = json.loads(args.config.read_text())
        result = execute(cfg, args.probe)
    except Blocked as exc:
        result = dict(status='blocked', message=str(exc))
    except Exception as exc:
        result = dict(status='error', message=f'Unexpected {type(exc).__name__}.')
    result['finished_at'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    if not args.probe and 'status_file' in cfg:
        try:
            target = Path(cfg['status_file'])
            with tempfile.NamedTemporaryFile(dir=target.parent, mode='w', delete=False) as out:
                json.dump(result, out, indent=2)
                out.write('\n')
            os.replace(out.name, target)
        except OSError:
            result.update(status='error', message='Could not persist the refresh result.')
    success = result['status'] in {'verified', 'probe'}
    if not success or not args.quiet:
        print(json.dumps(result, indent=2))
    return 0 if success else 2


if __name__ == '__main__':
    raise SystemExit(main())
