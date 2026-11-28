# Character autograph scope 001

## Result

All nine complete 256×256 original autograph images were visually inspected at native size, including alpha-composited contact sheets. They are distinct handwritten signatures, not the bio_name introduction labels. No drawing, candidate integration, emulator operation, UI input, upload, or change outside this new inspection directory was performed. Original source and current012 were opened read-only.

A native candidate is technically straightforward (fixed-size BC3 payload, unchanged header and container), but a faithful Korean autograph is not a mechanical font substitution. Character-specific stroke weight, slant, spacing, and flourish are the content. A uniform typeset nine-name batch would lose this quality. This is a quality/design decision, not evidence for blanket exclusion. All nine remain unresolved localization candidates; no signature is excluded merely because other text is absent.

## Exact storage and format

JAM1 multipayoff_en.group: ISO offset 352628736, size 593920. Member 0 multipayoff_en.txd: group offset 2048, ISO offset 352630784, size 591016, SHA-256 14f385b3a582f2614a4e2e0066d0e2f9a7236c0cee119930e29350a7e5632117. Fresh reads of the complete group in original and current012 compare byte-identical. This verifies all nine are still original in current012; full ISO hashes were not recomputed. Exact hashes, offsets and headers are in inventory.json and baseline.json.

Each native struct is 65628 bytes: 92-byte header plus 65536-byte DXT5/BC3 payload. 256×256, platform 5, rw_format 1280, has_alpha 1, depth 32, type 4, Xbox format 15, one mip. No mip chain, palette or frame. Transparent background; diagnostic gray/dark/light contact sheets are not actual game backgrounds. All images contain intermediate alpha and invisible nonzero RGB. Preserve unedited compressed blocks and their decoded RGBA including RGB under alpha zero, rather than globally re-encoding/flattening the image.

## Full-image inventory

Coordinates are half-open native pixels [left,top,right,bottom). Decoration rectangles are conservative protected reservations, NOT approved edit masks. All pixels remain protected until a bounded candidate mask and clean comparison reference are adopted.

### ninja_sign
- Native offset: 352630836; TXD-relative 52; SHA-256 e04696383c1e5ceb4d730dd6f375072a4deb78d3429186d1e61a23fe082b6c9f.
- Visible writing: Ninja / Fu / Hiya. Actor: Ninja Fu Hiya → 닌자 푸 히야 (PLAYER_NINJA).
- Visual finding: Three descending handwritten lines; no separate decoration.
- Nonzero-alpha bounds: [34, 11, 232, 247]; alpha range 0..233; protected decoration reservations: no distinct nontext motif identified; all letter flourishes remain part of the design.

### candi_sign
- Native offset: 352696500; TXD-relative 65716; SHA-256 9b120beba9d29c8867a0f25fd83ef2afe9c9bc8cf2ab21019838bae64bb5f3e9.
- Visible writing: Candi / Roll. Actor: Candi Roll → 캔디 롤 (PLAYER_SPANKY).
- Visual finding: Two cursive lines and separate outlined heart; preserve heart.
- Nonzero-alpha bounds: [26, 41, 232, 190]; alpha range 0..239; protected decoration reservations: [[140, 36, 180, 76]].

### master_sign
- Native offset: 352762164; TXD-relative 131380; SHA-256 71e7bac3daae873d712d370ac8364acfd62d206ed33e561f6c7ea441c84b2892.
- Visible writing: Master / Sho Yu. Actor: Master Sho-Yu → 마스터 쇼-유 (PLAYER_LAM).
- Visual finding: Two slanted narrow cursive lines; no separately readable hyphen; preserve intended name punctuation in Korean, not as an extra source mark.
- Nonzero-alpha bounds: [43, 36, 209, 214]; alpha range 0..233; protected decoration reservations: no distinct nontext motif identified; all letter flourishes remain part of the design.

