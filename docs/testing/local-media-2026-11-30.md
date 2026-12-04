# Local media assembly acceptance, 2026-11-30

## Delivered scope

Karmina now imports owned trusted MP4/PNG/JPEG files, edits ordered timed cuts,
saves immutable revisions, renders saved cuts with local FFmpeg, plays the result
and downloads MP4. Sources remain unchanged. The UI supports EN/LV/RU and narrow
screens. This is conventional assembly, not AI generation or a complete SaaS.
The six role worksheets and their JSON pack remain a separate workflow.

Implementation: `karmina/media.py`, media HTTP routes in `karmina/server.py`,
`karmina/web/media.js`, `media-i18n.js`, `media.css`, and workspace integration.
No external provider calls, user intimate-media uploads, purchases, credential
changes or production deployments occurred.

## Executed acceptance

- `python3 -m unittest discover -s tests -v`: **18 tests passed**.
- `node --check karmina/web/app.js`, `i18n.js`, and `media.js`: passed.
- `node --test tests/i18n.test.mjs`: **2 tests passed**, identical nonempty locale
  keys and static-label translation coverage.
- `PYTHONPATH=. python3 tests/media_acceptance.py`: passed against a real local
  HTTP server, SQLite and FFmpeg. Created a synthetic owned test clip, imported
  it, trimmed, saved, rendered, decoded/played in Chromium and reopened persisted
  state. Verified EN/LV/RU at 320/390/768/1440 pixels without overflow or page errors.
- `PYTHONPATH=. python3 tests/browser_acceptance.py`: passed existing project,
  approval, immutable artifact, JSON download and locale regressions.
- `PYTHONPATH=. python3 tests/cinematic_acceptance.py`: passed existing artwork,
  modes, role dialogs, routing, persistence, responsive and reduced-motion checks.
- `git diff --check`: passed.

Domain tests use real media, not provider mocks: H.264/AAC output probing, full
FFmpeg decode, green/red/green frame sampling across image/video/image segments,
source-audio and injected silence, old-cut pinning, tenant/project denial,
rights/signature/path/size validation, optimistic revision conflict, idempotent
job lookup, failed decoder cleanup and failed render preservation.
HTTP tests exercise raw upload, origin rejection, byte ranges, private file access,
cut persistence, asynchronous render and successful MP4 download.

Python statement coverage was measured with the standard-library trace tool:

```sh
python3 -m trace --count --missing --summary --coverdir coverage \
  --module unittest discover -s tests -v
```

`karmina.media`: **250/273 executable lines, 91.6%**. This is statement coverage,
not branch coverage or JavaScript coverage. Generated trace artifacts are ignored
and not part of the application deliverable.

## Independent review and corrections

The [independent review](media-review-2026-11-30.md) examined implementation
`7f177fd` and found four defects. Its original findings are retained unchanged.
Coordinator corrections were independently checked through the following paths:

1. **Short audio disappearing after trimming:** reproduced with a real three-second
   video containing only 0.3 seconds of tone. A cut starting after that tone and
   then returning to its beginning previously produced a video-only export.
   Every segment now mixes an explicit full-length silent stereo track, and final
   validation requires audio. Regression decodes the later interval to PCM and
   asserts non-silent samples, not merely an AAC codec declaration.
2. **Edits during save discarded:** inputs and mutation controls lock synchronously
   during save/reload operations. A delayed real save request in Chromium verifies
   duration input disabled during the pending request and enabled after persistence.
3. **Polling destroys playback/focus:** unchanged source/export nodes and editing
   inputs are preserved. A synthetic queued status added to a real media response
   exercises multiple poll cycles, asserting successful-video node identity,
   input identity and focus. This timing probe is synthetic, not a claim that the
   extra queued job was rendered. The primary export path is real.
4. **Interrupted derivatives retained:** exclusive OS advisory ownership prevents
   startup cleanup racing another worker. Startup reconciles only generated files
   in known tenant/project directories, preserving registered originals and
   successful outputs. A restart fixture asserts orphan/intermediate removal,
   preservation of an original and an unrelated marker, and second-owner denial.
   Import admission now counts derivative files, not originals alone.

RED/GREEN development history includes domain test `6058736` / implementation
`c21d359`, HTTP test `55a69e9` / implementation `4fe8e8e`, and browser test
`29de83a` / implementation `7f177fd`. Audio and restart regressions were also
observed failing before their corrections. An initial audio test used invalid
FFmpeg duration syntax; that harness error was corrected before the genuine
missing-audio failure was confirmed.

## Limits and remaining gates

- Linux local single-user prototype, loopback only. HTTP tenant is a fixed local
  workspace, not authenticated multi-user tenant isolation.
- Trusted non-sensitive files only. `prlimit`, protocol restrictions, finite
  dimensions/duration, timeouts and serialized decoding are resource controls,
  not filesystem/network namespace isolation. Bubblewrap could not establish a
  usable sandbox on this host. Browser previews also decode originals.
- No encryption, sensitive-media retention/deletion lifecycle or production
  decoder isolation. Do not upload intimate or client-confidential footage.
- The 1 GiB import admission check includes derivatives, but temporary rendering
  can exceed it. Per-file/process limits and finite cut/job counts bound work,
  not a production storage-reservation system.
- Restart testing models interrupted filesystem state, not a forced-process crash
  matrix. No hostile codec corpus, long-film benchmark, GPU inference benchmark,
  visual continuity assessment or billing integration was tested.
- Live model generation and ohAgent execution remain unconnected. Before secrets
  or paid service activation, agree storage, rights/retention and spending limits,
  then implement and test the existing orchestration boundary.

Research deliverables are [models and economics](../research/models-and-resale-2026-11-30.md)
and [private conventional media infrastructure](../research/private-media-hosting-2026-11-30.md).
Neither report establishes reseller discounts or approval for an intimate-media
cloud workload. No NSFW synthesis integration was implemented or selected.
