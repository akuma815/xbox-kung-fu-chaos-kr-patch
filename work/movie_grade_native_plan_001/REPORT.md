# Movie-grade native plan 001

## Result and hardest gate

Static preparation PASS for five fixed working phrases. No artwork rendered, no game/archive/image changed, no build, transfer, installation, GUI, input or runtime operation performed. Only this new directory was written. This is a technical plan, not artwork adoption, human wording approval or distribution eligibility.

The main readability risk is **뜻밖의 흥행작**. Its original native texture is 512×64, but the banner consumer's base dimensions are 256×32. The proposed 312×56 editable envelope therefore occupies only 156×28 base display units. Six Hangul syllables plus a space must preserve clear internal strokes after half-size sampling, BC3 compression, source-style shading and animation. Native-size legibility alone is insufficient. No shortening, line break, font choice or expanded envelope has been adopted.

## Fixed population and exact bounds

All bounds are half-open [left,top,right,bottom]. Masks are proposals, not permission to edit. Source alpha row runs, exact integer editable/protected block lists and deterministic clean-reference hashes are in exact_masks_and_format.json. Full identities, alpha histograms, original/current offsets and no-op results are in source_and_noop.json.

| Grade / enum | Texture / working phrase | Native → consumer base | Nonzero-alpha bounds | Editable envelope | Editable / protected blocks |
|---|---|---|---|---|---|
|5 /15|hud_colossal_hit / 초대박|512×64 →256×32|82,6,441,60|80,4,444,60|1274 /774|
|4 /16|hud_sleeper_hit / 뜻밖의 흥행작|512×64 →256×32|106,4,416,60|104,4,416,60|1092 /956|
|3 /17|hud_breakeven / 본전|256×32 →256×32|51,0,209,29|48,0,212,32|328 /184|
|2 /18|hud_turkey / 망작|128×32 →128×32|14,3,116,29|12,0,116,32|208 /48|
|1 /19|hud_straight_to_video / 비디오 직행|256×32 →256×32|3,3,254,30|0,0,256,32|512 /0|

The whole straight-to-video payload is inside its snapped envelope; it has **zero protected payload blocks**, not an accidentally omitted protection check. All native headers, chunk metadata, siblings and surrounding container bytes remain protected. Its future negative protection test must target a header/sibling byte instead of assuming an outside payload block exists.

The five original PNGs were viewed individually and hash-bound to the current wording index. Visible content is text with integral bevels/strokes/shadows, without a separate scenic background or emblem. The first two are gold/yellow with different dark/light shading; break-even is green; turkey and straight-to-video are red/pink. Preserve these grade-specific visual distinctions rather than converting the group to a uniform white mask. Black-looking exterior is transparent, not an opaque background. Integral text shadows are editable text treatment, not a separate protected decoration.

Proposed clean comparison reference: exact decoded RGBA outside the envelope, RGBA(0,0,0,0) inside. Its hash is reproducible and checked against both independent BC3 decoding and source PNG pixels. No clean PNG was written or adopted. Visible-alpha row runs distinguish actual source ink from the broader edit envelope. Keep all pixels outside the envelope and all their native blocks exact, including RGB hidden under zero alpha. No use of additional transparent canvas is implied.

## Native format and no-op identities

