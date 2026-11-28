# Biography introduction name natives 001

Status: mechanically verified non-distributable development component. Selected output: candidate_002. Runtime NOT_RUN. No ISO produced. Wording and artwork are not human-approved for distribution.

## Outputs
- candidate_002/dojo_deleted_scene_en.txd: 148648 bytes; SHA256 93692ec8c7b43c32fb1ceb71ddcaf75c1e6c96784343f7228e937d7fec4f62bd.
- candidate_002/dojo_deleted_scene_en.group: 151552 bytes; SHA256 7a3af0cbf85b1cf2d00cab3c8366e010b526f434acb87c6265a9fe8ed4a9e5a2.
- Nine complete .native files, source/art/prepared/decoded/clean-reference PNGs and per-image masks.
- review_dark.png, review_gray.png and review_light.png compare original/prepared/decoded at native scale, not screenshots.

## Exact selected wording and fixed typography
Galmuri11 Bold, 24 pixels, 245/245/245 white-gray face, 1-pixel black outline; no shrink, abbreviation, or wording change. Font SHA256 5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af. Font name/cmap/license and Pillow/FreeType versions are recorded in verification.json. License: SIL Open Font License 1.1, https://openfontlicense.org. Full Unicode cmap coverage checked. Exact draft_text and UTF-8 identities checked against selected_name_authority.json; complete selected strings.inf was freshly found byte-identical in the actual current011 appended global group.

Name | Exact development string | Measured stroke box | Actual alpha bounds
---|---|---|---
bio_name_cap | 캡틴 원톤 | [108, 24] | [74, 20, 180, 44]
bio_name_spa | 캔디 롤 | [84, 24] | [86, 20, 168, 44]
bio_name_nin | 닌자 푸 히야 | [142, 24] | [57, 20, 197, 44]
bio_name_lam | 마스터 쇼-유 | [144, 24] | [56, 20, 198, 44]
bio_name_cho | 촙 & 스틱스 | [140, 24] | [58, 20, 196, 44]
bio_name_chi | 손오공 | [74, 24] | [91, 20, 163, 44]
bio_name_xui | 쉬탄 사우어 | [132, 24] | [62, 20, 190, 44]
bio_name_sha | 샤오 팅 | [84, 24] | [86, 20, 166, 44]
bio_name_luc | 루시 캐논 | [108, 24] | [74, 20, 180, 44]

All nine sources were individually viewed before modification. All nine decoded output images and dark/gray/light review boards were viewed after encoding. Complete glyphs are legible and unclipped. Parent separately viewed candidate_002/review_gray.png and found all nine names complete, legible and centered. These observations select a development image only, not user presentation approval.

## Boundaries and source-first construction
Each image is 256x64, one mip, platform5/DXT5. The editable half-open mask is [0,16,256,48). Header92 bytes and native ranges [0,4188) and [12380,16476) remain byte-identical, including filter flags, format, names and dimensions. All protected decoded RGBA, including RGB under zero alpha, compares exactly. Clean reference is transparent black inside the mask and source RGBA exactly outside, frozen per-image. All selected art is entirely inside the band.
Fresh full-file hashes verify immutable original 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 and current011 5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56. All six EN/DE/FR dojo_deleted_scene and multipayoff groups were freshly read from both images and compare equal. The source EN dojo group is therefore also the current011 component identity; no earlier adopted modification in this group needs replay. Existing011 changes in other components remain inputs for future cumulative integration, not writes in this task.
Full parsed inventory: nine native structs, one JAM member. Every TXD byte outside the nine constrained payload regions and every JAM header/table/padding byte outside the TXD is preserved. No other native within this TXD exists. Other language groups and all autograph groups remain unchanged; signatures are unselected for this component, not excluded from overall localization scope.

## Verification
- 3397 changed BC3 blocks. expected_writes.json enumerates exact before/after bytes and TXD/JAM offsets. No overlapping writers or unexplained final differences. Zero size growth.
- Retained-block no-op reconstructs complete source TXD/JAM exactly; inverse writes recover those complete source bytes. This is a byte-preserving no-op, not a claim that unconstrained lossy BC3 recompression is identical.
- Constrained BC3 encoder retains nonzero alpha support and opaque alpha exactly. All nine alpha maximum errors are 0. Independent reference decoder and Pillow agree within 1 channel value.
- verify_independent.py separately parses persisted output and original container, uses a separate BC3 decoder, validates exact full write complement/inverse, masks, hidden RGBA, alpha support and saved PNGs. independent_persisted_verification.json: PASS.
- Clean second-process repeat_001 matches all 72 candidate_002 files byte-for-byte. Fresh source/current ISO hashes repeated in both runs.
- 25 negative controls reject overlapping/stale/unknown/out-of-mask writes, each native header/protected mutation, JAM padding corruption and candidate omission.
- Source/input/codec pins are retained in verification.json; frozen_manifest.json binds all final task files except itself.

## Consumer and cache limits
Established static route is cast biography FILM introduction, not scrolling profile text: mode6 selects bio_name suffix; class setup retrieves drawable and update schedules it before elapsed2.2 program units. Drawable dimensions are256x64 with animation; neither screen pixel size nor seconds is guaranteed. Refer to ../character_name_image_scope_001/REPORT.md for instruction-address proof.
This task reviewed existing cache reports only. Previous static cache work established source preference and three-file exclusion for global_en.group, front_end_en.group and loader_en.group. It did not establish current dojo_deleted_scene_en.group cached presence, selected path, loaded bytes or invalidation on this route. No additional dojo-specific cache/load proof was found in the reviewed reports. The exact runtime source identity for this new group must be checked; the prior three-file exclusion cannot be assumed to cover it. No live HDD/EEPROM inspection occurred.

## Remaining decisions
Independent engineering review by another worker, exact future cumulative build selection, user artwork/wording approval, and authorized runtime verification across biography film load/initial animated overlay/return/re-entry remain. Runtime must identify the actually consumed group, not merely show the scrolling biography page. No screen/focus/input/xemu/live-HDD/EEPROM/upload/paused-title operation was performed.

## Reproduction and history
From this directory: python -B build.py NEW_OUTPUT_NAME creates a fresh child output and refuses an existing one. It only reads game images and writes beneath this new task directory. verify_independent.py is the recorded independent pass; its JSON output is create-only.
candidate_001 is unselected incomplete history: final font metadata serialization encountered an unsupported legacy Mac Korean name record after artifact checks. The producer now records the Unicode Windows font metadata, without changing font bytes or rendering. candidate_002 and repeat_001 completed. No previous project reports or builds were modified.
