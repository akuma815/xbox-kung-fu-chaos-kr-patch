# Settings/control review package 001

This isolated package copies exactly 53 parent-authored records from settings_control_authored_003.json in source order. All twelve author notes and the prior author-file lineage are preserved. Historical001/002 remain unchanged. No Korean prose is generated, normalized or chosen by the serializer. The separate existing camera-title correction is not part of these 53 new IDs.

## Boundaries

- Source denominator: 1,115 English records. The memory-only proposal reparse leaves exactly 1,062 original raw lines unchanged.
- Primary contextual scope: 82 rows, comprising the 53 proposals and 29 source-only rows. The latter are seven held prose records, three music labels, ten icons, five numeric labels and four configuration labels. They are neither translated nor approved exclusions.
- Context: all 324 records in EN/FR/DE, all 12 complete FES screens and 64 logical option units, dynamic action/controller/music units, and the mandatory NINJA_3 taunt erratum.
- Historical source context remains unchanged. A separate catalog014 overlay binds current neighboring drafts against the published 753-row catalog. New53 and current753 are disjoint.
- Ten remappable action icons remain exact. English literal controls govern the authored scope; no French-only scale tokens are imported.
- The Fifties and Seventies conversions are exact, individually authored number-word equivalences for two IDs. The serializer rejects other digit changes and any altered decade wording. Five source win-goal digits and four controller digits are retained.
- Passing these checks does not approve translation meaning, era notation, tone, names, glyph supply, layout, presentation, runtime, product selection or release eligibility.

## Reproduce

From the project root, use Python with bytecode writes disabled:

    python -B work/settings_control_package_001/serialize_package.py --check
    python -B work/settings_control_package_001/test_package.py
    python -B work/settings_control_package_001/serialize_package.py --check-verification

Initial creation uses --freeze, then --write, then --verify. Every output is create-only. Existing outputs are refused before a write begins. Mutation tests operate on memory copies and ephemeral files inside this package only. Local code and immutable input hashes are frozen before output creation. Live root README and docs/STATUS are never dependencies.

The serializer independently reparses all three source-language INFs, rejoins protected rows by stable ID/index/raw span, verifies FES source joins, decodes 15 bounded and 21 dynamic code ranges, rechecks 189 inherited ranges, and verifies seven original ISO member extents. It does not hash the entire ISO or assert anything about unobserved paths.

All game inputs, canonical translation/catalog files, old artifacts, fonts and images remain read-only. This is not a build package. No UI, emulator, focus/input, running-app, system-settings, save or media operation is performed.