All five are Xbox RenderWare native platform5, raster0x500, alpha1, depth32, one mip, type4, Xbox format15: BC3/DXT5. There is a 92-byte native structure header. Payload size=width×height bytes; block grid=width/4 by height/4; blocks are row-major, 16 bytes per 4×4 pixels. Block address=payload+16*((y//4)*(width//4)+x//4). There is no shared indexed palette: BC3 has local RGB565 endpoints/interpolation and independent alpha selectors.

Every header has filterAddressing0x1102, interpreted as LINEAR/U-WRAP/V-WRAP by the previously documented Xbox RenderWare convention in rank_penalty_native_plan_001/FILTER_ADDENDUM_001.md. This supports bilinear-style size diagnostics; it is not proof of the final Xbox GPU sampler, blend equation, UV pixel centers or exact preview equivalence. Preserve the complete header bytes.

Known same-name inventory: 15 natives, five each in global_en/de/fr. Their native hashes differ between locales. All fifteen source native/TXD/JAM retained-byte no-ops pass, with original named JAM member lookup and original ISO extent compared against extracted files. English independent BC3 decoded RGBA exactly matches Pillow and the frozen PNGs (maximum channel delta0). All five English natives remain exactly original in current008. Current native/TXD/JAM retained-block no-ops also pass. This is **not** a lossy decode/re-encode byte-identity claim. Locale variants are inventoried, not authorized for replacement; actual selected locale residency remains open.

## Actual current008 binding

Manifest resolved exactly build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso, length3482644480, independently pinned SHA25691c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56. No redundant full ISO hash was performed. The independent008 FINAL_REPORT.md was hash-checked at285cad606e1902139935ab52f79453b92367d2fa6c44212afc691934d09055db. Producer manifest 'pending' is historical, not the latest independent status.

Fresh XDVDFS name resolution finds global_en.group at sector1698400, size3934208. The actual named extent exactly equals the newest combined group, SHA256cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8. Its named global_en.txd member starts4096, size3607720, SHA2565a3a007d669833c0d3f7ae1dddb4fc6e546b48a24fe003703ec3a69a0c8723d6. This is neither007 nor either separate film/rank candidate.

Payload offsets TXD / JAM / actual008 ISO:
- colossal:473872 /477968 /3478801168
- sleeper:2451984 /2456080 /3480779280
- breakeven:510992 /515088 /3478838288
- turkey:519312 /523408 /3478846608
- straight-to-video:1328784 /1332880 /3479656080

Future writers must resolve names and assert identities again, not blindly use these offsets. Everything outside the five proposed envelopes remains byte-protected, including existing eleven HUD replacements, 잠김, fonts, strings and all other image data. This stage has made zero changes to them.

## Connected static consumer and meaning

current008_and_consumer.json records exact XBE named-extent identity, original/current slice equality, source table/name/animation bytes, grade/catalog correspondences and actual ISO payload addresses. All58 inherited code/table slices checked byte-identically in both original and actual008 executable. All five texture-name strings and bounded animation-program data also agree. This extends prior source-only evidence to this exact patched revision.

- Banner table0x2D8030 has27 records, stride16. These five are enums15..19; table dimensions match the base sizes above, not uniformly native sizes. Their distinct animation pointers are0x2D7600,0x2D7440,0x2D7328,0x2D7298,0x2D7260. Bounded raw program ranges are retained; range length is not asserted as a complete instruction count or duration.
- Grade helper0x1957C0 compares the virtual+BC result against five thresholds from virtual+B8. Jump table0x16BD04 targets0x16BB64/0x16BB50/0x16BB3C/0x16B99C/0x16BB28 for grades1..5; preserved instructions select enums19/18/17/16/15. A zero return is possible; no banner is assigned to zero here. This claim is limited to this dispatch branch, not every outcome mode.
- Exact terms match IDS_STORY_SCORE_FIVE/FOUR/THREE/TWO/ONE in the original catalog referenced by the authored/reviewed package, and the unchanged latest graphics_wording_worklist_008. These are movie-success grades, **not player ranks1st..4th**. They remain independently reviewed working proposals with human_approval=false. Approval of the unrelated 라이트! correction does not approve these five.
- Loader0x16C700 iterates27 names, retains handles at owner+D4/+140, and uses resident dictionary lookup0x19E820 (dictionary traversal0x1EFEB0/callback0x19E7F0, base0x393670). This proves lookup mechanics, not English container loading or texture lifetime.
- Creator0x16CB70 records enum/animation;0x16D050 reads record+4/+8 and applies time-dependent geometry;0x16D1D0 interprets28-byte timed records. The checked0x16CCA0..0x16CE5A path binds retained handles through sprite vtable+10/+14 and queues at0x38DA10. Mode/flag guards can suppress drawing.
- Constructor descriptor contains0x302/0x303 and0xFFFFFFFF. Numeric resemblance suggests alpha blending/white tint conventions but does not prove final rendering state. An alpha-high-byte/white-RGB value computed at event+28 is not visibly copied by the checked queue slice. Final tint/modulation remains unresolved.

## Finite next gates

1. Parent/human chooses source-style font/layout treatment without changing the five fixed working phrases. Hard boundary: evaluate 뜻밖의 흥행작 at half-size baseline and smaller animated states, not just512×64. Preserve gold/green/red distinctions and text treatment. Reject alpha spill rather than silently widening masks. No artwork was made at this stage.
2. Before edited-native acceptance, adopt the clean comparison reference and masks, verify glyph coverage, BC3 alpha/color quality, exact protected RGBA and native bytes, nonoverlapping expected block writes, current008 no-op baseline and final named-resource checks. Do not use hard-coded locked/film/rank encoders blindly. Straight-to-video needs the zero-protected-block special case above.
3. Meaning remains faithful to reviewed drafts. The residual presentation issue is whether modern readers understand 비디오 직행 as the lowest period film-distribution joke; do not silently modernize it or reorder it relative to 망작. Any wording change needs a separate decision.
4. When permitted, cross actual English resource loading and observe shared selection/residency, all five grade/animation distinctions, transitions, GPU sampling/blend/tint, clipping and readability against gameplay. Static tables and a queued sprite do not prove normal-play reachability, frame visibility or rendering. No transfer/emulator permission is inferred.

## Reproduction

Run verify_plan.py, supplement.py and masks.py from this directory with the existing Python environment. Existing JSON outputs are compared in memory, not overwritten. Source code pins and output hashes accompany the report. Scripts do not run imported verifiers' main routines or hash entire ISO images. Runtime NOT_RUN; development-only preparation.
