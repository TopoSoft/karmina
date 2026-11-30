# Karmina model shortlist and resale economics

**Checked: 2026-11-30. Research only, not an implemented integration.**

## Decision summary and evidence boundary

Recommend an author-controlled workflow: text planning, approved reference images, short video experiments, separately editable sound, then local assembly. Keep animation and photorealistic acceptance sets separate. A model's reference support is not proof of exact camera-path, identity, timing or continuity preservation. At report start, Karmina was a local worksheet application. A concurrent coordinator increment now adds conventional imported-media MP4 assembly, not AI generation. See [local acceptance](../testing/local-media-2026-11-30.md). This research does not implement any model integration.

Official pages were searched and opened without credentials, purchases, activation, user uploads or inference calls. Confidence below concerns **published evidence**, not output quality, account eligibility, quota or legal clearance. Requested worker route: `openai:gpt-6.1-sol`. This report does not independently attest runtime routing or test model inference. No reseller agreement or negotiated rate was obtained.

**Current endpoint warning:** Google's current documentation says Gemini API Veo 3.1 Preview shut down on **October 22, 2026**, while GA Cloud models are a separate route [G3]. OpenAI's current data documentation also records a Videos API shutdown on **September 24, 2026** [O3]. Do not reuse historical Sora/Veo API price rows as current integration promises.

## Sourced shortlist

All money below is **USD**, checked **November 30, 2026**, before applicable tax. “From” prices are not fixed quotes. Sources are linked in the register. Proprietary API access does not confer model-weight rights. Commercial use does not guarantee copyright, exclusivity, likeness clearance or non-infringement.

| Model/provider and stage | Reference/control limits and published price | Commercial embedding and resale status | Retention concerns and evidence confidence |
|---|---|---|---|
| **GPT-6.1 Sol / OpenAI**, script breakdown, planning and critique | Text output and image input, not audio/video output. 1,050,000 context and 128,000 maximum output tokens. Standard per million tokens: **$2 input, $10 output, $0.10 cached input**. More than 272K input tokens changes whole-request rates. Batch/Flex are 50% below Standard [O1]. | Customer applications may serve end users. Account-access resale/lease and shared individual credentials are prohibited [O2]. No token-wholesale grant verified. | API content is not trained on by default. Abuse logs generally up to 30 days, exceptions apply. Responses storage defaults and files require endpoint-specific handling [O3]. **High** publication confidence, untested creative suitability. |
| **FLUX.2 [pro] / Black Forest Labs**, reference-driven storyboards and finished stills | Up to **8 API references**, versus 10 in playground. Up to 4MP family output. Text-to-image from **$0.03/MP**, editing from **$0.045/MP**. Price depends on resolution and operation [B1,B2]. | API supports end-user use inside a developer application, **not an API relay for third-party products**. API commercial rights are advertised [B3,B4]. Separate wholesale deal not verified. | Both EU and non-EU API terms permit input/output use for model improvement/training. Exact retention/deletion SLA not established. **High** terms/control confidence, **medium** price confidence because rates are taken from official pricing help rather than a binding quote. |
| **FLUX.2 [klein] 4B / BFL**, optional self-hosted image drafts | Text-to-image and multi-reference editing, up to 4 references in family table. Model card describes roughly **13GB VRAM**. API from **$0.014/image**. Local weights have no per-image API tariff, but infrastructure is not free [B1,B2,B5]. | **Apache 2.0** weights permit commercial deployment subject to license compliance. This does not grant BFL API resale rights. Do not extend 4B rights to the 9B or dev variants [B3,B5]. | Local deployment can avoid sending assets to a producer, conditional on actual architecture, telemetry and dependencies. No Karmina GPU benchmark performed. **High** license/model-card confidence. |
| **Gemini Omni 1.2 Flash / Google**, reference-to-video and conversational editing | **3–15 seconds**, up to **6 reference images**, native audio. First/last-frame and per-turn extension are 3–10s, extension up to 30s total. 1080p/4K are upscaled. Input **$1.50/M tokens**, video output **$12/M tokens**. 720p uses 5,792 output tokens/s, approximately **$0.069504/s**, before input/text charges [G1,G2]. | Business API clients are contemplated, but API sublicensing or a substantially equivalent third-party API client is prohibited [G4,G5]. No wholesale rights verified. | Paid prompts/responses not used to improve products, but limited-period safety logging and international transient storage remain. Exact days not established in terms reviewed. **High** live-documentation confidence, no inference validation. |
| **Gen-4 Turbo / Runway**, alternate short image-to-video candidate | Listed video model, **5 credits/s**, credits **$0.01**, hence **$0.05/generated second** [R1,R2]. Detailed current model-specific duration, resolution and image-input schema were not successfully extracted. Do not implement from this row alone. | End-user applications allowed, with prominent **Powered by Runway** attribution/link under published terms. Generic resale is not established by that permission [R3]. | Public terms permit training on inputs/outputs and do not guarantee storage. Negotiate confidential API treatment before private-film use [R3]. **High** price/terms confidence, **incomplete** control evidence. |
| **Whisper / OpenAI**, local transcription baseline | Multilingual recognition, translation and language identification. Local transcription processes sliding 30s windows. **No producer API usage fee** for local weights, actual compute cost unmeasured [W1]. | Code **and weights MIT licensed**, preserve required notices. Hosting a transcription feature is distinct from reselling OpenAI API accounts [W1]. | No producer upload is necessary in a genuinely local deployment. Logs, backups and app access still need control. **High** source/license confidence, no EN/LV/RU accuracy benchmark. |
| **Eleven v4 / ElevenLabs**, directed dialogue and narration | Audio-tag control, published multilingual coverage including EN/LV/RU. **$0.08/1K characters**, **100,000-character** documented v4 limit. v4 Turbo **$0.04/1K characters** [E1,E2]. Voice cloning requires rights, not just possession of a sample [E3]. | Paid commercial output use is separate from embedding. **OEM terms prohibit bundled services on Free, Starter, Creator and Pro tiers**. Eligible business bundling needs underlying agreement permission, end-user terms and customer support. Raw downstream resale is restricted [E3,E4]. | Terms allow training opt-out after processing, not reversal of earlier uses. Exact deletion/backup periods unverified [E3]. **High** price/language evidence, **medium** application-contract scope. |
| **ElevenLabs Sound Effects and Eleven Music**, sound design/score candidates | SFX **$0.12/generated minute**. Music **$0.15/generated minute**, plus **$1.50/finetune** where used. Music page states 5-minute limit and commercial licensing on Starter+ [E1]. No frame-accurate spotting guarantee verified. | Paid commercial-use baseline is not blanket music sublicensing for every distribution or resale scenario. Check model supplemental terms, advertising, film delivery and client rights before use [E1,E3]. | Same unresolved retention/opt-out issues as speech. Keep licensed-stock or original human audio available until music rights are cleared. **High** listed-rate confidence, **incomplete** downstream music-rights evidence. |
| **FFmpeg**, local assembly, encoding and delivery | Not a generation model. **No per-render producer API tariff**. CPU/GPU, storage and codec cost depend on build and workload. | LGPL 2.1+ baseline, optional GPL components change obligations. Build flags, distribution/source obligations and codec patents need review [F1]. No API reseller relationship is needed for local execution. | Local files need no external processor if pipeline stays local. **High** license evidence. Coordinator separately tested local rendering with synthetic fixtures; production performance/cost remains unmeasured. |

