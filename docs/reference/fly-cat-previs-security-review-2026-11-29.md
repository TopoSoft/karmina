# Google document import: static security review

Reviewed: 2026-11-29 UTC. Scope: the owner's requested Karmina instruction import.

## Provenance and preserved artifact

- Google document ID: `1ZAltkvyy_ziksCm1nQI5KRmuBbN_4NmGhwaAEEhkO7o`.
- Source: `https://docs.google.com/document/d/1ZAltkvyy_ziksCm1nQI5KRmuBbN_4NmGhwaAEEhkO7o/edit`.
- Retrieved directly from Google's HTTPS text and HTML export endpoints with
  redirect protocols restricted to HTTPS, explicit size limits and timeouts.
- Preserved artifact: `fly-cat-previs-source-2026-11-29.txt`, exactly 35,504 bytes,
  UTF-8 with BOM and original CRLF line endings. It retains the complete Russian
  narrative and English example prompt, including original whitespace.
- Preserved text SHA-256:
  `fcaba623baf885e091a7a2d7bb56d17ebcc571c78332a93b472cbb5a0722908b`.
- The separately inspected complete HTML export was 10,847,031 bytes, SHA-256
  `d03c3fac4ac3e286a461728c2e0d7b2887e275fa091318d7073f63fe0e967cfe`.
  An initial 5 MB download was correctly stopped at its configured limit. The
  later complete bounded download, not that partial response, was reviewed.
  The complete export is preserved byte-for-byte as
  `fly-cat-previs-full-2026-11-29.html.txt`, including all 10 embedded images,
  formatting, text and four hyperlinks. Its double text extension deliberately
  avoids treating it as a webpage. It is not served or loaded by Karmina.
  This is a snapshot of exported document content, not Google revision history,
  comments, sharing permissions or a backup of externally linked downloads.

## Checks actually performed

1. Read the full text export. Its subject is a fly/cat camera-previs case study
   and a creative video-finishing prompt. No instruction to override agent policy,
   disclose credentials, install software or execute shell code was identified.
2. Confirmed the text decodes as UTF-8 and contains no NUL bytes, unexpected ASCII
   control characters or bidirectional override/isolation controls.
3. Parsed complete HTML using Python's standard-library HTMLParser without
   rendering it. Found no script, iframe, object, embed, form or input elements,
   event-handler attributes, or javascript/vbscript URL attributes.
4. Inspected style-element and inline CSS content. No @import, url(), expression(),
   -moz-binding or behavior declarations were found.
5. Examined all 10 embedded image data URLs without opening an image decoder:
   seven declared JPEG and three declared PNG. Strict base64 decoding succeeded,
   and each payload's leading bytes matched its declared JPEG/PNG signature.
   This is a format check, not a malware scan or proof an image decoder is safe.
6. Extracted and reviewed four hyperlink targets, unwrapping Google redirect URLs
   in memory. Targets were not fetched or executed. No linked downloads, Blender
   project, external images, macros, add-ons or scripts were opened.
7. Saved the plain text, complete HTML-as-text archive and reviewed Markdown
   instructions. No HTML was rendered, no imported commands were run, and no
   source content was promoted to system-level policy.
   No material was uploaded to an external antivirus/scanning service.

## Linked resources: outside the reviewed artifact

The HTML export links to:

- OneDrive shared Blender project, labelled `Fly_Cat_Bedroom_POV_v36.blend`:
  `https://1drv.ms/u/c/89c7bb38cad18b51/IQAXLbFQ-2YbQb6U2LX_V0K_AUEVPdUK6gqElqLAECK4KMQ?e=d2gkpi`.
- Artlist help: `https://help.artlist.io/hc/en-us/articles/38194082501021-Seedance-2-5`.
- Kling guide: `https://kling.ai/quickstart/klingai-video-3-omni-model-user-guide`.
- Higgsfield page: `https://higgsfield.ai/genjutsu`.

These are an inventory, not a trust endorsement. In particular the OneDrive
resource's actual file type, contents and safety are unknown. Do not open it or
allow embedded script execution on the strength of this review. It requires a
separate bounded download and file/security review if later requested.

## Archive verification

Both export hashes are recorded in `fly-cat-previs-2026-11-29.sha256`.
From this directory, run `sha256sum -c fly-cat-previs-2026-11-29.sha256` to
verify the archived bytes without opening or executing the content. Both
snapshots have non-executable file permissions. Local documentation links and
instruction discovery were checked, and all 10 existing Python unittest tests
passed. Application source was not changed by this import.

## Finding and limitations

**No indicators of active or malicious content were identified by the performed
static checks. This is not an antivirus-clean certification.** No clamscan,
clamdscan or yara executable was available, so no signature-based antivirus or
YARA scan was performed. Google-hosted delivery and expected image signatures
do not establish the absence of malicious content. This review cannot detect
all parser vulnerabilities or establish the safety of linked files.

The plain-text reading copy excludes images, but the full `.html.txt` archive
retains all 10 embedded reference images and original link targets. Neither
snapshot includes the externally linked Blender file itself. The source's
filename and timing mismatches are captured in `../previs-video-workflow.md`.
Model versions, provider compatibility,
pricing and source-specific creative observations remain unverified claims.
The import does not activate providers, authorize spending, change runtime
permissions or imply Karmina can already generate video.
