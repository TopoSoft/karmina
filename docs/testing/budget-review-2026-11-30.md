# Independent planning-budget review, 2026-11-30

## Scope and verdict

Reviewed `AGENTS.md`, `README.md`, `karmina/budget.py`, budget routes and request guards in `karmina/server.py`, `karmina/web/budget.js`, its `app.js`/HTML integration, `tests/test_budget.py`, `tests/test_http.py`, and `tests/budget_acceptance.py`. Review ran on the dirty `feat/cinematic-studio` working tree. This is local planning accounting, not production billing, provider execution, payments, or a production authorization review.

**Verdict:** no high- or medium-severity defect identified in the scoped accounting paths. One independently reproduced low-severity UI defect remains. Focused accounting/HTTP tests and real Chromium acceptance pass on the subsequently observed working tree. The tree changed concurrently during review, so this is not acceptance of an immutable commit.

## Finding: low severity, stale conflict error remains after successful recovery

**Locations:** `karmina/web/budget.js`, `execute()` and `accept()`; `karmina/web/app.js:22,31-37`.

Budget operations report errors through the shared `error()` function but never clear the error banner on a later successful reload/save. The main application's separate `execute()` clears it, but budget operations do not use that wrapper.

**Independent real-browser reproduction:**

1. Open a new project with budget version 0.
2. Approve USD 1 through a separate local HTTP request, leaving the page stale.
3. Submit USD 2 in the page with explicit confirmation. The expected version conflict appears.
4. Accept the reload/discard prompt, reload the budget, then successfully approve USD 3.
5. The status says `Planning ceiling saved`, while the visible error still says `Project changed. Preserve your text and reload.`

The independent Playwright check printed `After successful save, stale error visible: True`. This can mislead a director into thinking a completed approval failed or requires another reload. It does not duplicate reservations or bypass the ceiling. Recommended follow-up: clear budget-operation errors on successful recovery, ideally with error ownership so unrelated errors are not accidentally hidden. Add an assertion to the existing two-tab acceptance scenario that the recovered conflict banner is gone. No implementation was changed by this reviewer.

## Accounting observations and evidence

### Atomic limit enforcement

`approve()`, `reserve()`, and `_finish()` use `BEGIN IMMEDIATE` and commit the state mutation and audit event in the same SQLite transaction. Reservation reads, availability comparison, and insert are under that write lock. Approval cannot lower the ceiling below existing reserved plus spent amounts. `state()` explicitly begins a read transaction, keeping its budget, holds, and events within one snapshot.

Executed tests include competing 400,000-micro-USD reservations against a 600,000 ceiling, with exactly one admitted, plus 16 duplicate submissions using eight workers, resulting in one hold and one reservation event. These are bounded thread-level checks, not a long-running or multi-process contention proof.

### Retries and reconciliation

Reservation idempotency is scoped by `(tenant_id, project_id, request_key)` and compares both estimate and approval version. A retry retrieves the original hold even after settlement, rather than creating another reservation. Changed payloads conflict. Same-result settlement/release retries do not duplicate events; contradictory final transitions are rejected.

Authoritative settlement above the estimate is intentionally recorded. Summaries include the full actual amount, expose `over_budget`, clamp availability to zero, and reject new positive reservations. The overrun test also checks that reapproval does not conceal commitments. Release cannot erase known settled spend. The current final-state model does not support correcting an already-settled actual amount, so future adapters must supply a genuinely authoritative final value rather than a provisional charge. No adapter exists here.

There is no approval-request idempotency key: replaying a successfully committed approval with its old version conflicts. This is safe against duplicate accounting, but a response-loss recovery requires reload rather than transparent replay. Browser response-loss recovery was not exercised.

### Cross-tenant and project references

Every public ledger operation verifies project ownership through `Studio.get(tenant, project)`. Budget, hold, and event SQL predicates include both tenant and project. `_finish()` additionally matches the hold ID. Executed tests reject a foreign tenant and a different owned project referencing an existing hold, and verify independent project accounting and restart persistence.

HTTP deliberately uses the fixed `local-director` tenant. The budget approval route rejects extra keys, including `tenant_id`; foreign/missing project references return 404. Reservation, settlement, and release browser routes return 404. Host/origin/cross-site guards are tested. This is not authenticated multi-user tenant isolation, and should not be represented as such.

### Integer amounts

`integer()` requires exact Python `int`, rejecting booleans, fractional values, strings, negatives, and NaN. Reservations require positive amounts. Limits are capped at 1,000,000,000 micro-USD, settlement at 9,000,000,000,000, and holds at 1,000 per project. The maximum summed actual amount is 9,000,000,000,000,000, below JavaScript's maximum safe integer of 9,007,199,254,740,991.

The browser converts validated decimal strings to integer micros by splitting whole and fractional portions, rather than rounding a binary floating-point USD multiplication. Existing acceptance passed both cents and a six-decimal amount. This review did not execute all boundary values or exhaust the 1,000-hold cap.

### Stale state and unsaved edits

Approval carries the displayed budget version, preventing silent last-writer-wins changes. On conflict, the draft input remains intact. Reload asks before discarding a changed ceiling. Pending operations disable the form and reload button. Initial project loads use a token to ignore obsolete responses. App integration includes budget dirty/pending state in navigation checks and dirty state in `beforeunload`.

The browser acceptance executed two-tab conflict/recovery, retained unsaved edits after a dismissed reload prompt, discarded them only after confirmation, checked delayed-save disabling, persistence, audit history, and six-decimal input. It also checked EN/LV/RU layouts at 320, 390, 768, and 1440 pixels. Native back/forward navigation and browser termination during an in-flight save were not independently exercised.

## Validation and concurrent-change caveat

- First `python -m unittest tests.test_budget tests.test_http -v`: **9 passed, 1 failed**, about 2.94 seconds. The release audit event contained `None`, while the concurrently updated test expected the released estimate, 400,000.
- Subsequent source inspection showed `_finish()` changed to record the estimate for releases (`budget.py:132-133`). This was an external/concurrent modification, not a reviewer edit.
- Rerun of the same command: **10 passed**, about 2.83 seconds. The release audit regression is therefore **resolved in the subsequently observed tree**, not an open finding.
- `python -m tests.budget_acceptance`: **passed** using real Chromium against a temporary loopback server.
- Independent Chromium stale-conflict recovery check: **reproduced the low-severity finding** after a confirmed successful save.

Temporary databases and browser instances were context-managed and servers shut down. No provider, payment, credential access, service activation, external research, commit, push, or spawned worker was used. Only this review report was intentionally written. No full repository suite, crash-injection test, production billing test, or paid-provider integration was run. Requested/resolved worker route was supplied as `openai:gpt-6.1-sol`; this review did not perform a separate catalog or billing verification.