## Rights and revenue categories must stay separate

1. **Model license:** permission to run/distribute weights, such as Whisper MIT or klein 4B Apache 2.0. It is not a GPU capacity contract [W1,B5].
2. **API application integration:** a paid Karmina filmmaking feature mediated by its server. Explicitly contemplated by OpenAI, BFL and Runway, subject to their restrictions [O2,B4,R3].
3. **API token/access resale:** distributing credentials, shared accounts or a substantially equivalent relay. Not authorized merely because outputs can be commercial. OpenAI account resale is prohibited, BFL restricts downstream API endpoints, and Google's API terms prohibit sublicensing [O2,B4,G5].
4. **Reseller/wholesale agreement:** signed scope, billing, territories, brand, downstream rights, support and negotiated pricing. **No Karmina-specific agreement or rate verified.** ElevenLabs publishes OEM terms, but their existence does not establish Karmina's eligibility or grant automatic bundling rights. They leave end-user pricing to the customer, without reducing producer payment obligations [E4].
5. **Affiliate commission:** referral compensation, not a right to repackage inference or hold customer credentials. No provider-specific commission rate or affiliate permission is relied on here.
6. **GPU self-hosting:** Karmina sells its own licensed computation/service. Must fund idle capacity, model loading, moderation, operations and utilization risk. It is not subscription arbitrage.

## Reproducible unit economics

These are **illustrations, not measured margins or negotiated offers**. All non-provider cost numbers are assumptions, not current payment/storage quotes. Prices are tax-exclusive, with the same tax treatment on both sides. A consumer comparison must include applicable taxes, exchange rates and mandatory fees.

For video, define:

```text
B = total billed generated seconds / director-accepted delivered seconds
unit cost = B × producer rate + allocated non-generation cost
net contribution = customer price × (1 - payment percentage)
                   - fixed payment fee - total cost
```

Include aesthetically rejected generations even when the API job succeeds. Count failures only according to actual billing/refund rules. Track generation cost against **accepted seconds**, not nominal job success.

