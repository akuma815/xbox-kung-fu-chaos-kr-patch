# Accepted-font text layout 1032 / ORNATE007

STATIC ONLY. No runtime/layout approval.

{
  "primary": 1032,
  "known": 1010,
  "unknown": 22,
  "profiles": 1322,
  "primary_nominal_overflows": 0,
  "bio_units": 119,
  "credit_horizontal_overflows": 0,
  "credit_adjacent_bbox_overlaps": 107,
  "credit_source_adjacent_bbox_overlaps": 130,
  "credit_new_overlap_pairs": 0,
  "missing_glyph_rows": 0,
  "primary_incomplete_profiles": 0,
  "biography_raw_missing_units": 0,
  "biography_plan_width_overflows": 0,
  "biography_plan_bbox_overlaps": 0
}

See result.json: primary nominal failures first, all 1032 route records, separate raw119 biographies and unadopted plan005 rows, and all366 credits emitted rows with persistent style changes and adjacent ink-support overlap pairs.

Credits uses20*scale with zero added spacing; bios uses20*scale+4. Overlap boxes are warnings, not proven pixel collisions. Individual width does not establish safe-area, widget or composite fit. Known compositions retain source formulas/predicates only, not a current composed pass.

Proposed next steps, not applied: inspect every credits overlap pair against alpha masks/background and consider explicit added spacing only after approval; review exact primary nominal overflow IDs for human-approved linebreak, scale or wording alternatives; retain unknown22 until consumer evidence exists; decide whether biography plan005 should be adopted only after its current results and runtime checks.

Reproduce from project root: python -B work/text_layout_1032_007/audit.py --verify
Create-only by default. Exact source/catalog/audit/font/code pins reject drift; --verify byte-compares freshly recomputed outputs. No ISO, fonts, source, catalogs, prose or live documents changed.
