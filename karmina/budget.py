"""Local spend-control accounting, not a payment or provider execution engine.

All amounts are integer micro-USD. A reservation is an accounting hold only.
Unknown provider outcomes must stay reserved until authoritative reconciliation.
"""
from contextlib import closing
import json
import re
from uuid import uuid4

from .studio import StudioError, now

MAX_LIMIT = 1_000_000_000  # Local planning ceiling: USD 1,000.
MAX_ACTUAL = 9_000_000_000_000  # 1,000 holds still sum below JavaScript's safe integer limit.


def integer(value, maximum, positive=False):
    if type(value) is not int or not (1 if positive else 0) <= value <= maximum:
        raise StudioError('invalid_input')
    return value


class BudgetLedger:
    def __init__(self, studio):
        self.studio = studio
        with closing(studio.connect()) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS project_budgets (tenant_id TEXT NOT NULL, project_id TEXT NOT NULL, data TEXT NOT NULL, PRIMARY KEY (tenant_id, project_id))')
            db.execute('CREATE TABLE IF NOT EXISTS budget_holds (tenant_id TEXT NOT NULL, project_id TEXT NOT NULL, id TEXT NOT NULL, request_key TEXT NOT NULL, data TEXT NOT NULL, PRIMARY KEY (tenant_id, project_id, id), UNIQUE (tenant_id, project_id, request_key))')
            db.execute('CREATE TABLE IF NOT EXISTS budget_events (tenant_id TEXT NOT NULL, project_id TEXT NOT NULL, id TEXT NOT NULL, data TEXT NOT NULL, PRIMARY KEY (tenant_id, project_id, id))')

    def _budget(self, db, tenant, project):
        row = db.execute('SELECT data FROM project_budgets WHERE tenant_id=? AND project_id=?', (tenant, project)).fetchone()
        return json.loads(row[0]) if row else {'version': 0, 'limit_microusd': 0}

    def _holds(self, db, tenant, project):
        return [json.loads(row[0]) for row in db.execute('SELECT data FROM budget_holds WHERE tenant_id=? AND project_id=? ORDER BY rowid DESC', (tenant, project))]

    def _summary(self, db, tenant, project):
        budget = self._budget(db, tenant, project)
        holds = self._holds(db, tenant, project)
        reserved = sum(h['estimate_microusd'] for h in holds if h['status'] == 'reserved')
        spent = sum(h['actual_microusd'] for h in holds if h['status'] == 'settled')
        return {**budget, 'currency': 'USD', 'reserved_microusd': reserved,
                'spent_microusd': spent, 'available_microusd': max(0, budget['limit_microusd'] - reserved - spent),
                'over_budget': reserved + spent > budget['limit_microusd'],
                'provider_connected': False, 'mode': 'local_planning_only', 'holds': holds}

    def _event(self, db, tenant, project, kind, **data):
        event = {'id': str(uuid4()), 'kind': kind, 'created_at': now(), **data}
        db.execute('INSERT INTO budget_events VALUES (?, ?, ?, ?)', (tenant, project, event['id'], json.dumps(event)))

    def state(self, tenant, project):
        self.studio.get(tenant, project)
        with closing(self.studio.connect()) as db, db:
            db.execute('BEGIN')
            result = self._summary(db, tenant, project)
            result['events'] = [json.loads(row[0]) for row in db.execute('SELECT data FROM budget_events WHERE tenant_id=? AND project_id=? ORDER BY rowid', (tenant, project))]
            return result

    def approve(self, tenant, project, version, limit_microusd, confirmed):
        self.studio.get(tenant, project)
        integer(version, MAX_ACTUAL)
        integer(limit_microusd, MAX_LIMIT)
        if confirmed is not True:
            raise StudioError('confirmation_required')
        with closing(self.studio.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            current = self._summary(db, tenant, project)
            if version != current['version']:
                raise StudioError('version_conflict', 409)
            if limit_microusd < current['reserved_microusd'] + current['spent_microusd']:
                raise StudioError('budget_below_commitments', 409)
            budget = {'version': version + 1, 'limit_microusd': limit_microusd, 'approved_at': now()}
            db.execute('INSERT INTO project_budgets VALUES (?, ?, ?) ON CONFLICT (tenant_id, project_id) DO UPDATE SET data=excluded.data', (tenant, project, json.dumps(budget)))
            self._event(db, tenant, project, 'approval', **budget)
            result = self._summary(db, tenant, project)
            result['events'] = [json.loads(row[0]) for row in db.execute('SELECT data FROM budget_events WHERE tenant_id=? AND project_id=? ORDER BY rowid', (tenant, project))]
            return result

    def reserve(self, tenant, project, request_key, estimate_microusd, approval_version):
        """Internal future-adapter gate. Reusing the key never submits new work."""
        self.studio.get(tenant, project)
        integer(estimate_microusd, MAX_LIMIT, positive=True)
        integer(approval_version, MAX_ACTUAL, positive=True)
        if not isinstance(request_key, str) or not re.fullmatch(r'[A-Za-z0-9._:-]{1,100}', request_key):
            raise StudioError('invalid_input')
        with closing(self.studio.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            previous = db.execute('SELECT data FROM budget_holds WHERE tenant_id=? AND project_id=? AND request_key=?', (tenant, project, request_key)).fetchone()
            if previous:
                hold = json.loads(previous[0])
                if (hold['estimate_microusd'], hold['approval_version']) != (estimate_microusd, approval_version):
                    raise StudioError('idempotency_conflict', 409)
                return hold
            current = self._summary(db, tenant, project)
            if current['version'] == 0:
                raise StudioError('budget_not_approved', 409)
            if approval_version != current['version']:
                raise StudioError('version_conflict', 409)
            if estimate_microusd > current['available_microusd']:
                raise StudioError('budget_exceeded', 409)
            if len(current['holds']) >= 1000:
                raise StudioError('storage_limit', 413)
            hold = {'id': str(uuid4()), 'request_key': request_key, 'approval_version': approval_version,
                    'estimate_microusd': estimate_microusd, 'status': 'reserved', 'created_at': now()}
            db.execute('INSERT INTO budget_holds VALUES (?, ?, ?, ?, ?)', (tenant, project, hold['id'], request_key, json.dumps(hold)))
            self._event(db, tenant, project, 'reservation', hold_id=hold['id'], amount_microusd=estimate_microusd)
            return hold

    def _finish(self, tenant, project, hold_id, actual_microusd):
        self.studio.get(tenant, project)
        if not isinstance(hold_id, str):
            raise StudioError('invalid_input')
        status = 'released' if actual_microusd is None else 'settled'
        with closing(self.studio.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT data FROM budget_holds WHERE tenant_id=? AND project_id=? AND id=?', (tenant, project, hold_id)).fetchone()
            if not row:
                raise StudioError('not_found', 404)
            hold = json.loads(row[0])
            if hold['status'] == status:
                if status == 'settled' and hold['actual_microusd'] != actual_microusd:
                    raise StudioError('idempotency_conflict', 409)
                return hold
            if hold['status'] != 'reserved':
                raise StudioError('invalid_transition', 409)
            hold.update(status=status, finished_at=now())
            if actual_microusd is not None:
                # Record authoritative overage rather than hiding a real bill.
                hold['actual_microusd'] = actual_microusd
            db.execute('UPDATE budget_holds SET data=? WHERE tenant_id=? AND project_id=? AND id=?', (json.dumps(hold), tenant, project, hold_id))
            self._event(db, tenant, project, status, hold_id=hold_id,
                        amount_microusd=hold['estimate_microusd'] if actual_microusd is None else actual_microusd)
            return hold

    def settle(self, tenant, project, hold_id, actual_microusd):
        """Internal authoritative reconciliation. Not exposed as a browser write."""
        integer(actual_microusd, MAX_ACTUAL)
        return self._finish(tenant, project, hold_id, actual_microusd)

    def release(self, tenant, project, hold_id):
        """Only use when submission did not happen or zero charge is confirmed.

        A timeout/cancellation request is not evidence that a provider charged zero.
        This method does not itself cancel any external operation.
        """
        return self._finish(tenant, project, hold_id, None)
