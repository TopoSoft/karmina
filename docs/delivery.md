# Delivery and acceptance

A local preproduction vertical slice is implemented: persistent projects, six
specialist role worksheets, revision history, approval gates, and JSON production
packs. The 2026-11-30 increment adds trusted local MP4/PNG/JPEG import, shot trim
and ordering, immutable cut versions, asynchronous conventional FFmpeg assembly,
playback and MP4 download. See README.md and agents.md for executable scope.
Live agents, AI generation, secure sensitive-media handling and SaaS readiness
remain incomplete. Local assembly is not the complete film-production acceptance.

## 2026-11-30 delivery and research gates

- Delivered: provider-free local editing from existing owned test assets, with
  original preservation, rights acknowledgement, revision conflict checks,
  explicit saved-cut rendering and interrupted-job recovery.
- Delivered next gate: a localized planning-ceiling panel plus tenant-scoped
  atomic reservations and idempotent usage reconciliation in `karmina/budget.py`.
  Approval/history persist, two-tab conflicts preserve edits, overages remain
  visible and block new holds. [Budget acceptance](testing/budget-2026-11-30.md).
  This is not a provider connection, payment authorization or external billing cap.
- Evidence: [local media acceptance](testing/local-media-2026-11-30.md) and
  [independent review](testing/media-review-2026-11-30.md).
- [Model/economics research](research/models-and-resale-2026-11-30.md): shortlist
  and scenario costs, not signed resale rights or verified wholesale discounts.
  Do not advertise below-direct pricing until an identical-workload comparison
  includes retries, storage, fees, support and positive contribution margin.
- [Private-media research](research/private-media-hosting-2026-11-30.md): no cloud
  approval for the exact intimate-media workload. Keep that capability disabled.
- Next integration gate: agree provider scope, retention/rights, secret storage
  and any paid budget before connecting a real provider. Implement the existing
  ohAgent production-process contract rather than inventing an agent engine.
  Then measure a non-sensitive pilot with actual usage and independent output
  review. Open-source local candidates require hardware benchmarks and license
  notices, not an assumption of free inference or universal output suitability.
- Production gates still include identity, private encrypted storage, hardened
  media workers, consent/rights lifecycle, cancellation/deletion, authoritative
  provider-linked usage, support and billing. The local planning ledger does not
  close those production gates. No production deploy or paid activation occurred.

## 1. Local studio skeleton

Choose and document a maintainable stack. Implement project creation, production
mode, localized workspace, reference assets, character sheets, and ordered shots.
Use explicitly labelled fixtures before a provider is connected.

Acceptance: browser checks create and reopen projects in both modes, preserve shot
ordering, and verify English, Latvian, and Russian UI. Authorization tests prove
that one tenant cannot access another tenant's records or media.

## 2. Controlled generation

Evaluate providers, obtain explicit paid-service approval where needed, agree on
secret storage, and implement one adapter with durable asynchronous jobs.

Acceptance: unit/integration tests cover duplicate submissions, concurrent budget
reservations, timeouts, reconciliation, failures, cancellation, and callbacks.
Run a real generation separately from fixture tests and report its actual cost.

## 3. Complete short-film workflow

Implement take selection, a basic timeline, audio, captions, review, and export.

Acceptance: produce a 15–30 second MP4 with at least three shots and a recurring
character for each production mode. Probe output duration and codecs, play the
export, and replace one shot while verifying other selected takes are unchanged.
Have the artist-director assess style fidelity and continuity independently of
technical test results. Record quality limitations rather than hiding them.

## 4. External customer readiness

Implement and test workspace invitations, permission boundaries, billing controls,
retention/deletion, operational monitoring, backups, and restore procedures.
Review provider rights and data handling before real client assets are uploaded.

Acceptance: independent security checks, cross-tenant tests, restore exercise,
usage reconciliation, and a complete client review/export workflow. Production
deployment remains subject to explicit authorization.

## Product usability priorities, added 2026-11-30