### xui_sign
- Native offset: 352827828; TXD-relative 197044; SHA-256 c0b2d0306f217ce196504038aab4d2e2b0b54632e5c16ad5d2aee4c8912ec1dc.
- Visible writing: Xui Tan / Sour. Actor: Xui Tan Sour → 쉬탄 사우어 (PLAYER_XUITAN).
- Visual finding: Two broad cursive lines with long letter-entry and exit strokes.
- Nonzero-alpha bounds: [31, 68, 227, 191]; alpha range 0..236; protected decoration reservations: no distinct nontext motif identified; all letter flourishes remain part of the design.

### chop_sign
- Native offset: 352893492; TXD-relative 262708; SHA-256 f69cb83fe4774d13bad38b708556761b7b34a0e100a39e37a1c1d9a053949373.
- Visible writing: CHOP; remaining lower mark is ambiguous/pictorial. Actor: Chop & Styx → 촙 & 스틱스 (PLAYER_CHOP).
- Visual finding: Upper CHOP is legible. Lower large angular sign plus thin looping mark cannot be safely transcribed as literal Styx from pixels. Preserve entire lower area; do not insert full duo name over its art.
- Nonzero-alpha bounds: [27, 44, 234, 239]; alpha range 0..236; protected decoration reservations: [[0, 116, 256, 256]].

### lucy_sign
- Native offset: 352959156; TXD-relative 328372; SHA-256 ea3541fde46ef3e76a360218592f62c90672152be34ab3c93fade0e886cb5414.
- Visible writing: Lucy / Cannon. Actor: Lucy Cannon → 루시 캐논 (PLAYER_LUCY).
- Visual finding: Two light sloping cursive lines; no separate art or frame.
- Nonzero-alpha bounds: [32, 50, 231, 198]; alpha range 0..235; protected decoration reservations: no distinct nontext motif identified; all letter flourishes remain part of the design.

### monkey_sign
- Native offset: 353024820; TXD-relative 394036; SHA-256 8fb66c7570b1f44bf4085b315a4c6ef4d55da8c8558967bc0db93a8d0e3b9448.
- Visible writing: MONKEY. Actor: Monkey → 손오공 (PLAYER_CHIKI).
- Visual finding: Tall angular connected capitals with exaggerated O/Y and thin lower connecting flourish. Flourish and letter strokes are entangled; do not treat whole rectangle as disposable text.
- Nonzero-alpha bounds: [6, 31, 251, 250]; alpha range 0..236; protected decoration reservations: [[88, 212, 236, 252]].

### captain_sign
- Native offset: 353090484; TXD-relative 459700; SHA-256 c21e270a0a70417b6e0d52f473caa5c4717273a3d7c484f9900ca964ce9903e6.
- Visible writing: Captain / Won Ton. Actor: Captain Won Ton → 캡틴 원톤 (PLAYER_CAPTAIN).
- Visual finding: Two broad handwritten lines, lower line heavier; no separate decoration.
- Nonzero-alpha bounds: [12, 26, 251, 224]; alpha range 0..236; protected decoration reservations: no distinct nontext motif identified; all letter flourishes remain part of the design.

### shao_sign
- Native offset: 353156148; TXD-relative 525364; SHA-256 ac0ef82780fc19e87ccd912a15b9c10a758980148150440eefaf2be7cb7eeb5f.
- Visible writing: Shao / Ting. Actor: Shao Ting → 샤오 팅 (PLAYER_ANG_WU).
- Visual finding: Two loosely spaced handwritten lines with rounded dots/curves as letter forms; no independent icon identified.
- Nonzero-alpha bounds: [37, 52, 215, 204]; alpha range 0..236; protected decoration reservations: no distinct nontext motif identified; all letter flourishes remain part of the design.

## Names and source authority

Freshly read work/expanded_text_resources_006/verification.json wording_bindings, not the prior scope copy, and confirmed all nine exact strings given in the assignment. Also re-viewed Korean manual toc-02.png (printed page 1) for eight actors and cast-03.png (printed page 2) for 샤오 팅. Names match the selected catalog and manual reference; retain exact selected spelling, spaces, ampersand and hyphen. Manual reproduction source: https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR ; source identification/limitations: docs/deferred_character_names_001.md. No manual image is copied into this deliverable. Current selected wording remains development wording, with human_approval not_received and distribution_eligible false; manual evidence is not approval of new autograph art.

