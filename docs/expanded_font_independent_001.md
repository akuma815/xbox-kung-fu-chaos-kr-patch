# Expanded font independent verification 001

## Result

**Static readback passes for the fixed 132-draft scope.** This is not runtime verification, design adoption, product selection or release eligibility. No emulator, window, input, configuration, source asset, candidate, container or ISO was changed. UI63 ISO002 remains the unchanged runtime baseline.

The checker does not import a candidate builder or accept its check verdict. It independently parses final ABCs, traverses source RenderWare dictionary chunks, reconstructs permitted byte changes, tests float32 invariants and compares binary search with a separate lower-bound oracle. Existing regression suites additionally import and exercise builders; those are separate evidence.

Bound inputs:
- Demand005 SHA-256: `d76e4203d92d3e294f0a30950ff421630db66067e230067692a0317427a8cf5d`.
- Candidate verification SHA-256: `30df6f6191fb3eb41ccaec1853826fbf25b8935c4ce094120624b811f2ad9437`.
- All declared source, draft, dependency, builder and 15 payload identities match. The directory contains exactly the expected 16 files. All 132 demand IDs are distinct; this is authored demand, not 132 approved strings or proven routes.

## Repertoire and resource geometry

- ORNATE: 512 x 1024, 354 records, 129 added Hangul. 252 appendix cells, 123 unused. ABC 8,524 bytes; native chunk 524,416 bytes.
- SIMPLE: 512 x 1024, 470 records, 243 added Hangul plus U+2018 and U+2019. 675 appendix cells, 430 unused. ABC 11,308 bytes; native chunk 524,416 bytes.
- SYSTEM: 512 x 512, 303 records, 78 added Hangul. 225 appendix cells, 147 unused. ABC 7,300 bytes; native chunk 262,272 bytes.

Each family retains the original fallback record and 224 explicit source codepoints U+0020 through U+00FF. Explicit lookup populations are therefore 353, 469 and 302, not 354, 470 and 303. All 65,536 uint16 inputs per family match the independent search oracle, including 65,183 / 65,067 / 65,234 fallback cases. Fallback is not glyph coverage. The explicit added set equals demand minus the original explicit set, without missing demanded characters or unsolicited additions. NUMBER requires no additions and was not rebuilt.

Native outer/struct sizes, Xbox platform, texture name, format fields, 512-pixel width, new height, single mip level, BC3 payload length, source extension bytes and every protected header byte pass exact checks. These standalone chunks are not TXD dictionaries or in-place replacements. Source compressed upper blocks and all decoded original upper rows are identical. PNG previews match decoded written BC3 data.

## Original sampling preservation

All 225 records per family are compared directly with immutable original ABCs. Only old V bytes change: /2 for ORNATE and SYSTEM, /4 for SIMPLE. U, metrics, codepoints and line height are unchanged. Only declared ABC height, maximum-code and record-count header fields differ.

All **1,350 V endpoints** preserve both exact real H*V and binary32 H*V bytes. Equality of endpoints establishes equality throughout affine quad interpolation; an additional 22,275 interpolation points pass. All potentially used two-tap vertical linear support remains within unchanged source rows, with maximum rows 366 / 228 / 220. Full rows spanning those supports compare identically. Top clamp and horizontal dimensions are unchanged. This conclusion is conditional on the normalized sampler model documented in `font_sampling_review_001.md`, not observed GPU behavior.

SIMPLE has **47 rounded crop diagnostics that differ**; ORNATE and SYSTEM have zero. The historical diagnostic computes round(V*(H-1)). After quarter scaling, it computes round(V*(H-1/4)), a different quantity even while H*V is identical. Differences near rounding thresholds are expected and cannot justify changing V away from exact texel preservation. Their record indices are retained in the JSON. No candidate was repaired to force diagnostic equality.

## New glyph inspection

All 452 added glyphs exist in the pinned Galmuri11 CMAP and are not `.notdef`. Font SHA-256 is `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`; embedded license metadata identity is checked. SIL OFL licensing of the font does not authorize distributing the retained game pixels.

Independent oversized rasterization detects ink outside the proposed small cell rather than trusting an already-clipped tile. Raster ink bounds match all recorded bounds and are strictly inside cell/sample bounds; decoded compressed samples are nonempty. Bounding-box equality and empty allocation rows below each sample are separately checked. ORNATE uses 24px rasterization, cell 28 x 36, sample height 33, advance 26. SIMPLE uses 16px, cell 20 x 28, sample height 25, advance 18; SYSTEM uses the same cell/font size but sample height 28. Draw origin is (2,5). Actual decoded ink extrema are x=2..24, y=7..29 for ORNATE and x=1..17, y=6..21 for SIMPLE/SYSTEM.

The newly added records retain the explicit endpoint-denominator UV profile, based on width-1 and height-1, separately from the old-record preservation transform. The old-glyph proof does **not** prove correct new-glyph normalized sampling, guard support, scaling appearance, baseline, spacing, UI clipping, background contrast or design fit. SYSTEM's cell choice is still an engineering candidate. Pillow BC3 decoding and FreeType rasterization are shared dependencies with the build, not an independently implemented BC3 decoder or GPU validation.

## Regression and preservation

Full current discovery, with both roots run explicitly:
- `workspace/tests`: **175 passed**.
- `tests`: **11 passed**.
- Total: **186 passed, 0 failures, 0 errors, 0 skips**.

The complete stable inventory comprises 20 test files. The JSON records file hashes, sizes and modification times before/after, plus every individual test result; full logs are `qa/logs/expanded_font_independent_001_workspace_tests.log` and `qa/logs/expanded_font_independent_001_root_tests.log`. The old 174-test snapshot is historical, not relabeled. This audit adds no test cases to discovery.

Protected inventories before and after cover original media, historical glyph/font/text/resource candidates, three historical build directories and workspace text artifacts. The immutable original ISO matches its fixed `3056e92c...8680f2` hash; original glyph PoC matches `193f7f92...290cd`. Both UI63 ISO files match their existing build reports. Full identities are in the JSON. Present equality and the audit interval are established; this does not retroactively prove every earlier operation made no transient writes.

Reproduce: `python -B workspace/scripts/check_expanded_font_independent_001.py`. It writes the independent JSON and test logs only. Its output documentation is this file. The independent checker is an audit tool, not a product builder.

## Remaining gates

1. Human adoption of actual font design and translated wording remains pending.
2. Full corpus, dynamic values and unresolved conditional consumer paths are not closed by this fixed132 repertoire.
3. Control tokens and controller icons have their own providers and capacity. Prose glyph counts cannot prove their rendering, nor can spare prose cells be credited as icon supply.
4. Larger native resources require separate container integration, loader acceptance, texture upload, memory/residency/lifetime and transition verification. Appendix capacity is not a proven runtime working-set budget.
5. Actual rendered appearance and interaction require authorized runtime observations. This audit grants no launch, rebuild, selection, distribution or release approval.
