# Private adult-media storage and conventional finishing

**Evidence checked: November 30, 2026. Research only, not a deployed or tested service.**

## Decision and scope

**Recommended safe default: keep existing recordings on an owner-controlled, offline workstation, use conventional local editing, and retain encrypted local backups. Do not upload intimate footage to any shortlisted cloud today.** None of the reviewed cloud policies explicitly establishes permission for this exact private adult-media use. A supplier's silence, GPU availability, encryption feature, or prohibition limited to illegal content is not affirmative permission.

This report covers lawful private cutting, sequencing, transcoding, color adjustment, conventional audio cleanup, and storage of existing recordings of consenting adults aged 18+ at recording time. It excludes explicit-content synthesis, likeness replacement, public publishing, scraping, and any uncertain age or consent. Recommendations below are proposed controls, not implemented Karmina capabilities. At report start, Karmina was a local worksheet application. A concurrent increment now adds conventional local MP4 assembly for trusted non-sensitive test files only. It does not implement these sensitive-media privacy controls and must not receive intimate recordings. See [local acceptance](../testing/local-media-2026-11-30.md).

## Dated decision table

All rows reflect official sources inspected on November 30, 2026. “Permitted” refers only to the stated layer, not a legal opinion. “Confirmation needed” means no upload or purchase recommendation.

| Option | Private conventional storage/processing | Explicit AI generation | Software/model license, separately | Decision and cost evidence |
|---|---|---|---|---|
| Owner-controlled offline workstation with Kdenlive and FFmpeg | **Permitted at software-license layer**, subject to lawful possession, consent and rights. No hosting provider involved in genuinely offline work. KDE describes desktop processing as local [1]. Kdenlive documents editing and audio post-production [2]. | **Not evaluated or recommended.** Use conventional tools only. | Kdenlive is GPL free software with no license fees [3]. FFmpeg is LGPL 2.1+ with optional GPL components [4]. These are software licenses, not model permissions or clearance of media rights. | **Preferred.** Software license cost $0 for Kdenlive. Existing hardware, electricity and encrypted backup media remain costs. No performance benchmark or new-hardware quote obtained. |
| Backblaze B2, encrypted archive candidate only | **Uncertain, confirmation needed.** April 16, 2026 AUP prohibits CSAM and unauthorized intimate imagery, but does not expressly authorize lawful consensual adult recordings [5]. Storage terms require necessary rights [6]. B2 is storage, not a video editor. | **Uncertain, not approved.** Storage policy does not grant permission to a separate AI service or model. | No model selected. A permissive model license would not override the service contract. | **Hold.** Published B2 base rate $6.95/TB/30 days, byte-hour billing. Free egress up to 3× average monthly stored data, then $0.01/GB [7]. |
| Hetzner Storage Box, encrypted backup candidate only | **Uncertain, confirmation needed.** Terms §8.2 and US special terms restrict publication of pornographic/obscene material. Whether private encrypted storage or private processing is accepted is not expressly resolved [8]. Do not reinterpret “publish” as private-storage approval. | **Uncertain, not approved.** Storage Box permission and any separate inference service rules are distinct. | No model selected. Conventional editor licenses remain separate from hosting terms. | **Hold.** Published monthly caps excluding VAT: BX11 1 TB €3.20, BX21 5 TB €10.90, BX31 10 TB €20.80, BX41 20 TB €40.60. Hourly billing and unlimited traffic are displayed; country, currency, taxes and location require checkout verification [9]. |
| Runpod GPU compute | **Prohibited under the reviewed standard terms.** March 24, 2026 terms identify pornography/graphic adult content among unauthorized content submitted to the service, not merely public publication [10]. Private editing does not cure that restriction. | **Prohibited for this content under those terms**, independent of a model's license. No synthesis assessment or recipe provided. | No model selected or license cleared. | **Reject for this workload.** Pricing page updated November 26, 2026 displays RTX 4090 at $0.89/hour in the rendered table. Indicative compute-only price, not approval, availability or total-cost quote [11]. |

## Local-first privacy design

Proposed baseline: install verified software before isolating the editing session, disable remote integrations, avoid cloud-synced folders and online asset/transcription features, and keep source, proxies, exports, thumbnails and scratch data on encrypted owner-controlled storage. KDE's general desktop statement is useful evidence, not an audit of every Kdenlive plugin, optional AI feature, operating-system service or installed build [1,2].

Use a dedicated OS account, least-privilege access, screen locking, encrypted swap where applicable, and a separately encrypted backup with a tested recovery process. No remote operator, cloud region, cloud egress fee or provider training path is introduced by this proposed offline architecture. This does not protect against a compromised workstation, local administrator, malware, or someone using an unlocked session. Key-storage choice must be agreed before implementation. Do not put keys in project files or the repository.

