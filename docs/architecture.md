# Proposed architecture

The long-term design below is not a deployed system. The current local slice uses
Python's standard-library HTTP server, SQLite snapshots, and browser JavaScript.
It implements project/artifact/approval boundaries plus conventional local
MP4/PNG/JPEG import, versioned cuts and asynchronous FFmpeg MP4 assembly, not AI
media generation or SaaS authentication. See agents.md for its relationship to ohAgent.

## Implemented local media boundary

`karmina/media.py` stores tenant/project-scoped metadata in SQLite and binary media
in private generated directories beside the database. Original filenames are
metadata, never filesystem paths. Cut snapshots pin immutable asset IDs and edits.
One bounded worker assembles 720p24 H.264/AAC outputs, preserving source sound and
padding silent intervals. HTTP playback supports byte ranges. Imports and renders
are serialized. An advisory directory lock excludes a second process. Startup
fails interrupted jobs and reconciles generated orphan files without rerunning
paid or local work. No provider credentials or submissions exist.

The 1 GiB project admission check includes derivatives, but rendering can have
additional temporary overhead under per-file/process limits. This Linux prototype
is trusted-file-only: no decoder sandbox, encryption, user authentication, secure
deletion or production storage guarantees. Never expose it publicly or use it for
intimate/client-confidential media. UI rights confirmation is not legal clearance.
Local assembly does not fulfill the future generation, take comparison, budget
ledger, cancellation, multi-user isolation or independent quality-review milestones.

Production technology and model providers have not been selected. Evaluate current
APIs, commercial rights, data retention, regional availability, and pricing before
selection.

## Implemented local budget boundary

`karmina/budget.py` stores versioned project ceilings, idempotent holds and an
append-only decision/event history. All values use integer micro-USD. SQLite
`BEGIN IMMEDIATE` serializes approval, reservation and reconciliation so parallel
holds cannot both consume the same available amount. Reapproval cannot lower the
limit below known spend plus active holds. Repeated reservation keys with altered
amounts or approval versions fail. Repeated identical settlements are no-ops.

The local browser can read a budget and explicitly save a planning ceiling. It
cannot reserve, release or settle usage through HTTP. Internal methods are for a
future trusted provider adapter. An actual overage is recorded, never hidden by
rejecting the reconciliation, and blocks further holds. Unknown external outcomes
must remain reserved. A cancellation request or timeout is not proof of no charge.

This ledger is not connected to a provider, payment system or ohAgent. It does not
constitute funding, authorization to activate services or a production hard cap on
external billing. Future integration still needs pinned job/payload identities,
authoritative usage receipts, durable submissions/retries, cancellation and late
charge/refund correction workflows. See testing/budget-2026-11-30.md.

## Components

- **Web studio:** localized project workspace, storyboard editor, take comparison,
  review, and basic timeline.
- **Application API:** identity integration, tenant authorization, projects,
  revisions, signed asset access, and budget approvals.
- **Relational database:** authoritative project metadata, immutable revisions,
  job state, permissions, approvals, and usage ledger.
- **Private object storage:** original drawings, reference images, generated
  media, audio, and exports. Never store binary media in database rows.
- **Job queue and workers:** provider submissions, reconciliation, media probing,
  transcoding, and export rendering outside request lifetimes.
- **Provider adapters:** separate text, image, video, speech, and music capabilities.
  Do not assume providers support identical controls or output formats.

Start as a modular application with separate worker processes, not a fleet of
microservices. Keep rendering workloads independent from interactive API latency.

## Core records

Every tenant-owned record includes tenant_id, an opaque identifier, timestamps,
and a creator where applicable. Parent-child references must preserve tenant scope.

| Record | Responsibility |
| --- | --- |
| Tenant / Membership | Workspace and owner, editor, or reviewer role |
| Project | Production mode, brief, settings, and lifecycle |
| Asset / RightsDeclaration | Private object metadata, source, and permission record |
| Character / CharacterRevision | Identity, style, voice, and reference assets |
| ScriptRevision | Immutable script snapshot with parent revision |
| Scene / Shot / ShotRevision | Ordering, duration, camera, references, and instructions |
| GenerationJob / Take | Execution state and candidate media for a shot revision |
| BudgetApproval / UsageEntry | Authorized limit, reserved spend, and reconciled usage |
| CutRevision | Ordered selected takes, audio tracks, and captions |
| Review / Comment / Approval | Feedback attached to an exact revision |
| ExportJob / Export | Versioned render and downloadable output |

Changing a shot creates a new revision. It does not mutate already approved cuts.
An export references an immutable cut and pinned media versions.

## Generation lifecycle

queued → submitting → running → succeeded | failed | cancelled

Submission timeouts with unknown provider outcome enter reconciliation rather
than automatic resubmission. Cancellation may stop local work without reversing
provider charges. Preserve provider job IDs and usage evidence.

Before enqueueing, atomically reserve against an approved tenant/project budget.
Require idempotency keys, worker leases, bounded retries, and duplicate webhook
handling. Reconcile reservations and actual costs without double charging.
Changing prompts, references, or provider parameters requires a new request.

## Security and media boundaries

- Derive tenant scope from authenticated membership, not trusted request fields.
- Authorize every asset read, job lookup, export, and review action.
- Use short-lived signed media access and private storage objects.
- Verify provider callbacks and bind them to the stored job and tenant.
- Validate upload size, signatures, dimensions, and duration. Treat originals as
  untrusted. Sandbox media processing with resource limits.
- Redact credentials and private media URLs from logs.
- Keep provider secrets server-side. Secret storage is an explicit user decision.
- Deletion must cover derivatives and document any provider retention limitation.

## Provider selection gate

Use the same original character references and three-shot scripts to evaluate
animation and photorealistic candidates. Measure identity drift, editability,
latency, failed-job charges, cost per accepted second, and export compatibility.
No provider integration should imply guaranteed cinematic quality or zero drift.
