# Combat rules and round labels draft package 001

Exact16-entry parent-authored first draft. No wording edits, human approval, build selection or runtime verification.

Mechanical checks:25 ordered controls,20 internal ASCII quotes,1115-record exact no-op and in-memory candidate reparse,1099 untouched records. Both significant trailing spaces survive. Maximum authored row31 UTF-16 units is not width/layout proof.

Full EN/FR/DE sources and all23 adjacent level units are in context.json. Combat-rule and level choices remain independently selected; no Cartesian combination is declared reachable.

Excluded: empty STINKY, TBD Ninja Team, missing Ninja Train. Numeric combat enum names are not inferred. Independent semantic review and combined-screen coverage/layout remain pending.

Reproduce: python -B work/combat_rules_rounds_package_001/serialize_package.py --check

Tests: python -B work/combat_rules_rounds_package_001/test_package.py

Default validates in memory. --write creates only absent package files; --check requires byte equality. No INF is emitted.
