# Training menu review package 001

This create-only package binds the exact parent-authored heading and ten full option/subtitle pairs to immutable source and lesson context. It is not a game build or an approved translation.

## Reproduction

From the project root, run:

    python -B work/training_menu_package_001/test_package.py
    python -B work/training_menu_package_001/serialize_package.py --check

The producer regenerates both review JSON files in memory and compares every byte. Initial creation used --freeze followed by --write; both refuse existing artifacts. Frozen inputs include the author file, corrected context, catalog013, pending epilogue64, reviewed training58, current WOOD1/2 wording, source bytes, serializer, tests, local parser helpers, and Capstone5.0.7 code/binary. No dependency on live README.md or docs/STATUS.md is used.

## Scope and evidence

- Exactly21 unique new IDs, disjoint from current668 and pending64.
- Complete EN/FR/DE records retained, including source byte spans, ordering and raw values.
- Authored order, physical INF order, FES option order and lesson-table index remain separate.
- Ten OPTION gamevalue strings are joined through the source parser to training indices1..10, then exact initial/fail/win pointers. Existing HUD context and all current lesson wording stay unchanged.
- The mandatory taunt erratum identifies NINJA_3 as the five-taunt source. LAM_3 remains contrast only.
- The heading is SCREEN title, style0/ORNATE. It is not an unstyled STATIC widget, which would use style18/SIMPLE. Options use style6/7 ORNATE; selected-option subtitles use style3/SIMPLE at0.8. Bounded target bytes are mapped from XBE sections and decoded again, with style indices derived from the loader and fontstyle.txt.
- Three <0.8> prefixes, one <0.9> prefix and360 are preserved. In-memory parsing covers all1,115 records with1,094 unmodified byte-identical records. No actual INF is emitted.

All human approval, build selection, runtime, glyph coverage, layout and distribution flags remain false. Consumer routes are conditional static evidence, not runtime reachability. No width measurement or rendering is performed. Texture dimensions and menu scalar are not a proven Hangul capacity budget. Counter epithets, promotional voice and the mixed cow/perch idiom remain human judgments.

Only this package's code, frozen manifest and review JSON are created. Original images, extracted files, canonical translations, old artifacts, application windows and user input are untouched.