### Example A: below direct Standard text pricing, positive contribution

Published facts: GPT-6.1 Sol Standard $2/M input and $10/M output, Batch 50% lower [O1]. Assume an eligible asynchronous request bundle of 100K uncached input tokens and 20K **total billable output tokens**, including reasoning if billed. No tools, cache writes, long-context surcharge, regional premium or retries in the base bundle.

```text
Direct Standard = 0.1 × 2 + 0.02 × 10 = $0.40
Karmina Batch   = 0.5 × $0.40 = $0.20
Retry allowance = 10% × $0.20 = $0.02
Storage/egress  = $0.005
Support/ops     = $0.020
Allocated fixed subscription/commit cost = $0.010
Total cost     = $0.255 per bundle
```

Assume 100 bundles prepaid as one purchase, customer price **$0.35/bundle**, payment fee **3% + $0.30 per purchase**. Revenue $35, fee $1.35, cost $25.50, contribution **$8.15**, or **23.3% of revenue** before unallocated corporate costs. This is genuinely below **direct Standard** $40 for identical base token quantities, while leaving positive assumed contribution.

**It is not below identical direct Batch pricing:** the customer could buy the same base Batch work for $20. Latency/service tier differs from Standard. Nothing here proves a durable price advantage against the producer's best available equivalent offer. Actual retries and support can erase the contribution.

### Example B: video at list cannot magically undercut list

Published Runway Gen-4 Turbo rate: $0.05/generated second [R1]. Assume 60 accepted seconds require 180 billed seconds, so B=3. Producer spend is **$9**. Assume another **$1.20** for storage, egress, assembly compute, support and allocated fixed costs. At $12 sale price and assumed 3%+$0.30 payment fee, contribution is **$1.14**. At a $9 all-in price it is **negative $1.77**. At $3, the price of a single 60-second producer pass, it is still worse and not an equivalent accepted-output comparison.

A **hypothetical**, unverified 50% contracted generation discount would lower the $10.20 cost to $5.70. At $8.50, payment fee $0.555 leaves $2.245 contribution. That undercuts the $9 producer generation spend for the **same 180 billed seconds**, but only if discount, entitlement, utilization and assumed overhead really hold. No such discount is promised.

### When cheaper all-in service is defensible

- Negotiated volume or committed-use discount not available on the comparator's terms. Count unused minimums as cost. Google publishes enterprise volume-discount availability, but not a Karmina discount [G2].
- Eligible batch/caching discounts, without pretending a latency-different tier is identical. If direct buyers can use the same discount, the advantage is aggregation/convenience, not unique wholesale access [O1].
- Measured self-hosting cost below equivalent hosted inference after amortization, GPU rental/electricity, idle time, redundancy, engineering, moderation and licenses. No local throughput data here proves this.
- Fewer paid attempts through previs and approval gates. This lowers **project cost**, not the price of identical inference units. Better accepted-second yield must be demonstrated on both production modes.
- Larger prepaid orders can amortize fixed payment fees, but advance-credit liabilities, refunds and expiry must be funded.

## Recommendation by stage

**Now:** keep local worksheets and trusted, non-sensitive imported media. The concurrent increment implements FFmpeg assembly and immutable cut snapshots with real local acceptance tests. Whisper remains proposed, not implemented. Complete reference manifests, director-linked media approvals and retry/cost ledgers before AI integration.

**First authorized pilot:** compare GPT-6.1 Sol planning, one image route, one video route and separate sound on fixed EN/LV/RU and animation/photorealistic tasks. Prefer paid Google data terms for private material, conditional on retention/DPA review. Its terms require paid services for API clients serving EEA, UK or Swiss users [G4]. ElevenLabs embedding additionally needs an eligible OEM arrangement, not just a commercial-output subscription [E4]. BFL/Runway default training clauses make confidential-client uploads unsuitable without approved contractual protection [G4,B4,R3]. No provider activation is authorized by this report.

**After evidence:** select by cost per director-accepted asset, not attractive sample price. For video compare Omni's reference/edit controls with a fully schema-verified Runway alternative. Preserve original drawings and deterministic previs as authorial anchors. Do not promise that generated finishing obeys every Blender trajectory.

**At sustained volume:** negotiate enterprise privacy, service continuity, explicit downstream application rights and price commitments before proposing wholesale or GPU migration. Require authorization, retry, accounting and revision-lineage tests before any paid provider connection, as AGENTS.md requires.

## Explicit disqualifications and negotiation questions

