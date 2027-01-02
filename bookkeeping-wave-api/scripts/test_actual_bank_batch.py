import unittest
from actual_bank_batch import verify
from actual_wave_preflight import Blocked


def acct(key, time, status='ok'):
    return dict(id=key, lastSync=time, status=status)


class BankBatchTests(unittest.TestCase):
    def setUp(self):
        self.before = dict(accounts=[acct('a', 100), acct('b', 90)], batchErrors=0)

    def test_all_verified(self):
        result = verify(self.before, dict(accounts=[acct('b', 200), acct('a', 201)]), 199, 202)
        self.assertEqual((result['status'], result['accounts'], result['verified']), ('verified', 2, 2))
        self.assertNotIn('id', result)

    def test_partial_remains_failure(self):
        result = verify(self.before, dict(accounts=[acct('a', 202), acct('b', 90, 'reauth-required')]), 199, 203)
        self.assertEqual((result['status'], result['verified']), ('partial_or_failed', 1))
        self.assertEqual(result['unverified_by_reason'], {'reauth-required': 1})

    def test_old_success_cannot_pass(self):
        result = verify(self.before, dict(accounts=[acct('a', 100), acct('b', 90)]), 199, 203)
        self.assertEqual(result['unverified_by_reason'], {'sync-time-not-advanced': 2})

    def test_batch_error_cannot_be_masked_by_account_status(self):
        self.before['batchErrors'] = 1
        result = verify(self.before, dict(accounts=[acct('a', 200), acct('b', 201)]), 199, 203)
        self.assertEqual(result['status'], 'partial_or_failed')

    def test_changed_or_duplicate_set_blocks(self):
        for accounts in ([acct('a', 200)], [acct('a', 200), acct('b', 201), acct('b', 201)]):
            with self.subTest(accounts=accounts), self.assertRaises(Blocked):
                verify(self.before, dict(accounts=accounts), 199, 203)


if __name__ == '__main__':
    unittest.main()
