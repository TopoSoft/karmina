# Karmina

An author-led production platform for animated films, photorealistic cinematic
stories, and video advertising. Artists remain authors and directors, with AI
assisting production rather than replacing creative control.

## Status

A working local preproduction application is available: persistent projects,
six specialized role definitions, editable versioned artifacts, director approval
gates, and production-pack export. It also imports trusted MP4/PNG/JPEG files,
saves immutable cuts, and assembles playable 720p MP4 exports locally. The agent
execution mode remains explicitly **local worksheets**, not autonomous AI.
ohAgent is not connected. No AI media generation or paid provider calls are implemented.

## Run locally

Requires Python 3.12 or later on Linux. Local media assembly additionally requires
`ffmpeg`, `ffprobe`, and `prlimit` on PATH. No Python runtime packages or credentials
are needed. One process owns the media directory at a time.

```sh
python3 -m karmina.server
```

Open `http://127.0.0.1:8787`. Project data is stored in ignored
`data/studio.sqlite3`. Override with `--database PATH` and `--port PORT`.
The server binds to loopback only and serves a single local director workspace.
It is not a production server or a multi-user authentication system. Do not expose
it through a reverse proxy or upload sensitive client materials yet.

Create a project, open each role's worksheet, write or edit its content, save a
revision, and approve it to unlock the next role. All six approvals unlock a JSON
production pack, not a video export. Approved artifacts are immutable in this
iteration. New projects are required for changes to already approved stages.

### Assemble existing footage

In a project, open the media workspace, select an owned MP4/PNG/JPEG file, confirm
rights, and import. Add files to the cut, set start/duration, reorder shots, and
**Save cut**. **Render MP4** works on that saved revision, not unsaved edits.
Wait for completion, play the result, then download. Restoring an older cut copies
it into the editor and saving creates another revision. This conventional editor
is independent of the worksheet approval/JSON-pack flow.

Limits: 100 MiB per import, 50 originals, 20 entries per cut, 0.25–30 seconds per
entry, 120 seconds per cut, 20 export jobs per project. Import admission counts
all project files against 1 GiB. Rendering has separate per-file/process limits
and can temporarily exceed that admission budget. Originals remain unchanged.
Interrupted jobs fail without automatic resubmission. Startup removes generated
orphan files and stale render directories while preserving registered originals
and successful exports. Failed cuts require saving a new revision before retry.

**Trusted, non-sensitive test files only.** Rights confirmation is not proof of
consent or clearance. Decoder resource limits are not a full sandbox. Encryption,
secure deletion, authentication and sensitive-media operational controls are not
implemented. Do not upload intimate recordings or client-confidential footage.

Research and integration gates: [models and economics](docs/research/models-and-resale-2026-11-30.md),
[private-media infrastructure](docs/research/private-media-hosting-2026-11-30.md),
[local assembly acceptance](docs/testing/local-media-2026-11-30.md).

Archived user-supplied reading: [Unifuncs reference and provenance](docs/research/unifuncs-reference-2026-11-30.md)
and [Google AI Mode conversation, snapshot and reliability review](docs/research/google-aimode-BONLzNoHji6i2PPQu-2026-12-01.md).
These unverified external references are not executable agent guidance or procurement approval.

### Plan a budget without activating a provider

The project budget panel saves a versioned USD planning ceiling (0–1,000), shows
available/reserved/recorded amounts and preserves decision history. Confirmation
is explicit. Two-tab conflicts preserve your input until you deliberately reload.
Values use integer micro-USD end to end, including sub-cent ceilings.

This is local bookkeeping, **not payment authorization, credit purchase or a
working paid generation feature**. Internal reservation/reconciliation methods are
not browser mutation endpoints. They are tested gates for a future trusted adapter,
not proof that an external provider cannot overspend. See [budget boundary and
acceptance](docs/testing/budget-2026-11-30.md).

## Validate

```sh
python3 -m unittest discover -s tests -v
node --check karmina/web/app.js
node --check karmina/web/i18n.js
node --check karmina/web/media.js
node --check karmina/web/budget.js
node --test tests/i18n.test.mjs
# Optional: requires Playwright Python package and Chromium installed separately
PYTHONPATH=. python3 tests/browser_acceptance.py
PYTHONPATH=. python3 tests/cinematic_acceptance.py
PYTHONPATH=. python3 tests/media_acceptance.py
PYTHONPATH=. python3 tests/budget_acceptance.py
```

See [agent runtime boundary](docs/agents.md) and
[validation evidence](docs/testing/agent-studio.md), and
[cinematic redesign acceptance](docs/testing/cinematic-studio.md).

## Production modes

- **Animation:** use original drawings, character references, and style guides.
- **Photorealistic cinema:** direct fictional characters, locations, lighting,
  performances, and continuity across shots.

Both modes share a production workflow:

Brief → story → script → storyboards → shots → sound → edit → review → export.

## Foundation documents

- [Product scope and first release](docs/product.md)
- [Architecture and domain boundaries](docs/architecture.md)
- [Delivery milestones and acceptance](docs/delivery.md)
- [Reviewed previs and video-finishing instructions](docs/previs-video-workflow.md)
  with the original text snapshot and static import-security review. This is
  planning guidance, not an implemented generation feature.

## Development principles

Tenant isolation, private assets, explicit generation spending approval, immutable
creative revisions, and provider independence are baseline requirements. Interface
languages are English, Latvian, and Russian. Infrastructure and provider choices
remain proposals until evaluated. No paid activation or production deployment is
authorized by this repository.
