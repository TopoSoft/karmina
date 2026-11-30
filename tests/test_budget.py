"""Spend-control gate tests. No provider, payment or generation simulation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from karmina.studio import Studio, StudioError
from karmina.budget import BudgetLedger


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.studio = Studio(Path(self.tmp.name) / 'studio.sqlite3')
        self.project = self.studio.create('alice', {'title': 'Budget', 'brief': 'Own test film', 'mode': 'animation', 'language': 'en'})['id']
        self.ledger = BudgetLedger(self.studio)

    def tearDown(self):
        self.tmp.cleanup()

    def approve(self, amount=1_000_000, version=0):
        return self.ledger.approve('alice', self.project, version, amount, True)

    def reserve(self, key='job-1', amount=400_000, version=1):
        return self.ledger.reserve('alice', self.project, key, amount, version)

    def test_explicit_versioned_approval_and_integer_currency(self):
        state = self.ledger.state('alice', self.project)
        self.assertEqual(state['currency'], 'USD')
        self.assertEqual(state['limit_microusd'], 0)
        with self.assertRaisesRegex(StudioError, 'budget_not_approved'):
            self.reserve()
        for amount in [True, -1, 0.1, '100', 1_000_000_001]:
            with self.assertRaisesRegex(StudioError, 'invalid_input'):
                self.approve(amount)
        with self.assertRaisesRegex(StudioError, 'confirmation_required'):
            self.ledger.approve('alice', self.project, 0, 100, False)
        approved = self.approve()
        self.assertEqual(approved['version'], 1)
        self.assertFalse(approved['provider_connected'])
        with self.assertRaisesRegex(StudioError, 'version_conflict'):
            self.approve(200, 0)
        self.assertEqual(self.ledger.state('alice', self.project)['events'][0]['kind'], 'approval')

    def test_concurrent_reservations_cannot_overspend(self):
        self.approve(600_000)
        def attempt(key):
            try:
                return self.reserve(key, 400_000)['status']
            except StudioError as error:
                return error.code
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, ['one', 'two']))
        self.assertCountEqual(results, ['reserved', 'budget_exceeded'])
        state = self.ledger.state('alice', self.project)
        self.assertEqual(state['reserved_microusd'], 400_000)
        self.assertEqual(state['available_microusd'], 200_000)

    def test_idempotent_reservation_settlement_and_conflicts(self):
        self.approve()
        hold = self.reserve()
        self.assertEqual(hold, self.reserve())
        with self.assertRaisesRegex(StudioError, 'idempotency_conflict'):
            self.reserve(amount=300_000)
        result = self.ledger.settle('alice', self.project, hold['id'], 250_000)
        self.assertEqual(result, self.ledger.settle('alice', self.project, hold['id'], 250_000))
        with self.assertRaisesRegex(StudioError, 'idempotency_conflict'):
            self.ledger.settle('alice', self.project, hold['id'], 100)
        state = self.ledger.state('alice', self.project)
        self.assertEqual((state['spent_microusd'], state['reserved_microusd'], state['available_microusd']), (250_000, 0, 750_000))
        self.assertEqual(len(state['events']), 3)
        self.assertEqual(self.ledger.reserve('alice', self.project, 'job-1', 400_000, 1)['status'], 'settled')

    def test_release_is_idempotent_and_cannot_erase_known_spend(self):
        self.approve()
        hold = self.reserve()
        result = self.ledger.release('alice', self.project, hold['id'])
        self.assertEqual(result, self.ledger.release('alice', self.project, hold['id']))
        self.assertEqual(self.ledger.state('alice', self.project)['events'][-1]['amount_microusd'], 400_000)
        with self.assertRaisesRegex(StudioError, 'invalid_transition'):
            self.ledger.settle('alice', self.project, hold['id'], 0)
        second = self.reserve('job-2')
        self.ledger.settle('alice', self.project, second['id'], 1)
        with self.assertRaisesRegex(StudioError, 'invalid_transition'):
            self.ledger.release('alice', self.project, second['id'])
        self.assertEqual(self.ledger.state('alice', self.project)['spent_microusd'], 1)

    def test_overrun_is_recorded_and_blocks_more_reservations(self):
        self.approve(500_000)
        hold = self.reserve()
        self.ledger.settle('alice', self.project, hold['id'], 600_000)
        state = self.ledger.state('alice', self.project)
        self.assertTrue(state['over_budget'])
        self.assertEqual(state['spent_microusd'], 600_000)
        self.assertEqual(state['available_microusd'], 0)
        with self.assertRaisesRegex(StudioError, 'budget_exceeded'):
            self.reserve('new', 1)
        with self.assertRaisesRegex(StudioError, 'budget_below_commitments'):
            self.approve(100_000, 1)
        self.approve(700_000, 1)
        self.assertFalse(self.ledger.state('alice', self.project)['over_budget'])

    def test_duplicate_concurrency_and_independent_accounting_model(self):
        self.approve(1_000_000)
        with ThreadPoolExecutor(max_workers=8) as pool:
            holds = list(pool.map(lambda _: self.reserve('same', 1_000), range(16)))
        self.assertEqual(len({h['id'] for h in holds}), 1)
        self.assertEqual(len(self.ledger.state('alice', self.project)['events']), 2)
        expected_spent, expected_reserved = 0, 1_000
        for index in range(30):
            estimate = (index + 1) * 100
            hold = self.reserve('model-' + str(index), estimate)
            if index % 3 == 0:
                self.ledger.release('alice', self.project, hold['id'])
            elif index % 3 == 1:
                actual = estimate + 10
                self.ledger.settle('alice', self.project, hold['id'], actual)
                expected_spent += actual
            else:
                expected_reserved += estimate
            snapshot = BudgetLedger(Studio(self.studio.path)).state('alice', self.project)
            self.assertEqual(snapshot['spent_microusd'], expected_spent)
            self.assertEqual(snapshot['reserved_microusd'], expected_reserved)
            self.assertEqual(snapshot['available_microusd'] + expected_reserved + expected_spent, 1_000_000)
        for invalid in [True, -1, 0.1, float('nan'), '100']:
            with self.assertRaisesRegex(StudioError, 'invalid_input'):
                self.ledger.settle('alice', self.project, holds[0]['id'], invalid)

    def test_scope_persistence_and_reapproval_do_not_reset_usage(self):
        self.approve()
        hold = self.reserve()
        other = self.studio.create('alice', {'title': 'Other', 'brief': 'Separate', 'mode': 'animation', 'language': 'en'})['id']
        for tenant, project in [('bob', self.project), ('alice', other)]:
            with self.assertRaisesRegex(StudioError, 'not_found'):
                self.ledger.settle(tenant, project, hold['id'], 1)
        with self.assertRaisesRegex(StudioError, 'budget_below_commitments'):
            self.approve(100, 1)
        self.approve(500_000, 1)
        with self.assertRaisesRegex(StudioError, 'version_conflict'):
            self.reserve('new', 1, 1)
        restarted = BudgetLedger(Studio(self.studio.path))
        self.assertEqual(restarted.state('alice', self.project)['reserved_microusd'], 400_000)
        self.assertEqual(restarted.state('alice', other)['reserved_microusd'], 0)


if __name__ == '__main__':
    unittest.main()
