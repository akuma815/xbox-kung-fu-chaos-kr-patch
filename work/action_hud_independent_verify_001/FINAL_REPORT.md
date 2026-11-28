# Independent action HUD native verification 001

**PASS: static development-candidate scope only.** No material mismatch discovered. Human artwork approval remains pending. Runtime, gameplay, actual locale loading, motion, tint, GPU sampling and distribution eligibility are NOT proven. No ISO was read or created by this review. No UI, input, game process, live HDD or EEPROM access occurred. Writes are confined to this verification directory.

## Frozen identity

- Candidate TXD SHA256: 999f21d10a5fde4cc90ff35516c21442ff12f256a3119a123ee42fd6062b4dcf
- Candidate group SHA256: 088b0d3422e14c39ee401318a89c3e0f1f1be27d0d64fa33a97f3088ad09df10
- Input final_hashes.json SHA256: b19926b09cd05d8e34e2f0c3dc84daca7f3c2829a14d42f078fe57b886ba4805
- Input selection.json SHA256: e66267951a243c9b05175d27088208ef5ef9fbaa93357c0557bf7544ed348004
- Input FINAL_REPORT.md SHA256: cc1e0ba58eff6a5f51850658fcd952034c52b94303587652e8ddedc6001a71ff
- All 768 inspected frozen input files have identical before/after SHA256 records. This is the declared evidence corpus, not every file in the project or the whole ISO.

## Independent structural result

A new standalone verifier parsed RenderWare chunk boundaries, named natives and JAM member tables without importing or executing producer verification functions. The original extracted and cumulative009 selected natives are byte-identical before the new changes. Current009 and candidate each contain 73 natives in the 3,607,720-byte TXD, with 58 members in the 3,934,208-byte group.

All 14 selected natives retain their complete 92-byte headers, original dimensions, format15 BC3 and one mip. The selected payload denominator is 4,608 blocks: 4,408 editable and 200 protected. Exactly 3,792 blocks differ, containing 47,339 changed bytes. The complete TXD diff is confined to the independently reconstructed editable blocks. Expected-write identities, before/after bytes and offsets exactly match the independently derived write set without overlaps. All 59 other natives and all 57 other group members are individually compared and hashed. Every remaining byte, including chunk headers, metadata and padding, is identical.

Reversing the complete actual block differences restores the entire current009 TXD and group exactly. Persisted no-op TXD/group are identical to current009. See native_results.json and protected_identity_hashes.json for denominators and identities.

## Art and decoder result

All 14 phrases, punctuation, spacing and control tokens match the frozen authored/plan records. Independent Galmuri glyph rendering reproduces every selected RGBA image exactly, with the exact Trip24_no_shadow/native.png variant. Font identity and cmap entries are checked. Masks are reconstructed from the original wider_canvas proposal, including the full-canvas hud_double case.

Clean references and selected composites match their pins. Alpha values and support are exact. Protected RGBA, including invisible RGB, and encoded protected blocks are exact. Art outside the mask has zero alpha; fully transparent input art has canonical zero RGB. Independent BC3 decoding matches persisted native PNGs exactly and Pillow within one channel value. Three endpoint-order fixtures confirm always-four-color BC3 behavior for c0<c1, c0=c1 and c0>c1.

## Consumer and visual review

All 47 descriptor records were independently read from pinned original XBE evidence, including token width/height. Consumer code/constants and 522 font/consumer corpus pins were rechecked. Native dimensions and unchanged KO/KILL/digit identity are resolved by name. This preserves the distinction between 64px source textures and 32-unit descriptor height.

All 40 candidate neighbor cases and their 40 source counterparts reproduce pixel-exactly: ten recipes at base, trough, terminal .95 and .99. All have zero alpha>=32 neighbor-overlap pixels. The terminal samples use cubic horizontal growth and linear vertical squash from the pinned addendum, not uniform scaling. All 378 source/art/BC3 image tiles in the three descriptor-correct boards reproduce exactly.

Viewed all14 at native size, minimum-consumer diagnostic and75% stress size, plus all40 candidate neighbor cases. Selected art and actual BC3 appearance closely track. No new clipping, omitted glyph or visible neighbor collision was found in these static views. Long phrases are denser at75% and shorter Korean labels occupy much less width than the source. Square Galmuri styling, narrow short words and Trip's1px side margins remain human-review tradeoffs. The .99 terminal view is faint and stretched by design; late fading is not a full-readability acceptance gate. Taunt/counter style applicability remains provisional.

## Negative controls and limits

106 in-memory corruptions are rejected by the independent audit: all59 siblings, all14 selected headers, protected blocks, dictionary/JAM metadata and padding, truncation, wrong phrase/art/mask, stale pins, overlap, missing writes, wrong writer/offsets and stale inverse/write bytes. These tests validate the independent audit's rejection, not an unperformed invocation of the producer build's rejection paths.

The report does not establish whole-ISO identity anew, a rebuild of the earlier cumulative009 stages, runtime reachability, GPU output or release readiness. Existing upstream ISO009 evidence is pinned and inherited only within its declared scope. No human approval is implied.

Reproduce: python verify_independent.py. It reads frozen inputs and rewrites only the JSON diagnostics in this directory. It never imports producer code or modifies game assets.
