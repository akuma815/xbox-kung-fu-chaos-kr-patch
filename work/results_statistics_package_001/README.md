# Results and statistics draft package001

Exact65 individually parent-authored proposals, copied unchanged from authored001. Five source-only records remain outside the draft and are not approved exclusions.

context.json preserves the entire frozen70-record source context, all23 gameplay units, complete EN/FR/DE raw source records, all753 current catalog wording bindings and original value-trace/adjunct conclusions. These are working-draft terminology references, not human approvals.

PASS:1115-record exact no-op roundtrip; in-memory candidate reparses1115 records with1050 unselected raw lines unchanged. No candidate INF is written. Controls, global numeric sequence, literal percent glyphs, formula equals signs, blank rows, terminal row and seven-space columns are retained.

Six statistical labels retain literal percent signs. IDS_PERCENTAGE is a distinct protected completion suffix. No inferred accuracy denominator, FONT_NUMBER assignment or final VRESULT GAME_* source repair is introduced.

SINGLESTAT label28/value30 use ORNATE; MULTISTAT label29/value27 use SIMPLE on the inspected static paths. No glyph measurement, layout fit or runtime is claimed. Champion instruction has11 logical rows. NC_TRAINING_FAILURE retains its terminal empty row.

Catalog753, pending settings53, pending rewards93 and this65 are mutually disjoint. Hypothetical union964 is not a catalog append, selection or completion claim. All new approval/build/release/runtime/layout flags remain false.

Reproduce from project root:
python -B work/results_statistics_package_001/serialize_package.py --check
python -B work/results_statistics_package_001/test_package.py

Inputs and code/tests freeze before outputs. Default validates in memory. --check compares three deliverables byte-for-byte. --write exclusively creates only absent draft.json/context.json/README.md and reads back bytes. --freeze refuses existing freeze or outputs. Missing inputs and drift fail closed.

This directory is the only output. No source, canonical, catalog, font, ISO, live README or STATUS changes. No UI, emulator, window, focus, input, process-management, settings or save operations.
