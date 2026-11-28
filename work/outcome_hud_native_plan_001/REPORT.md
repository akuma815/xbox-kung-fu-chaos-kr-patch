# Outcome HUD native plan 001

## Result and immediate observed issue

Static preparation passes for 11 exact existing working phrases / 12 event identities. PASS is the green **fe_pass**, not hud_breakeven. Its original 256×64 native and payload remain byte-identical in the actual named ISO009 global_en.group member. A single later texture replacement would affect both PASS events12/13; their selection and animation identities must remain separate. The user's ISO008 observation “pass break-even 영어로 나와” is an observation, not a screenshot- or locale-bound trace. This work independently establishes the still-English PASS asset in009, without claiming which frame or language the user saw. BREAK-EVEN is a separate movie-grade asset, outside this eleven-asset plan and already handled by the parent's009 grade work.

Only this new directory was created. No artwork, native edits, TXD/JAM/ISO changes, build, UI, process, live HDD, EEPROM or emulator access. No wording changes, human approval, mask adoption, distribution eligibility or runtime pass.

## Fixed phrases and exact geometry

Half-open bounds [left,top,right,bottom]. All source PNGs were individually opened at native size in this task and hash-matched; these are decoded assets, not game screenshots. All dimensions and formats were reparsed, not borrowed from other HUD families. Detailed source and actual009 offsets, complete alpha histograms, color statistics, header hex, alpha row runs, source identities and two exact block-mask proposals per texture are in the JSON files.

| Texture / event | Exact working phrase | Native → base | Source alpha bounds | Source-snapped mask | Editable/protected blocks |
|---|---|---|---|---|---|
|sudden_death / 5|서든 데스|512×64 → 512×64|14,0,496,61|12,0,496,64|1936/112|
|hud_fail_lives / 6|실패 - 목숨 소진|512×64 → 512×64|7,4,505,57|4,4,508,60|1764/284|
|hud_fail_must_kill_the_boss / 7|실패 - 보스를 물리쳐야 한다!!!|512×128 → 512×128|16,8,497,117|16,8,500,120|3388/708|
|fe_fail_boss_wins / 8|실패 - 보스 승리|512×64 → 512×64|5,0,502,64|4,0,504,64|2000/48|
|fe_fail_get_more_stars / 9|실패 - 별을 더 받아라|512×64 → 512×64|3,8,507,55|0,8,508,56|1524/524|
|hud_fail_must_smash_door / 10|실패 - 문을 부숴야 한다!!!|512×128 → 512×128|12,9,497,116|12,8,500,116|3294/802|
|fe_fail / 11|실패|256×64 → 256×64|55,0,196,62|52,0,196,64|576/448|
|fe_pass / 12,13|통과|256×64 → 256×64|55,0,211,62|52,0,212,64|640/384|
|hud_the_end / 14|끝|256×64 → 256×64|10,8,249,60|8,8,252,60|793/231|
|hud_defeat_boss_to_pass / 20|보스를 물리쳐야 통과!!|512×128 → 512×128|80,6,434,124|80,4,436,124|2670/1426|
|hud_boss_defeated / 21|보스를 물리쳤다!!!|512×64 → 384×48|20,4,492,56|20,4,492,56|1534/514|

## Individual visual treatment and capacity

- sudden_death: red, angular single-line SUDDEN DEATH, integral bright bevel/shadow; tall strokes touch the canvas top. 서든 데스 should retain its conventional neutral rule name, without inventing one-hit/overtime mechanics.
- hud_fail_lives: red single-line FAIL-OUT OF LIVES. Keep failure and reason together. Korean spaces/hyphen remain the fixed phrase, not two separately selected resources.
- hud_fail_must_kill_the_boss: red two-line FAILED - YOU MUST / KILL THE BOSS!!!. Longest fixed Korean phrase is the main layout pressure. Preserve boss obligation and triple exclamation. A later two-line layout may wrap at existing spaces but must not shorten words; no line break adopted here.
- fe_fail_boss_wins: red single-line FAIL-BOSS WINS, alpha reaches both top and bottom. Existing source envelope leaves only48 protected blocks; added bevel or ascender clearance cannot silently expand it.
- fe_fail_get_more_stars: red single-line FAIL-GET MORE STARS. Original almost fills horizontal canvas. Its source-snapped vertical capacity is48 pixels; a wider-height proposal can recover64 at the cost of more editable blocks. Stars mean rating/qualification, not collectible pickups.
- hud_fail_must_smash_door: red two-line FAILED - YOU MUST / SMASH THE DOOR!!!. Preserve the separate door requirement and emphatic punctuation. Same two-line tradeoff as boss failure.
- fe_fail: red FAIL, centered compact ink in a256×64 canvas. 실패 can preserve compact optical width instead of filling unused transparent margins.
- fe_pass: vivid green PASS with dark green integral shading, not white tint applied to a grayscale mask. 통과 is fixed; keep green and the two events. Source envelope160×64 is technically ample but font/style still needs visual review.
- hud_the_end: gold/yellow and warm bright upper bevel, one-line THE END. 끝 remains neutral. Its one syllable should not be stretched to the original239-pixel visible width merely to fill the mask. This is not proven whole-game victory.
- hud_defeat_boss_to_pass: red two-line DEFEAT BOSS / TO PASS!!. Requirement prompt, not completed defeat notice. Its centered source envelope356×120 is narrower than the native512 canvas; the wider proposal offers504×128, but neither is adopted.
- hud_boss_defeated: green one-line BOSS DEFEATED!!!. Native512×64 is consumed at384×48: snapped472×52 ink envelope becomes354×39 base units. Seven Hangul syllables plus spacing and punctuation need checking at0.75× and during the opening scale, not just native pixels. This notice alone does not establish PASS.

