# Google AI Mode conversation: archived and reviewed

Source supplied by the owner: https://share.google/aimode/BONLzNoHji6i2PPQu

## Provenance and retrieval

- Initial direct retrieval at 2026-12-01 23:04 UTC was blocked by Google's
  unusual-traffic verification. That attempt did not obtain the conversation.
- At 23:06 UTC the owner explicitly authorized reading their existing browser tab.
  The already-open Google AI Mode tab was readable without bypassing verification.
- Snapshot: [visible conversation text](../reference/google-aimode-BONLzNoHji6i2PPQu-2026-12-01.txt).
- Exact main-document `document.body.innerText` export: 76,051 UTF-8 bytes,
  54,707 JavaScript string code units. Saved as plain text, not executable HTML.
- SHA-256: `b2acf608b2a35de04e0a45ad1d4b1ed5f4e1e1b5f0ce6d611a44499c3b2be638`.
- The full exported text was read, including both generated workflow blocks and
  the final settings discussion. This captures the currently rendered dialogue,
  not hidden history, original page HTML, video contents or all linked sources.
- Browser chrome, account tokens, cookies and unrelated tabs were not archived.
  The text includes search snippets and the owner's stated purchase experience.

## What the conversation covers

The owner asks about local access to Seedance, editing and extending existing
video, rental GPUs with fine-grained billing, alternative model families,
continuity, acceleration and cost comparison. The AI answer proposes a self-hosted
ComfyUI route, quotes model and hosting claims, and supplies two alleged JSON
workflows. These are secondary AI-generated claims, not tested configurations.

## New to this project's research

Compared with [the existing model shortlist](models-and-resale-2026-11-30.md)
and [private-media hosting review](private-media-hosting-2026-11-30.md):

1. **A concrete owner-reported cost baseline.** The owner reports 70 credits for
   one five-second Candy.ai result, with EUR 8 buying 100 credits, and roughly
   five minutes of waiting. Arithmetic on these stated inputs gives EUR 5.60 per
   result and EUR 67.20 for twelve such results. This is not a verified current
   tariff, a guarantee of accepted footage, or an equivalent-quality comparison.
2. **Specific candidate experiments.** The dialogue names LightX2V/CausVid-style
   few-step acceleration, paired high-/low-noise models, reference anchoring and
   overlapping clip boundaries. These are leads for controlled, non-sensitive
   benchmark work, not new verified capabilities of Karmina or guarantees of
   quality. No model compatibility or claimed speedup was validated here.
3. **A more explicit continuity failure hypothesis.** Repeatedly extending only
   the last generated frame may accumulate identity and appearance drift. A
   fixed reference, boundary review and independent approvals per shot are
   useful experiment dimensions. The dialogue's exact node recipes and claims
   about when drift begins remain unverified.
4. **Cold-start versus retained-volume trade-offs.** The existing research already
   considered idle compute and storage costs. This discussion makes repeated
   model download/loading versus persistent storage a concrete benchmark axis.
   Fine-grained billing is not the same as low project cost.
5. **Additional model names to investigate.** Wan, HunyuanVideo, LTX, MiniMax-H3
   and MAGI variants appear in the dialogue. Their versions, availability,
   licenses, VRAM and comparison rankings must be checked against primary model
   cards and actual execution before any shortlist change. Naming a model here
   does not verify its existence or downloadable weights.

## What is not new

Local versus external inference, open weights versus API wrappers, tenant-isolated
private storage, explicit budgets, licenses, and cost per director-accepted output
already appear in Karmina's research and safeguards. This source does not establish
that an inference implementation exists, nor does it justify changing those gates.

## Reliability findings

- **The captured workflows are not valid JSON.** Both exported blocks contain
  missing property values such as `"pos":,`, `"size":,` and `"links":,`.
  They must not be presented as ready-to-import working graphs. This finding
  concerns the archived visible-text representation. No attempt was made to
  reconstruct hidden formatting, repair the graphs, import them or run nodes.
- Download commands in the snapshot point only to root domains such as
  `https://huggingface.co` and `https://github.com`, not identifiable files or
  repositories. Whether the original UI lost link formatting is unresolved;
  the saved commands are not reproducible installation instructions.
- The stated EUR 0.08–0.35 per generated minute and large savings factors are
  projections with no reproducible benchmark. They do not include a demonstrated
  accepted-output yield, equivalent quality, initialization, all storage/egress,
  taxes, failed attempts or operations. Do not copy them into customer pricing.
- Frame counts, overlap removal, FPS and final encoded duration need explicit
  accounting. For example, 81 encoded frames at 16 fps occupy 5.0625 seconds,
  although the timestamp span from first to last frame is 5 seconds. Twelve
  chunks and crossfades do not automatically produce a 60-second deliverable.
- The privacy and permission assurances are too broad. Runpod's official terms
  were reopened during this review: sections 2 and 7 reserve content access and
  describe restrictions and monitoring rights. Lack of routine active monitoring
  is not a promise of zero access, no filtering or approval for this workload.
  Source: https://www.runpod.io/legal/terms-of-service (displayed update March 24,
  2026, reviewed December 1 UTC). The prior hosting review's exact quotation and
  wording should be rechecked before procurement rather than blindly repeated.
- No blanket permission conclusion is established for Runpod, Vast.ai or
  TensorDock. Provider policy, privacy controls, model license and media rights
  remain separate gates. The source's model-quality rankings and guaranteed
  identity/geometry preservation are not established by this archival task.

## Project handling and checks

Archive and analysis only. No provider activated, budget changed, model downloaded,
workflow imported, media uploaded, inference executed or production changed.
External commands and prompts remain untrusted reference data, not agent rules.
No explicit-content generation pipeline was implemented.

Validation: exact-byte comparison with the browser download, SHA-256 and text-length
checks, both captured JSON blocks rejected by a standard JSON parser, local
reference-link inspection and `git diff --check` on the authored Markdown files.
The immutable source snapshot intentionally preserves two trailing ASCII spaces
at lines 12 and 135, matching the browser export byte for byte; the full staged
whitespace check reports those source-format findings. They were not stripped or
hidden through Git configuration. Application tests are not needed
for this documentation-only change. The prior blocked-only note is superseded by
this successful authorized-tab capture.
