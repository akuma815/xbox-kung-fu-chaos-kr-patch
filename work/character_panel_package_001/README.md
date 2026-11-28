# Character panel draft package 001

Exact parent-authored 21-entry review package: 3 shared labels and 18 style/special names across 9 whole actors. No wording edits or selection.

draft.json retains exact authored actor-unit order and notes. context.json retains the complete authoring and complete source-context object, plus review entries in physical English INF order. These orders intentionally differ.

All EN/FR/DE panel values, existing full/short names and nine biographies, manual evidence and its limits, real ORNATE styles, geometry, consumer evidence and source hashes are retained. Existing context is not newly selected wording.

Mechanical result: exact 1115-row no-op roundtrip and full candidate reparse in memory only; 1094 unselected raw rows unchanged, 18 protected <0.9> prefixes and CAPTAIIN key spelling preserved. Catalog012 remains 573 rows; pending combat16 and training58 are excluded.

Validation is not independent semantic review. Named techniques are not official Korean-manual wording. No animation mechanics, glyph coverage, safe visual width, layout, runtime, human approval or distribution eligibility is claimed.

All approval, build-selection, runtime, coverage, layout and distribution flags for this package are false. Independent semantic review remains pending.

No INF, JAM, XBE, font or ISO is emitted. No existing project file, canonical text, catalog, project README or STATUS is changed. Only files in this new review package are created. No UI/emulator/process/window/focus/input operations.

Reproduction from the project root:
python -B work/character_panel_package_001/serialize_package.py --check
python -B work/character_panel_package_001/test_package.py

The code and tests are frozen before output generation in frozen_code.json. --check recreates all three deliverables in memory and demands byte equality. Default validates without writing. --write creates all outputs only when all are absent; existing outputs are never overwritten. --freeze also refuses existing freeze records.

Every source/context dependency, exact authoring, catalog012 and excluded batch is hash-bound. Drift or missing inputs fail closed. Retain the original inputs, including archival-manual files at their recorded paths, to reproduce this package.