Disqualify shared-account/API-key resale, consumer-subscription arbitrage, unverified competitor model names, safety bypass, free ElevenLabs commercial output or bundling on its prohibited low tiers [E3,E4], and automatic commercial self-hosting of BFL noncommercial variants [O2,B3]. **MusicGen weights are CC-BY-NC 4.0**, despite MIT code, so exclude them from the commercial default without separate rights [M1]. Exclude shut-down OpenAI Videos and Gemini Veo Preview endpoints from a new direct integration [O3,G3]. Do not promise universal producer underpricing.

Ask vendors before procurement:

- Is Karmina's exact paid, multi-tenant filmmaking UI approved? Is a raw API relay separately licensed? What may film clients redistribute, sublicense or monetize?
- Which legal entity/territory terms apply? What are music advertising, cinema, streaming, derivative-work and client-transfer rights? What likeness/voice permissions are required?
- Are prompts, references, outputs and voice models excluded from training contractually? What are deletion, backups, logs, subprocessor, region and incident-response terms?
- What are volume tiers, minimum commitments, expiry, refundability, failed/moderated-job billing, cancellation races, taxes and price-change notice periods?
- Are resolution, audio, input-video seconds and upscaling billed separately? Are batch discounts available for this exact model? What throughput/SLA and deprecation notice are guaranteed?
- Can spend be hard-capped server-side, with usage reconciliation, idempotency and tenant-level audit? What rights and export windows survive account termination?

## Primary-source register and limitations

All sources below were checked 2026-11-30. Numbered references identify the official source URLs, not third-party comparison sites.

- **O1:** [GPT-6.1 Sol model, price, modalities and tier rules](https://developers.openai.com/api/docs/models/gpt-6.1-sol).
- **O2:** [OpenAI Services Agreement, §§2.2, 3.1](https://openai.com/policies/services-agreement/), effective January 1, 2026.
- **O3:** [OpenAI data controls and historical Videos shutdown](https://developers.openai.com/api/docs/guides/your-data).
- **B1:** [BFL official pricing help](https://help.bfl.ai/articles/7986977817-what-are-the-costs-associated-with-using-your-models).
- **B2:** [FLUX.2 model/control comparison](https://docs.bfl.ai/flux_2/flux2_overview).
- **B3:** [BFL commercial licensing overview](https://help.bfl.ai/articles/9272590838-self-serve-dev-license-overview-pricing).
- **B4:** [BFL API terms](https://bfl.ai/legal/flux-api-service-terms) and [EU API terms](https://bfl.ai/legal/eu-api-service-terms), especially application license and training clauses.
- **B5:** [Producer's FLUX.2-klein-4B model card/license](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B).
- **G1:** [Gemini Omni video controls](https://aistudio.google.com/docs/omni).
- **G2:** [Google live pricing, Omni 1.2 and enterprise overview](https://aistudio.google.com/docs/pricing).
- **G3:** [Google video generation and Veo shutdown notice](https://aistudio.google.com/docs/video).
- **G4:** [Gemini API terms, paid-data treatment and regional requirements](https://aistudio.google.com/docs/terms).
- **G5:** [Google APIs terms, §4 API prohibitions](https://developers.google.com/terms).
- **R1:** [Runway API credit pricing](https://docs.dev.runwayml.com/guides/pricing/).
- **R2:** [Runway model index](https://docs.dev.runwayml.com/guides/models/).
- **R3:** [Runway terms, §§1, 1.3, 3.3, 4.4](https://runway.com/terms-ofuse).
- **W1:** [OpenAI Whisper repository and MIT license](https://github.com/openai/whisper).
- **E1:** [ElevenLabs API pricing and FAQ](https://elevenlabs.io/pricing/api).
- **E2:** [ElevenLabs models and supported languages](https://elevenlabs.io/docs/overview/models).
- **E3:** [ElevenLabs non-EEA terms](https://elevenlabs.io/terms-of-use) and [EEA terms](https://elevenlabs.io/terms-of-use-eu), commercial-use, voice rights and opt-out clauses.
- **E4:** [ElevenLabs OEM terms](https://elevenlabs.io/oem-terms), updated February 28, 2025, especially §§2, 3, 5 and 6.
- **F1:** [FFmpeg official license/compliance guidance](https://ffmpeg.org/legal.html).
- **M1:** [Meta MusicGen producer model card](https://huggingface.co/facebook/musicgen-small).

Limitations: no inference, quality/latency measurement, GPU benchmark, negotiated wholesale terms, signed privacy addendum or full music-rights clearance. Detailed Runway API input-schema verification remains incomplete. Exact ElevenLabs retention periods and regional variations need contractual review. Sources were checked through official public-page fetches, with some clients returning HTTP 403 while curl returned readable content. No Blender licensing claim is made. Published prices and rights must be rechecked immediately before activation. These limitations are procurement gates, not permission to invent missing terms.
