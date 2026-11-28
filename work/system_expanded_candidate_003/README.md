# SYSTEM003 isolated warning-font candidate

This directory contains file-only tooling for the frozen audit016/catalog015 SYSTEM deficit. The generated assets are unapproved development evidence, not a full dictionary, JAM, ISO or release patch. No runtime display claim is made.

Build once: `python -B work/system_expanded_candidate_003/build_candidate.py`

Verify exact reproduction: `python -B work/system_expanded_candidate_003/build_candidate.py --check-existing`

Run regression and refusal tests: `python -B work/system_expanded_candidate_003/test_contracts.py`

Inputs are fixed by input_binding.json and code_freeze.json before assets are written. Existing output directories are refused. Every final write is read back. Run from any working directory.

SYSTEM002 has 303 records (original225 plus78 additions). All old24-byte record values, metrics, UVs, and full decoded RGBA in each actual half-texel linear sample support are preserved, including transparent RGB. Original225 metrics/code and original texel coordinates are separately checked. New records retain metric [0,18,18], Galmuri11 16px at [2,5], but use actual512 texture denominators, never511. Sampling support is floor(W*U-0.5) through the next tap. This is a static sampling model, not proof of runtime filtering.

Of225 appended20x28 cells,78 are occupied and25 more (78..102) are sampled by old glyphs. Only122 are initially safe. Twenty-five additions occupy103..127; the complete final support recalculation leaves97 safe cells (128..224) and25 guarded unoccupied cells. Empty-alpha space is not automatically reusable because sampled RGB is protected.

Payloads include ABC, native texture, BC3, full decoded RGBA, atlas preview, new-glyph contact sheet, inherited-support hashes, raster/decode checks and expected-range write metadata. Only175 aligned BC3 row writes are permitted. ABC adds25 sorted records and changes only maximum-code/count fields. Native header and extension bytes stay exact.

The separately implemented decoder is a validation algorithm within the builder, not an independent acceptance review. The parent coordinates independent verification. Preview and ink metrics do not establish style approval, text readability, screen fit, runtime loading, memory safety, or whole-game coverage.
