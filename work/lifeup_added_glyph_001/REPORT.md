# Life Up U+C99D component candidate

PASS_STATIC_COMPONENTS_ONLY. Runtime NOT_RUN. Human artwork approval false. Not selected, not a release.

## Exact scope and source

Exactly 증 U+C99D is added to SIMPLE006 and ORNATE007. Current012 global_en.group was read from the immutable-baseline-comparison image using its recorded filesystem offset/size; the entire group hash matched its current012 plan. Both actual ABC members and embedded native texture bytes match the adopted input assets. Current012 is used only for equality comparison, never construction. The extracted original global group matches its slice in the immutable original ISO. Candidate construction uses only pinned adopted component assets and the pinned Galmuri11 source/rules, preserving the established original-source ancestry. No ISO, group, TXD, INF, SYSTEM, XBE, ledger, or prior asset is emitted or modified.

Galmuri11.ttf SHA256 2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f, SIL OFL1.1. Same adopted rasterizer dependencies: Python3.12.10, Pillow12.3.0, FreeType2.14.3, fontTools4.63.0. SIMPLE size16/cell20x28/sample25; ORNATE size24/cell28x36/sample33. Source glyph CMAP must exist and cannot be .notdef. Empty/clipped glyphs fail. No artificial glyphs or substitutions.

## Layout and storage

SIMPLE997->998 records; append allocation slot775 at(0,1124). ORNATE611->612 records; slot387 at(252,1268). Every old record remains byte-identical by codepoint, including fallback record, metrics and UVs. Sorted serialization shifts some old record positions, but full65536-key binary lookup equivalence is checked. Mapping identity, not physical sorted record index, is preserved.

The established disjoint-cell allocator excludes whole inherited filtered sample supports, including transparent RGB. No old pixels anywhere outside new cells change. Old sampled RGBA is exact for all997/611 records. New cells were empty and had no inherited support overlap. Remaining safe cells824/367. The ORNATE insertion also reserves adjacent388 against its new sampled support. Padding was not reclaimed.

Both atlases remain512x2048, BC3 payload1,048,576 bytes, native container1,048,704 bytes. Native header and nested chunk lengths unchanged, independently parsed before/after. New ABC lengths23,980 and14,716 bytes, +24 each (+48 total), with count fields998/612. Existing +28 table base/24-byte record and stored count consumer is documented at0x136179; dimensions, metric heights, uint16 codepoints and existing count-loop fix are unchanged. This is ABC member growth, not atlas growth or extra XBE code. Future container integration must rebuild member sizes/sector offsets from original with adopted graph rules; no claim that current JAM padding is free and no container candidate emitted. Existing dictionary identity/loader and memory-residency limitations remain.

## Verification

write_plan.json is emitted before component files. Every source/final changed byte run is accounted for, expected bytes and hashes checked, no overlaps or unexplained differences allowed. Supplemental verification independently applies reverse writes to recover each input, and proves byte-identical no-op plans. Full input pins checked before/after generation. --replay regenerates all17 outputs byte-identically without writing them. Five grouped tests cover full lookup, capacity/invalid slots, protected/overlapping/missing writers, wrong source/plan bytes, unexpected final mutation, missing/empty/clipped glyphs, NaN UV and malformed ABC. Tests and replay are preserved in logs.

Both new binary alpha masks survive BC3 exactly. SIMPLE max alpha error35 within unchanged threshold64; ORNATE error0 and full raster RGBA identical. Separate BC3 decoder agrees with Pillow on entire source and candidate atlases. Source/decoded new-glyph sheet and actual-candidate phrase sheet were inspected: requested 증 and 생명 증가 appear without clipped ink. This is diagnostic pixel observation, not human design approval or actual-game rendering.

Demand recheck uses actual candidates and current style evidence: instruction styles23/26 SIMPLE, statistics28 ORNATE and29 SIMPLE. No missing metrics for either full proposed revision. Instruction maximum line width391, nine-row nominal height243.80003356933594. Statistics phrase width72.60000610351562 at style28 and66.30000305175781 at style29. These are inherited ABC/float32 model values, not screen-fit guarantees. Phrase unscaled advances SIMPLE78, ORNATE121. Selected-string denominator remains1010, covering two revisions only.

## Reproduce and next gate

python -B build.py --replay
python -B test_contracts.py
python -B verify_and_render.py

The builder's --plan and --build are create-only. Source pins, code_freeze.json and package freeze identify the exact tool/input/output set. The supplementary script rewrites only its own verification/specimen outputs, deterministically.

Next: independent component review, then isolated source-first two-entry INF preparation using these exact candidate font identities and the approved override input. Later integration, if authorized, must reassemble the cumulative source-first container, preserve SYSTEM and all siblings plus exact012 XBE/count fix, and reverify final write/inverse/bounds. Actual layout, texture residency/allocation and runtime gates remain NOT_RUN. No UI, focus, input, xemu, HDD/EEPROM, upload, installation, title or other prose edits occurred.