Kdenlive documents separate proxy, thumbnail, title and automatic-backup directories. Its backup documentation also identifies user-profile backup locations [12,13]. Deleting only the original clip or final render is therefore insufficient. Include OS thumbnails, recent-file lists, trash, render previews, temporary audio, exports and external backups in the asset inventory. Check actual paths with harmless fixtures before handling real footage.

## Conditional cloud due diligence

These are candidates for supplier questions, not approved destinations.

### Backblaze B2

**Isolation and key control:** B2 documents AES-256 server-side encryption using provider-managed keys or customer-supplied SSE-C keys. SSE-C still gives the provider the key while processing a request. It is not end-to-end encryption. File metadata is not encrypted by SSE [14]. Proposed control: client-side encrypt content before any approved archive upload, use opaque filenames, private buckets, scoped credentials, MFA and no public CDN. Separately verify bucket access and revocation behavior using non-sensitive fixtures. Encrypted archives cannot be conventionally edited remotely without decrypting them somewhere.

**Regions/operators:** account creation selects US West, US East, EU Central or Canada East. A region cannot be changed in place [15]. The November 10 subprocessor list identifies storage facilities including Interxion in Amsterdam, CoreSite in Virginia and Cologix in Toronto, plus separate account-data processors. It lists Anthropic for account-data AI modeling, not as a customer-file storage subprocessor. That is not evidence that intimate files are used for training. Individual versus organization account roles also differ on this list [16]. Confirm the exact contracting entity, role and support-access countries.

**Retention/training:** lifecycle rules distinguish hiding files from deleting old versions [17]. The published Module 2 DPA provides instruction-limited processing and deletion/return subject to legal retention, but no precise completion deadline or explicit model-training prohibition was verified [18]. Obtain contractual no-training/no-evaluation/no-human-review commitments covering content, derivatives and support attachments, and exact backup/log erasure windows.

**Date trap:** the live privacy page already displays an effective date of **December 1, 2026**, which is tomorrow relative to this report. It must not be presented as the effective November 30 policy. It describes controller-side retention by purpose rather than a universal fixed deletion period [19]. Obtain the currently effective version and the next-day changes before deciding.

### Hetzner Storage Box

The product documentation describes shared host servers, directory-limited subaccounts, a main account with access to all directories, and snapshots stored on the same Storage Box. Password authentication cannot be disabled [20]. These are not strong application-level tenant boundaries or an independent backup. Proposed controls: client-side encrypted backups, encrypted transport, unique restricted subaccounts, no anonymous shares, and explicit removal of snapshots when deletion is authorized.

Hetzner's data-protection FAQ says non-cloud product data stays in the EU and support is generally EU-based. It links its DPA and subcontractor list and places encryption responsibility on customers [21]. Exact Storage Box access-log retention, residual-copy deletion timing, operator access and a content-specific no-training commitment remain unverified. Do not apply that FAQ's seven-day web-hosting logs or fourteen-day managed backups to Storage Box: those figures belong to a different product section. The published prices are not a binding regional quote [9].

## Consent, rights and age gates

These are proposed admission requirements, not a determination of applicable law:

- Verify every depicted person was 18+ when recorded and has knowingly agreed to private editing. Uncertain age, missing consent, coercion or a disputed likeness blocks processing.
- Obtain separate, explicit agreement for recording, conventional editing, who can view, retention duration, and any proposed supplier upload. Consent to recording does not imply consent to cloud processing, publication or synthesis.
- Confirm ownership or licenses for recordings, music and third-party material. Keep consent/rights evidence separate from footage, minimize identity-document retention, and tightly restrict access.
- Allow only named adult owners/reviewers, with private authentication and no public links. Consent withdrawal and deletion requests must have an accountable owner. Do not promise recall of downloaded copies.
- Before turning a private tool into a multi-user business, obtain jurisdiction-specific review of privacy, sensitive-data processing, records and age-assurance duties. This report does not determine legal age-verification methods or exemptions.

For a future Karmina service, require server-enforced `tenant_id` authorization on assets, jobs and reviews, non-guessable identifiers, least-privilege storage credentials, auditable access, short-lived review grants and immediate server-side revocation. Test cross-tenant access and deletion lineage with synthetic fixtures first. A signed URL alone is not consent or tenant isolation.

## Payment dependency

Stripe's official restricted-business page prohibits adult content/services, including pornography and other mature-audience media designed for sexual gratification, and imposes additional restrictions on some platforms [22]. The linked FAQ could not be independently retrieved in the final curl check [23]. This does **not** establish that buying ordinary infrastructure for private personal use is prohibited, or that a generic editing SaaS necessarily receives the same classification. Ask the processor to classify the exact business before monetization, describing private editing honestly. Hosting approval, payment approval and legality are separate gates. Do not disguise the business or assume a provider's acceptance of card payments approves the customer's downstream business.

## Incident and deletion checklist

Proposed procedure, not executed:

