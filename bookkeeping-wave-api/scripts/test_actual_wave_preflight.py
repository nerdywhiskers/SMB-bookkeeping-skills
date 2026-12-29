import argparse
from datetime import date
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import actual_wave_preflight as worker


class CronTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        base = Path(self.work.name)
        self.cfg = {'work_dir': base, 'output_dir': base / 'out', 'adapter': 'fixture'}
        self.args = argparse.Namespace(start=date(2026, 11, 1), through=date(2026, 11, 30), dry_run=False)
        self.adapter = Mock()
        self.adapter.STATE = base / 'state.json'
        self.adapter.STATE.touch()
        self.adapter.load_state.return_value = {'uploaded_keys': ['known']}
        self.adapter.build_payload.side_effect = lambda row, accounts: {'upload_key': worker.key_for(row)}
        self.adapter.upload.return_value = {'didSucceed': True, 'transaction': {'id': 'fixture'}}
        self.before = dict(account_id='checking', group_id='budget', status='ok', last_sync=1, latest='2026-10-26', rows=[])
        self.after = {**self.before, 'last_sync': 2}

    def execute(self):
        with (patch.object(worker, 'load_adapter', return_value=self.adapter),
              patch.object(worker, 'snapshot', side_effect=[self.before, self.after]),
              patch.object(worker, 'sync_bank') as sync,
              patch.object(worker.time, 'time_ns', return_value=2_000_000)):
            result = worker.run(self.cfg, self.args)
            self.assertEqual(sync.call_count, 0 if self.args.dry_run else 1)
            return result

    def test_fresh_but_quiet(self):
        self.assertEqual(self.execute()['status'], 'no_new_transactions')
        self.adapter.wave_accounts.assert_not_called()
        self.adapter.upload.assert_not_called()

    def test_already_uploaded_is_quiet(self):
        self.after['rows'] = [{'actual_transaction_id': 'known', 'financial_id': ''}]
        self.assertEqual(self.execute()['already_uploaded'], 1)
        self.adapter.upload.assert_not_called()

    def test_stale_even_if_rows_exist(self):
        self.after.update(last_sync=1, rows=[{'actual_transaction_id': 'new', 'financial_id': ''}])
        with self.assertRaisesRegex(worker.Blocked, 'could not be verified'):
            self.execute()
        self.adapter.upload.assert_not_called()

    def test_failed_provider_status(self):
        self.after['status'] = 'error'
        with self.assertRaises(worker.Blocked):
            self.execute()
        self.adapter.upload.assert_not_called()

    def test_pending_uploaded_and_checkpointed(self):
        self.after['rows'] = [{'actual_transaction_id': 'new', 'financial_id': ''}]
        self.assertEqual(self.execute()['created'], 1)
        self.adapter.save_state.assert_called_once_with({'uploaded_keys': ['known', 'new']})

    def test_unconfirmed_write_stops_batch(self):
        self.after['rows'] = [{'actual_transaction_id': key, 'financial_id': ''} for key in ('a', 'b')]
        self.adapter.upload.return_value = {'didSucceed': True, 'transaction': None}
        self.assertEqual(self.execute()['status'], 'upload_error')
        self.adapter.upload.assert_called_once()
        self.adapter.save_state.assert_not_called()

    def test_backfill_dry_run_has_no_external_calls(self):
        self.args.dry_run = True
        self.before['rows'] = [{'actual_transaction_id': 'new', 'financial_id': ''}]
        result = self.execute()
        self.assertEqual(result['pending'], 1)
        self.assertFalse(result['bank_refresh_verified'])
        self.adapter.wave_accounts.assert_not_called()
        self.adapter.upload.assert_not_called()

    def test_duplicate_keys_block(self):
        self.after['rows'] = [{'actual_transaction_id': key, 'financial_id': 'collision'} for key in ('a', 'b')]
        with self.assertRaisesRegex(worker.Blocked, 'duplicate'):
            self.execute()
        self.adapter.upload.assert_not_called()


    def test_dotenv_credential_is_literal(self):
        path = Path(self.work.name) / 'actual.env'
        path.write_text("# fixture\nexport ACTUAL_PASSWORD='literal $HOME # text'\n")
        path.chmod(0o600)
        self.assertEqual(worker.actual_password({'actual_password_file': path}), 'literal $HOME # text')

    def test_dotenv_credential_rejects_duplicates(self):
        path = Path(self.work.name) / 'actual.env'
        path.write_text('ACTUAL_PASSWORD=one\nACTUAL_PASSWORD=two\n')
        path.chmod(0o600)
        with self.assertRaisesRegex(worker.Blocked, 'one ACTUAL_PASSWORD'):
            worker.actual_password({'actual_password_file': path})


if __name__ == '__main__':
    unittest.main()
