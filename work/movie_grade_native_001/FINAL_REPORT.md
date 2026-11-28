# Movie-grade native candidate 001

## Result and limits

Static development candidate PASS for all five parent-selected Galmuri candidates. Independent artifact review PENDING. Human wording, art and release approval NOT GIVEN. Runtime NOT RUN. This is not a new ISO or a release candidate. No original, prior output, exactISO008, configuration, emulator, GUI or cloud transfer was changed. All writes were confined to this new directory.

The exact fixed wording is 초대박 / 뜻밖의 흥행작 / 본전 / 망작 / 비디오 직행. Selection rationale and hashes are in selection.json. This adopts only the existing whole-block masks and transparent clean references for provisional development. Gold top-two, green break-even and red/pink bottom-two distinctions remain. Pixel/arcade style, narrower short phrases, and incomplete reproduction of distinct top-two bevels remain human presentation tradeoffs.

## Exact output

- TXD SHA256: 529de22cfe03209067dcba5a9fb0568f838a66850d2f35e160b7ec64e3bca806
- JAM SHA256: 73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084
- Baseline TXD: 5a3a007d669833c0d3f7ae1dddb4fc6e546b48a24fe003703ec3a69a0c8723d6
- Baseline JAM: cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8
- Changed blocks: 3,070. Changed bytes: 42,553. TXD remains 3,607,720 bytes; JAM remains 3,934,208 bytes.

JAM member and native locations are freshly resolved from names and structure headers. All 73 native boundaries and 58 member records remain exact. The 92-byte native headers, dimensions, format, one mip, chunk metadata, siblings, padding and every non-target byte are preserved. Existing eleven HUD edits, 잠김, fonts and strings therefore remain byte-exact. Source-first write_plan.json records exact original/final bytes before application; immutable source checks, mask bounds, overlaps, final full-TXD difference and outer-JAM exactness are enforced. Full-TXD/JAM inverse restoration is exact.

## Verification

- Retained-native no-op: zero changes, exact current008 identities. This is not a claim that lossy encode/decode returns source bytes.
- Both complete encodes were byte-identical. Canonical alpha-weighted BC3 general helpers were imported, never a frozen producer mutation main.
- Correct four-color BC3 reference decoder checked against Pillow; maximum per-channel difference <=1. texture2ddecoder 1.0.6 is not used because its endpoint-order bug is known.
- Font file, cmap, every literal, recipe, all source artifacts and chosen PNGs are hash-bound. Rendering only the pinned recipe functions reproduces each selected PNG exactly.
- Protected native blocks and decoded RGBA, including hidden RGB, remain exact. Clean references match their adopted hashes.
- All five alpha planes are exact to selected art, with zero alpha error, exact support and bounding boxes, no alpha spill or clipping. Clean replacement plus recipe identity and zero source alpha outside masks establishes no residual English layer.
- 16 controlled negative cases rejected: stale source/expected bytes, overlap, invalid block, wording/art/font-recipe mismatch, four protected payload mutations, straight-to-video header mutation (its protected payload denominator is zero), wrong current candidate, sibling, JAM metadata and truncation.

## Compression quality

These are measured errors, not a human acceptance threshold. Visible-support means exclude transparent padding. Maximum RGB error is a localized channel difference, not whole-image average.

| Texture | Blocks | Bytes | Visible RGB mean/max | Premultiplied visible RGB mean |
|---|---:|---:|---:|---:|
| hud_colossal_hit | 1073 | 15085 | 3.652 / 69 | 3.490 |
| hud_sleeper_hit | 1092 | 15478 | 4.475 / 69 | 4.305 |
| hud_breakeven | 322 | 3909 | 8.297 / 59 | 8.075 |
| hud_turkey | 166 | 2272 | 4.658 / 35 | 4.456 |
| hud_straight_to_video | 417 | 5809 | 4.355 / 53 | 4.143 |

Detailed alpha/composite errors and native/payload/decoded hashes are in review.json and candidate_001/verification.json. Individual exact full native structures and BC3 payloads are retained alongside the combined TXD/JAM.

The actual consumer and 75% comparison sheets were visually inspected after encoding. The five phrases remain legible in these static diagnostics; no old English, clipping or stray alpha was seen. BC3 visibly quantizes some small bevel/highlight colors, especially green, while the glyph silhouette is exact. Sleeper retains native bbox [105,7,415,57], including its 1px left/right margin inside [104,4,416,60]; no extra pixels were consumed. Its 256x32 and 192x24 reductions remain the critical real-game review targets. These sheets show source / selected art / actual decoded BC3 on dark, gray and light, not gameplay.

## Reproduction

Run from this directory with PYTHONDONTWRITEBYTECODE=1:
- python pipeline.py --output NEW_NOOP_DIRECTORY
- python pipeline.py --selection selection.json --output NEW_CANDIDATE_DIRECTORY
- python verify.py

Output directories must not exist and must be direct children of this directory. Candidate paths are fixed in verify.py to the frozen candidate_001. The default verifier is read-only, validates every frozen file hash, rerenders in memory, reapplies the plan in memory, tests inverse restoration and negative mutations. Its --record mode is create-only evidence generation, already used; do not rerun it against existing evidence. No failed candidate or repeat rewrite occurred. All binaries were created only once.

Remaining gate: independent review of this exact candidate followed by a separate authorized integration decision. English locale loading, all five normal-play grade routes, animation, GPU tint/blending/filtering, clipping and readability against actual gameplay remain unverified. No human art/wording/release acceptance is implied.