1. Stop further processing and sharing. Revoke review grants, sessions and exposed credentials through the approved incident process. Preserve minimal access evidence without duplicating media into tickets or logs.
2. Inventory originals, revisions, renders, proxies, thumbnails, temporary files, multipart uploads, versions, snapshots, replicas, backups and recipient downloads.
3. Confirm requester authority and scope. Follow applicable preservation obligations without promising immediate erasure where a lawful hold applies.
4. Delete authorized copies and historical versions, not just visible objects. Address retention locks and supplier backups explicitly. Obtain supplier completion evidence and documented residual retention.
5. Rotate compromised access material using the approved secret process. Retire encryption keys only after checking other dependencies and authorized recovery needs. Key destruction is not proof every plaintext copy vanished.
6. Validate revocation and deletion with non-sensitive fixtures, record scope/date/exceptions, and involve qualified incident/privacy personnel for notification duties. Inform affected adults through a safe channel without redistributing footage.

## Questions that must be answered before any supplier upload

1. Will you **expressly permit private storage and conventional processing of existing lawful explicit recordings of consenting adults aged 18+**, including encrypted backups? Which entity, SKU, region and contractual clause apply? No real sample footage is needed.
2. Does that permission cover subcontracted operators, support access, previews, logs, backups and private reviewer access? Does a processing service have different content terms from storage?
3. What are the hard retention/deletion deadlines for active objects, old versions, snapshots, failed jobs, memory/disk scratch, backups, audit logs and account data? What survives termination or legal hold?
4. Who can access plaintext, keys and metadata, from which countries? Can human review, content inspection and training/evaluation use be contractually excluded, subject to mandatory law?
5. Can we control encryption keys, isolate tenants, disable public access and revoke all future access? What downloads cannot be recalled?
6. What are compute, idle/storage, snapshot, region, minimum-duration, retrieval and egress costs, taxes and hard spending controls? Does the payment processor accept the actual business model?

## Limitations

Primary-source desk research only. No account created, supplier contacted, file uploaded, media processed, model run, payment made, service activated, browser acceptance test or privacy/security audit performed. No cloud candidate earned affirmative permission. This bounded shortlist is not an exhaustive market search. Supplier replies and applicable legal review are unresolved gates, not presumed approvals. Model licenses were not selected because the recommended work needs no generative model. The assignment requested `openai:gpt-6.1-sol`; this worker cannot independently attest the runtime provider route from tool evidence.

## Official evidence register

All accessed November 30, 2026. Links are live evidence, not immutable policy snapshots.

1. [KDE desktop compliance](https://kde.org/support/compliance/).
2. [Kdenlive application capabilities](https://apps.kde.org/kdenlive/).
3. [Kdenlive license and fees](https://kdenlive.org/about/).
4. [FFmpeg license/legal considerations](https://www.ffmpeg.org/legal.html).
5. [Backblaze AUP, effective April 16, 2026](https://www.backblaze.com/company/policy/acceptable-use-policy).
6. [Backblaze service terms, effective April 16, 2026](https://www.backblaze.com/company/policy/terms-of-service).
7. [B2 pricing and egress](https://www.backblaze.com/cloud-storage/pricing).
8. [Hetzner terms, including US special terms](https://www.hetzner.com/legal/terms-and-conditions/).
9. [Storage Box product tiers](https://www.hetzner.com/storage/storage-box/).
10. [Runpod terms, updated March 24, 2026](https://www.runpod.io/legal/terms-of-service).
11. [Runpod published GPU pricing](https://www.runpod.io/pricing).
12. [Kdenlive folder structure](https://docs.kdenlive.org/en/project_and_asset_management/file_management/folder_structure.html).
13. [Kdenlive backups](https://docs.kdenlive.org/en/project_and_asset_management/file_management/backup.html).
14. [B2 server-side encryption and metadata limitations](https://www.backblaze.com/docs/cloud-storage-server-side-encryption).
15. [B2 data regions](https://www.backblaze.com/docs/cloud-storage-data-regions).
16. [Backblaze processors/subprocessors, updated November 10, 2026](https://www.backblaze.com/company/policy/subprocessors).
17. [B2 lifecycle and file-version deletion](https://www.backblaze.com/docs/cloud-storage-lifecycle-rules).
18. [Backblaze Module 2 DPA](https://www.backblaze.com/company/policy/dpa-module-2).
19. [Backblaze privacy page, displayed effective December 1, 2026](https://www.backblaze.com/company/policy/privacy).
20. [Storage Box technical overview and limits](https://docs.hetzner.com/storage/storage-box/general/).
21. [Hetzner data protection, regions, DPA and subcontractor references](https://docs.hetzner.com/general/company-and-policy/data-protection-at-hetzner/).
22. [Stripe prohibited/restricted businesses](https://stripe.com/legal/restricted-businesses).
23. [Stripe adult-content business FAQ](https://support.stripe.com/questions/prohibited-and-restricted-businesses-faqs).