These are planned requirements, not implemented capabilities. They adapt useful
patterns observed on the [Neurover public landing page](https://neurover.io/)
on 2026-11-30: connected text/image/video/audio steps, nearby references, a media
library, reusable results, contextual assistance, mobile chat, and pre-run cost
estimates. Only public presentation was reviewed, not paid generation, security,
provider compatibility, or commercial performance. Do not copy its branding,
assets, wording, model claims, or prices. Karmina remains an author-led film
production workflow, not a generic model catalog.

### P0: Make the first project understandable (milestone 1)

- Explain the journey as: describe the story, add references, approve the shots,
  create takes, assemble sound and picture, review, export. Lead with the desired
  result rather than agents, nodes, providers, or internal architecture.
- Provide a guided default view with one obvious next action, progress, and a
  short explanation of what each stage produces. Offer an optional connected
  canvas for advanced users, synchronized with the same project and revisions.
  Understanding a node graph must never be required to finish a film.
- Start from editable templates: a short animated story, a photorealistic scene,
  and a product advertisement. Ask for audience, duration, format, references,
  and budget rather than starting with a model picker. Clearly label examples
  and fixtures; templates must not imply working generation.
- Keep references beside the relevant character, shot, or sound task. Show their
  purpose, ownership/permission, and which revisions depend on them.
- Add one project media library for original drawings, references, storyboards,
  takes, and audio. Preserve provenance and selected versions when reusing an
  asset in another shot or project, subject to ownership and tenant boundaries.

Acceptance: a new director can create and reopen a project in either mode, locate
the next step and attached references without understanding graph terminology,
and explain the intended output. Guided and canvas views must not diverge or lose
edits. Test keyboard operation, narrow screens, and EN/LV/RU labels. Asset features
remain blocked on the relevant privacy and access-control checks.

### P0: Show and control the complete cost (milestone 2)

- Before any paid action, show the selected inputs, output settings, estimate,
  available balance, approved ceiling, and what the price includes. If internal
  credits are used, show their monetary equivalent and conversion basis.
- Separate estimates, reserved funds, actual charges, released reservations,
  and refunds. Account for failed attempts and retries, not only selected takes.
- Require explicit confirmation for a single step or chain. Connecting assets
  must not start generation. Validate input compatibility before submission.
- Show which steps a chain will execute, reuse, or invalidate, with an aggregate
  estimate. Pause for renewed approval if settings or scope exceed authorization.
- Display queued/running/succeeded/failed/cancel-requested states, safe retry,
  and cancellation limitations. A cancel request does not guarantee no charge.

Acceptance: extend milestone 2 tests to cover per-step and whole-chain ceilings,
duplicate confirmations, partial failure, actual-versus-estimated reconciliation,
and no chargeable submission without server-side authorization. Record the full
cost of a real trial, including unsuccessful attempts, separately from mocks.
Do not adopt a competitor's credit ratios or provider claims as validated facts.

### P1: Preserve creative context and successful work (milestones 2 and 3)

- Keep assistance beside the current scene or shot, with visible context and
  references. Suggestions become explicit revisions, never silent edits to
  approved work. Live assistance remains dependent on the agent runtime boundary.
- Let the director generate one step or an approved chain, compare candidate
  takes, select a previous result, and rerun only a chosen step. Preserve history,
  lineage, and the last successful take after failures.
- Track dependencies: changing an approved reference marks affected downstream
  work for review instead of silently regenerating or deleting it. Reapproval
  and budget confirmation precede further paid work.
- Continue a selected image into motion and sound while retaining its source
  references. Integrate with shot order and the timeline, not a disconnected
  canvas that stops before editing and export.
- On mobile web, prioritize guided/chat interaction, references, previews,
  approvals, and budget confirmation. Keep detailed canvas/timeline editing for
  larger screens where appropriate. Native mobile apps remain out of first scope.

Acceptance: in both modes, replace one shot without changing other selected takes,
restore a previous selection, and trace the final cut back to inputs and approved
revisions. Test failure recovery and desktop/mobile state consistency. Complete
the actual MP4 acceptance in milestone 3; a functioning canvas alone is not done.

### P1: Earn trust with evidence and plain explanations (milestones 3 and 4)

- Build real examples showing the brief, permitted source material, storyboard,
  selected takes, final playable cut, elapsed time, and total cost including
  retries. Include an animation and a photorealistic example, with limitations.
- Explain privacy precisely: private storage, permission-checked temporary access,
  provider transfers, retention, deletion, and authorized review sharing. Do not
  promise that only the owner can ever see media when providers process it.
- Explain billing, included usage, expiry, cancellation, refunds, and renewal
  terms before purchase. Validate pricing with real task economics and customer
  feedback; larger plans need a clearly stated benefit beyond a larger number.
- Publish a usable support contact, concise FAQ, and clear separation between
  available features, preview features, and roadmap items. Never market planned
  video generation as already delivered.
- Validate three representative tasks: an animated story, a photorealistic scene,
  and a product advertisement. Record completion, total cost, time to first useful
  result, retries, director-rated quality/continuity, and whether users return to
  make a second project. Establish measured baselines before setting targets.

Acceptance: independently reproduce the published examples, verify their costs
and rights, and test media access across tenants and invited reviewers. Observe
new users completing the intended workflow rather than judging only the landing
page. Production, paid activation, and customer uploads retain existing gates.

### Sequencing and boundaries

Improve explanation and guided local preproduction first. Add references and
library only with safe storage/access controls, then controlled single-step
generation, then chains and take reuse, then film assembly and evidenced customer
onboarding. A node canvas, many model integrations, subscription sales, and a
public template marketplace are not prerequisites for the first complete film.
This roadmap update authorizes no provider activation, purchases, deployment,
secret changes, or implementation beyond documentation.

## Evidence discipline

Record executed commands and results for each implementation milestone. A mock
test does not prove provider compatibility. A successful render does not prove
creative quality. A committed branch does not mean a deployed platform.