Each visible asset contains text with integral bevels/shadows, no separate scenic background or emblem. Black-looking exterior is transparent; do not paint black rectangles. Preserve red failures/requirements, green success/completed notice, and gold neutral ending distinctions. Matching the angular original provides visual continuity but risks Hangul internal stroke congestion. A cleaner bold Korean style trades original texture detail for legibility. No font, style, layout or quality tradeoff is adopted. Source-snapped bounds preserve more native bytes; wider-canvas alternatives improve capacity but enlarge the changed footprint and may alter optical balance. Unused transparency is not permission to edit.

## Native invariants, masks and clean references

All33 known EN/DE/FR target natives are platform5, raster0x500, alpha1, depth32, mip1, type4, Xbox format15 BC3/DXT5. Native header92 bytes; payload=width×height bytes. Row-major4×4 blocks,16 bytes each, address=payload+16*((y//4)*(width//4)+x//4). Each local block uses RGB565 endpoint/interpolation and independent alpha selectors; there is no shared indexed palette. Preserve dimensions, all header bytes, filterAddressing0x1102, RW chunks/extensions, names, siblings, JAM records/member boundaries/padding and unrelated current009 changes. Filter0x1102 is consistent with previously documented LINEAR/U-WRAP/V-WRAP; final sampler override and blend are not established.

plan.json contains exact editable/protected integer block lists for source_snapped and wider_canvas proposals. Alpha runs record actual visible ink, not the broader mask. Clean-reference rule: independently decode source BC3; write RGBA(0,0,0,0) inside the proposed rectangle and retain exact decoded RGBA outside; SHA256 is recorded for each alternative. This is a deterministic proposed reference, not generated/adopted artwork. Preserve outside native bytes AND decoded RGBA, including RGB under zero alpha. All22 alternatives have nonempty protected blocks. Partition, source-ink coverage, block alignment and protected-write negative checks pass. Future edited-native tests must additionally reject header/sibling changes, overlap, alpha spill and any unlisted final difference.

## Source and actual009 no-op proof

Source ISO named container extents were compared with extracted/disc. JAM members were parsed by name and textures by native identity. All33 source native/TXD/JAM retained-block no-ops pass with zero changes. Independent BC3 decoding agrees with Pillow within one channel unit and Pillow exactly matches frozen PNG pixels. These are retained-native-block round trips, NOT lossy re-encoding identity claims.

Fresh XDVDFS resolution of the actual009 ISO finds the named global_en.group exactly equal to current009 working JAM; named member global_en.txd exactly matches current009 TXD. All11 English natives equal original. Current English native/TXD/JAM no-ops pass. Actual009 German and French complete named archives also equal their original extracted archives, so the33-source no-ops bind all three locales in009. Locale equality does not authorize replacing DE/FR or prove which dictionary is resident.

Artifact: build\poc_integrated_1010_009\KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso

Inherited independently pinned whole-ISO SHA256: d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd. Whole ISO not redundantly rehashed; named extents freshly read.

Group SHA256: 73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084

TXD SHA256: 529de22cfe03209067dcba5a9fb0568f838a66850d2f35e160b7ec64e3bca806

XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce

## Consumer, animation, color and compositions

352 original/actual009 code/data slices pass equality, including prior source-only outcome dispatch, all27 banner descriptors, loader, sprite factory/binding/queue, outcome predicates, timed programs and newly read constants. plan.json binds the original evidence paths/hashes and records every check. Reuse is based on matching bytes, not a similar title or HUD family.

The table at0x2D8030 uses27 records×16 bytes. Loader0x16C700 retains named lookup results at owner+D4/+140. Resident dictionary lookup0x19E820 uses traversal0x1EFEB0/callback0x19E7F0 and base0x393670. Creator0x16CB70 records enum, age0, vertical-offset argument and program pointer. Draw slice0x16CCA0..0x16CE5A binds retained handles through sprite vtable+10/+14 and queues at0x38DA10 under mode/flag guards. This establishes static lookup/selection/queue, not locale load/residency or GPU output.

0x16D050 resets center=(320,240-callerOffset), depth1 and descriptor width/height every update. For ordinary finite age t<0.25, width and height multiply by 1/(1+5*(1-t/0.25)); source scale starts1/6 and approaches1. At/after0.25 the base dimensions apply. Unless global[*38D6D0+0C]&0x78 suppresses it, post-opening x/y get independent pseudo-random jitter (rand15*0.0002441480755805969-4)/(1+20*(t-0.25)). This is source arithmetic, not a pixel-perfect viewport prediction. The opening computes white RGB plus alpha byte converted from255*t/0.25 at event+28. Checked queue code does not visibly copy that field, so final tint/alpha modulation remains unresolved. Constructor descriptor values0x302/0x303 resemble alpha blend factors but do not establish the final hardware blend state. Native RGB therefore remains essential.

0x16D1D0 consumes at most one due28-byte record per invocation, advances its pointer, then opcode0 signals termination, opcode1 calls0x16CF60 with normalized placement and size derived from current event geometry, opcode2 calls0x16CE60. These are timed effect/termination programs, NOT banner scaling keyframes. Exact raw records and both float/integer field views are in plan.json. Finite program parsing stops at opcode0:

- 0x2d7228: 1 records including terminal; terminal timestamp 1.0.
- 0x2d7244: 1 records including terminal; terminal timestamp 9999.0.
- 0x2d7440: 16 records including terminal; terminal timestamp 9999.0.
- 0x2d7b98: 16 records including terminal; terminal timestamp 1.75.
- 0x2d7d58: 26 records including terminal; terminal timestamp 99992.1015625.

SUDDEN DEATH enum5 uses2D7228. Fail/reason enums6..11, PASS12 and THE END14 share2D7244. PASS13 uses2D7440 with additional effects. Boss prompt20 uses2D7B98; completed notice21 uses2D7D58. Large9999/99992.1015625 terminal timestamps are actual source float values, not measured on-screen lifetimes; lifecycle/clearance can end objects sooner.

Composition constraints from the byte-rechecked outcome report:
- Failure states4/16 may queue door failure10 first, then one reason6/7/8/9 with priority lives→boss obligation→boss wins→stars. Door and reason are not mutually exclusive. Reasons typically use vertical offset60, with two-line boss/door85. A movie-grade banner may also be queued.
- Success states8/32 can still select qualification failure when grade<3. Qualified rated path selects PASS12 with60; mode2 selects PASS13 with60 or0 depending branch. Both use the same pixels.
- THE END14 occurs on a failure-state branch with0; do not infer whole-game victory. BOSS DEFEATED21 is a separate latched terminal notice with118. Boss requirement20 uses80 under its own guards. SUDDEN DEATH5 uses0 on its threshold crossing.
- Thus unchanged center-y values include240/180/155/160/122 for offsets0/60/85/80/118. Concurrent banners/grades and effect sprites require actual overlap and legibility review; this plan does not assert that all queued items remain simultaneously readable.

## Finite next gates

1. Keep the11 fixed phrases. Parent/human chooses treatment/masks/clean reference and later reviews glyph fit, angular-style tradeoff and line breaks, prioritizing observed PASS, longest two-line requirement, and0.75× completed notice. This plan is not adoption.
2. Future encoder must be generic for these exact format/dimensions and preserve nonoverlapping protected blocks/header/siblings. Re-resolve named current baseline, no-op before modification, validate final named writes and decoded alpha/color. Do not blindly use locked/film/rank hard-coded codecs.
3. Authorized future runtime must cross English load, identify shared PASS12/13 paths, qualification failure combinations, boss requirement/completed states, wider/two-line size boundaries and lifecycle transitions. Check opening-scale readability, actual blending/tint/sampler and background contrast. Runtime NOT_RUN.

## Reproduce

Run python -B verify_plan.py, python -B supplement.py and python -B final_checks.py in this directory. Existing JSON is recomputed and equality-checked, not overwritten. Only this directory is writable by these task scripts. write_report.py reproduces this report and SHA256 manifest. No imported verifier main routine or whole-ISO hashing is invoked. SHA256.json freezes report/code/data files (except itself).