Chop is exceptional: the actor identity is Chop & Styx, but the readable top inscription is CHOP and lower strokes are ambiguous/pictorial. Full actor identity does not authorize replacing those strokes with “촙 & 스틱스”. Preserve lower drawing and resolve exact semantics before any lower edit. Candi heart and Monkey attached flourish likewise cannot be erased just because they lie inside the alpha bounding box.

## Known consumer and limits

Reused static route evidence only from work/character_name_image_scope_001/REPORT.md and signature_consumer_disasm.txt: multipayoff factory 0x721e9 → constructor 0x74830; setup 0x75150 picks Master/Ninja/Chop/Candi/Lucy/Monkey/Captain/Xui/Shao_Sign for actor index 0..8 via jump table 0x752cc. Drawable is 256×256 at position 240,300, retained at class+0x178. Constructor 0x24c50 resolves through 0x19e820; lookup 0x1f00a0 → comparator 0x1efd20 folds ASCII case, connecting title-case requests to lowercase native IDs. Update 0x750f2..0x7511e schedules through 0x1e100 after ~3.84 program units and clears the pending pointer. Prior event ~3.04, sequence exit ~6.0.

This supports a separate multipayoff autograph event, not biography scrolling text or bio_name film introduction. Exact gameplay entry, loaded resource lifetime, scheduled-effect final draw lifetime and actual display background remain unverified. No runtime claim is made. Source/current012 native equivalence does not itself freshly prove current012 code equivalence. A later runtime test must enter before the load boundary on the exact candidate build and observe the real autograph event, without contaminating a user session.

## Bounded first development candidate, not produced

Recommend only lucy_sign first: “루시” / “캐논”, two rising handwritten lines, thin-to-medium irregular strokes, original light neutral ink/alpha character, generous transparent margins. It has no independently identified picture or heart and offers a clean style/legibility test. Keep the other eight natives and every other group byte identical. Do not extrapolate acceptance to the nine-asset population.

Proposed block-aligned maximum write envelope for Lucy: [28,48,236,200). This encloses original alpha bounds [32,50,231,198). Protect all pixels/BC3 blocks outside it, the complete 92-byte native header, TXD/JAM metadata, offsets, sizes, padding and all other assets. Before drawing, adopt a text-free transparent clean reference for this envelope; retain original bytes elsewhere. Freeze editable block indices and exact protected decoded pixels; do not silently sacrifice hidden RGB. No final mask or clean reference was adopted during inspection.

First prove an unchanged native/container round trip. Then compare source and candidate at native scale on dark/gray/light and, later, actual in-game background. Require exact Korean name reading, no clipping, no opaque box, preserved characterful handwritten feel, original layering/alpha intent, exact outside-mask block/pixel identity, repeat-build hashes and stored-final-byte verification. Drawing style and semantic expansion need human review before integration/release. Plain sans-serif is an explicit lower-fidelity alternative, not a faithful-equivalence claim.

Candi is a useful second boundary test if Lucy succeeds: preserve at least [140,36,180,76) containing the heart and its surrounding transparent blocks, placing Korean strokes outside it. Chop and Monkey should not follow automatically: their protected-art/letter segmentation needs a separate deliberate review.

## Files and preservation

contact_dark.png, contact_gray.png and contact_light.png: local-only original 3×3 contact sheets, complete images at 1:1 native size. decoded/: source PNGs. native/: exact unchanged native structs. inventory.json: offsets, full hashes, per-asset names, alpha histogram and protected reservations. inspect.py: source-only reproducible extraction/audit. baseline.json: fresh complete-group equality proof. No distributable asset, patch or release was created. Source-derived images/native structs must remain local and must not be uploaded, committed or redistributed.
