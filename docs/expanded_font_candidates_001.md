# Expanded font candidates 001

Static-only, unapproved, non-distributable engineering assets for the fixed132-draft demand. Nothing was selected into the game. No TXD dictionary, JAM, ISO, source text or translation was modified. No emulator, UI, focus, input, configuration or runtime action was performed. UI63 ISO002 remains the fixed runtime baseline.

## Bound scope and outputs

Demand: `work/analysis/ui_font_requirements_005.json`, SHA-256 `d76e4203d92d3e294f0a30950ff421630db66067e230067692a0317427a8cf5d`. Its exact source hashes and all referenced draft hashes are checked before and after build. These are132 authored drafts, not132 approved or product-selected strings. Conditional and unresolved exposure is retained as demand, without asserting reachability. NUMBER needs no new glyphs and is not rebuilt.

Output root: `work/font_expanded_candidates_001/`. Each family has a standalone ABC, standalone native texture chunk (not a TXD dictionary), BC3 payload, preview PNG and glyph map. `verification.json` binds all15 payload hashes, expected16 writes, source hashes, builder hashes, font/license metadata hash and actual Python package/native image dependency hashes.

- ORNATE:512x1024;225 original +129 Hangul =354 records. Cell28x36;252 appendix cells,123 unused.
- SIMPLE:512x1024;225 original +243 Hangul +2 curly quotes =470 records. Cell20x28;675 appendix cells,430 unused.
- SYSTEM:512x512;225 original +78 Hangul =303 records. Cell20x28;225 appendix cells,147 unused.

At fixed width512 and the retained cell profiles these are the minimum power-of-two geometries. SIMPLE512x512 would be20 cells short. Atlas base payloads are524,288,524,288 and262,144 bytes respectively. Native chunks add128 bytes each. ABC sizes are8,524,11,308 and7,300 bytes. These exceed original resource allocations and are not in-place replacements. Runtime allocation, loader acceptance and texture-size support remain unproved.

## Existing glyph preservation

All old records are read directly from immutable original ABCs, never previous candidates. Old V is stored as `float32(originalV * originalHeight / newHeight)`: /2 for ORNATE and SYSTEM, /4 for SIMPLE. Every1350 old V endpoint preserves H*V exactly, including binary32 representations; U, codepoints, metrics and original lineheight remain unchanged. Only declared ABC header height/max-code/count fields and old V byte ranges may change. Native header size/height fields change, but all source compressed blocks and extension bytes remain unchanged. The decoded original upper image is bitwise identical.

Under the normalized-sampler model established in `font_sampling_review_001.md`, texel position is H*V-0.5. Equal endpoints establish equal affine interpolation across each quad. Tests additionally exercise33 interpolation positions per old quad. All possible two-tap linear vertical support remains in the immutable source rows, with maximum support rows366,228,220 for ORNATE/SIMPLE/SYSTEM. The source top clamp and width are unchanged. Complete support-row pixels are compared between decoded original and expanded images. This is static proof under that model, not observed GPU state or complete runtime behavior.

The historical rounded `round(V*(H-1))` diagnostic differs for47 of225 SIMPLE records at /4. It differs for0 ORNATE and SYSTEM records. This diagnostic is not the normalized texel mapping; the difference is recorded, not repaired by weakening H*V equality. The new SIMPLE regression explicitly requires the diagnostic mismatch while testing exact texel equality and preserved sample support.

## New glyph profile and limits

Galmuri11 SHA-256 `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`, version metadata and SIL OFL1.1 license metadata are bound in the report. ORNATE retains24px rasterization; SIMPLE and SYSTEM retain16px. Draw origin(2,5), white ink, original engineering cell/advance and `(height-1)` new-glyph endpoint convention are retained separately. SYSTEM's historical cell geometry is an engineering candidate here, not a visually adopted design. No old-glyph proof is asserted to validate these new bounds or artistic choices.

Missing CMAP glyphs fail without fallback. Every added glyph is nonempty, unclipped within its recorded cell/sample bounds, and remains nonempty after BC3 encoding. Exact demand coverage and all65,536 lookup inputs are checked per family. Legibility, baseline, spacing, filtering, clipping in actual UI, residency/upload, full corpus coverage, approval and distribution remain open. Source game pixels in these local assets must not be distributed.

## Reproduction and regression

Builder: `python -B workspace/scripts/build_expanded_font_candidates_001.py --output-dir work/<fresh-name>`. The default output directory already exists and will be rejected without overwriting. Only a fresh child of work/ is allowed. Every written byte is read back and repeated in-memory builds match disk outputs exactly.

New tests: `python -B workspace/tests/test_expanded_font_candidates_001.py`:12 passed.

Affected old/new suites: `python -B -m unittest discover -s workspace/tests -p 'test_*font_candidate*.py' -v`:43 passed. Log: `work/analysis/expanded_font_candidates_001_affected_tests.log`. This is additional to, not a revision of, the historical174-test snapshot.

Existing builders and historical outputs remain unchanged. A proposed explicit historical CLI opt-in for the old SYSTEM builder was not retained because demand005 hashes that script as an input; changing it would break the fixed demand contract. Its original file hash is verified as `2243c8e9ab3e990c64ec4bbd074ec03537d761c385cceeda8e33fafd1cc6222b`. Do not use that historical builder as the current sampling-preserving build.

Independent final review is a separate gate. No runtime approval, design approval or distribution eligibility is claimed.
