# Independent local media review, 2026-11-30

## Scope and verdict

Reviewed local import, cut revisions, rendering and playback in `karmina/media.py`, `karmina/server.py`, `karmina/web/media.js`, `karmina/web/app.js`, `karmina/web/media-i18n.js`, and the media tests. Read root `AGENTS.md`, README and architecture guidance. The working tree changed concurrently during review. The observed implementation was subsequently recorded as `7f177fd` (`feat: add guided local footage editing and MP4 playback workspace`). Findings refer to the inspected implementation, not a later fix.

**Do not treat this as production or intimate-footage clearance.** The UI explicitly limits this single-user prototype to the user's own trusted, non-sensitive test files. Bubblewrap is effectively unavailable here: `/usr/bin/bwrap` exists, but `bwrap --ro-bind / / -- /bin/true` failed with `setting up uid map: Permission denied`. The implementation does not invoke it. Resource limits are not a hostile-decoder sandbox.

Four concrete defects are listed below. No code, configuration, credentials or services were changed. No commits, paid actions, provider activation or agents were used. This document is the only intentional repository write by the reviewer.

## Findings

### 1. Medium: an audio-less first trimmed segment causes later source sound to disappear from a successful export

**Location:** `karmina/media.py:232-246`, with incomplete success validation at `248-251`.

**Reproduction actually executed:**

1. Generate a valid MP4 with three seconds of 24 fps red video and only 0.3 seconds of 440 Hz AAC audio. FFmpeg inputs: `color=c=red:s=160x90:r=24:d=3` and `sine=frequency=440:duration=0.3`, encoded as H.264/yuv420p plus AAC, without `-shortest`.
2. Import through `MediaStudio.upload`. It correctly records `has_audio: true`.
3. Save a two-entry cut using the same asset: first `{start: 1, duration: 1}`, then `{start: 0, duration: 1}`.
4. Render through `MediaStudio.render`, wait with `close`, and inspect the resulting file with ffprobe.

**Observed:** job `succeeded`, duration `2.0`. `ffprobe -show_entries stream=codec_type,start_time,duration:format=duration -of json` reported only a video stream, starting at `0.000000` with duration `2.000000`. There was no audio stream at all, including for the second segment whose source interval contains the tone.

**Cause and impact:** silence is injected only when the entire original asset lacks audio. A valid source with audio ending before a trimmed interval can produce a first segment without an audio stream. The concat demuxer with stream copy does not establish a uniform audio layout across these segments. The final validation checks container duration but not expected audio presence. An apparently successful download loses later sound.

**Suggested correction:** produce an explicit, full-duration stereo audio track for every intermediate, padding intervals without source audio, and validate both stream topology and segment timing. Add the above mixed-trim regression with an assertion that the later tone survives, not merely that the output has an AAC codec.

### 2. Medium: editing duration/start during Save can silently discard the new edits

**Location:** `karmina/web/media.js:27-32`, `44-52`, `72-83`, `143-145`.

**Source-confirmed reproduction:** add a shot, set duration to `0.5`, press Save on a delayed connection, then change its duration to `1.25` before the save and subsequent GET finish. The existing numeric inputs remain enabled because `execute` calls only `updateControls`, which does not disable these inputs. The POST has already serialized the old entries. When `refresh(true)` completes, it replaces entries with the saved snapshot and resets the dirty baseline. The newly typed value disappears without a discard confirmation and the cut appears saved.

**Impact:** loss of unsaved creative changes during a normal operation. Existing `working` checks prevent add/remove/move actions but not the numeric `oninput` handler. The same reset race exists during explicit reload after its initial discard confirmation if editing continues while the request is pending.

**Evidence limitation:** this is a direct control-flow finding, not a completed browser reproduction. The single custom Playwright attempt timed out waiting for the imported asset button before reaching its delayed-save interception. It therefore neither confirms nor refutes the race. No retry was made.

**Suggested correction:** either disable all editable controls synchronously during reset operations, or track an edit generation and never replace edits made after the operation's captured snapshot. Test a delayed save followed by numeric input.

### 3. Medium: render polling destroys active playback and recreates editing controls every second

**Location:** `karmina/web/media.js:34-47`, `96-129`.

**Source-confirmed reproduction:** have one successful export, start another render that lasts several seconds, then play the older export or an imported source preview while the new render is running. Each poll calls `render()`, which removes all asset and export children and constructs fresh video elements. Playback position, play state and buffering state are discarded at every poll. `renderEntries()` also replaces numeric inputs, interrupting focus and in-progress typing while editing during render.

