# Menu font candidates 002

Status: static-only, unapproved engineering candidates. This repairs the old-record normalized-coordinate preservation defect in menu candidate 001. It is not runtime, screenshot, visual-quality, final Hangul-placement, asset-residency, or release proof. No emulator/UI/input/window, configuration, resource-container, or ISO operations were performed.

## Exact scope

The fixed 63-word demand contract is unchanged: `work/analysis/ui_font_requirements_002.json`, SHA-256 `83a62694f72e5395aa652baf129bd074e1782f88d868ea8c9b17be236f4f6b2c`. All draft and source hashes remain enforced before and after the build. No wording changed. ORNATE remains 322 records (97 new Hangul); SIMPLE remains 369 records (142 new Hangul and two quotation marks). The atlas geometry, source font/license, rasterization, lower-half allocation and complete repertoire remain as documented in `menu_font_candidates_001.md`.

Only the first 225 records' V fields at offsets +4/+12 differ in each ABC from candidate 001. U, metrics, codepoints, header and appended records are byte-identical to 001. Both native textures, BC3 atlases, glyph maps and preview PNGs are byte-identical to 001. Original source ABC/TXD, candidate 001 outputs, system candidate and one-glyph PoC were not modified. The verification report changes to identify version 002 and its stronger invariant.

## Sampling repair and limits

For doubled atlas height N=2H, each stored old V becomes `float32(V/2)`. The build requires both bitwise binary32 equality of `N*newV` and `H*oldV`, and exact equality before float32 conversion. All 900 old V endpoints pass (450 per family, including sentinel). All 900 U components remain unchanged. The target-specific reason is documented in `font_sampling_review_001.md`: the inspected ordinary font shader path passes normalized UV through for flags 0x147; linear filtering uses H*V texel coordinates. The old endpoint-ratio formula preserves rounded H-1 crops but changes these sample coordinates.

The 002 independent regression also confirms all old affine quad interpolation ranges keep two-tap linear vertical support above the former bottom boundary. The top clamp and width are unchanged. This checks a necessary boundary condition in the static normalized-sampler model; it does not observe actual GPU state or prove all runtime paths.

New glyphs deliberately retain their historical `(H-1)` endpoint-denominator profile. Their placement, baseline, spacing, filtering, clipping and appearance remain subject to target rendering evidence. Repairing existing glyph invariance does not validate newly authored glyph sample bounds. No global denominator substitution was made.

## Reproduction and tests

- Current builder: `python -B workspace/scripts/build_menu_font_candidates_002.py --output-dir work/<fresh-name>`. Default is `work/font_menu_candidates_002`. Existing destinations are rejected and written bytes are read back.
- Historical builder: `python -B workspace/scripts/build_menu_font_candidates.py --historical-001 --output-dir work/<fresh-historical-name>`. The explicit flag is now mandatory to prevent accidentally producing the known-bad profile. Its in-memory build remains byte-for-byte reproducible against existing 001 outputs; it is not a current build choice.
- Current tests: `python -B workspace/tests/test_menu_font_candidates_002.py`: **11 passed**.
- Historical tests: `python -B workspace/tests/test_menu_font_candidates.py`: **5 passed**.

The eleven current checks cover repeated rebuild/readback; collision/no-change; exact repertoire, geometry and independent 65,536-code lookup for each family; independently walked native chunk structure; source hash failure; all stored old float32 texel coordinates; a byte-range comparison against 001; synthetic ramp samples showing rounded crop equality is insufficient for both atlas dimensions; old linear sampling support/interpolation; rejecting non-doubled heights; and explicit historical CLI guard presence.

`work/font_menu_candidates_002/verification.json` binds all inputs, font/license/dependencies, exact coverage and ten payload hashes. `work/analysis/menu_font_candidates_002_provenance.json` records preserved baseline hashes, changed/new managed paths, test outcome and sampling-review binding. Python's import caches for the two menu builders were also created/refreshed by the original test commands; these are not product inputs. Subsequent reproduction uses -B to avoid incidental cache writes.

## Next gate

These are standalone assets, not in-place replacement chunks: the ABC sizes exceed the original 6,144-byte allocations. Resource integration and final-member verification must explicitly select 002 and verify the final writes. No such integration or ISO was produced here. Existing UI63 development ISO remains untouched and unrun. Visual adoption, actual loading/residency/upload, target-device limits, full corpus and conditional lock-key joins remain open; distribution eligibility remains false.