**Impact:** review of an existing export becomes unusable while another render is queued/running. In-memory entry values generally survive ordinary polling, so this finding is not a claim that every poll loses the entire cut.

**Suggested correction:** update job status independently and preserve existing media and editing DOM nodes, keyed by stable IDs. Add a polling test that checks video node identity/currentTime and editor focus. The happy-path browser test renders before starting playback and does not cover this overlap.

### 4. Medium: restart marks interrupted jobs failed but leaves their partial media on disk indefinitely

**Location:** `karmina/media.py:74-79`, `119-123`, `212-219`, `242-254`.

**Reproduction actually executed:** after a normal local render, create a synthetic interrupted `running` export row plus its `interrupted.mp4` output and a `render-interrupted/0.mp4` intermediate in that project's private media directory. Construct a fresh `MediaStudio` for the same database.

**Observed:** the row became `failed` with `error: render_interrupted`; both the partial output and intermediate directory remained. This models the filesystem/database state after an abrupt exit. No real process was killed and this does not establish crash timing behavior.

**Impact:** normal exception cleanup and `TemporaryDirectory` cleanup cannot run after an abrupt exit. Startup updates only database status. Leftover intermediates and partial exports remain indefinitely, are not downloadable through the successful-export route, and are not included in the original-asset size sum used for the 1 GiB project admission check. Repeated interruptions can consume storage without an application recovery path. A crash during import can similarly leave an unregistered original, based on the upload write-before-insert sequence.

**Suggested correction:** reconcile known interrupted outputs and stale render directories safely at startup, with explicit ownership checks. Include derivatives and orphan accounting in disk limits. Test restart reconciliation without rerunning failed work.

## Boundary and security checks

- SQL record lookups include both `tenant_id` and `project_id`; file directories derive from a hash of both. Existing focused tests rejected another tenant's file lookup and another project's cut reference. No direct cross-tenant/project content disclosure was found in the inspected paths. HTTP intentionally uses the fixed local tenant, not a multi-user authentication boundary.
- Uploads require rights confirmation, bounded declared length, accepted suffix and signature, and ffprobe dimension/duration checks. Original filenames are not used as storage paths. Source names are rendered with `textContent`, not HTML. Truncated and invalid-signature imports are covered by passing tests. This is not exhaustive malformed-file fuzzing.
- Decoder commands use argument arrays without a shell, constrained protocols and explicit format selection. `prlimit` applies address-space, CPU, per-file size and descriptor limits, and subprocess wall-clock timeouts are present. Import/render decoding is serialized within one instance. These controls do not isolate filesystem access or provide production containment. The browser also decodes original previews.
- Restart explicitly fails queued/running jobs instead of silently resubmitting them. Returning the previous job for a failed cut is deliberate in current UI copy, which tells users to save a new revision before retrying. It was not counted as a separate defect.
- Cut writes validate finite times, total duration, asset scope and optimistic revision, and persist immutable snapshots. The passing test rendered an older cut while a newer revision existed.
- Project-open refreshes carry a token that rejects stale responses after a project switch. `app.js` includes media dirty state and media working state in its normal leave guard. These are useful protections, but do not prevent finding 2.

## Tests actually run

1. `python3 -m unittest discover -s tests -p 'test_media*.py' -v`: **4 tests passed** in 1.681 seconds. Coverage included actual FFmpeg render/decode, revision lineage, rights/signatures, storage-size input rejection, project/tenant checks, HTTP upload/render, origin rejection and byte-range playback.
2. `PYTHONPATH=. python3 tests/media_acceptance.py`: **passed**. Output reported real upload, rights, trim, saved cut, MP4 render, browser decode/playback, reload persistence, EN/LV/RU and 320/390/768/1440 px layout.
3. Independent real FFmpeg short-audio/two-trim probe: reproduced finding 1, including successful job status and ffprobe showing video only.
4. Synthetic interrupted-job restart probe: reproduced finding 4's state transition and leftover paths.
5. One custom Playwright delayed-save attempt: **blocked before the intended race**, asset-button wait timed out after 30 seconds. Not counted as a successful reproduction.
6. Bubblewrap usability check: failed with UID-map permission denial, as noted above.

All generated fixture media and databases used temporary directories with context-managed cleanup. No external calls were needed. No comprehensive hostile-upload corpus, forced-process crash, multi-instance worker race, long-cut timing matrix or codec-compatibility matrix was executed. Passing happy-path tests do not resolve the four findings above.
