# Three-font dictionary005: isolated static candidate

Not a release. These local source-derived resources are not selected for a game build.

## Inputs and construction

Immutable original extracted/jam/global_en/global_en.txd (73 native textures), accepted SIMPLE005, ORNATE005 and SYSTEM003 only. Input hashes bind acceptance.json, audit016, catalog015, manifests, selected native/BC3/ABC assets and previous004 comparison evidence. Code hashes are frozen before output construction.

Only native indexes47 SYSTEM,61 ORNATE,68 SIMPLE are replaced. All70 other native chunks, including NUMBER, remain byte-identical and ordered. The dictionary header length is recomputed; other enclosing bytes and extensions are retained. Every output byte belongs to one contiguous source-derived write-plan span. ABC files are exact accepted bytes, reparsed for dimensions, counts, sorted codes and finite UVs. Native parsing checks Xbox platform, BC3, one mip, dimensions, complete encoded extents and version. No fallback asset override is supported.

## Reproduce

From this directory, with Python3.12 standard library:

    python -B build_dictionary.py --output another_new_directory

Output must not exist and must be beneath this directory. The original assets and reproduce directories already exist and will be refused. test_contracts.py was run before final completion and its create-only test_results.json records15 rejected corruptions. A second fresh generation is byte-identical across all6 outputs. The stream parser is reused from004; these producer-side checks are not independent acceptance.

## Sizes and limits

TXD3,607,720 bytes; growth versus original1,835,008 bytes, versus three-font004 zero. BC3 payload growth is the same. Separate ABCs total46,356 bytes; versus original +30,072 and004 +3,240. If both staging and compressed resources coexist, the conditional subtotal increases3,670,016 bytes versus original before separate ABC growth and unknown allocator overhead. This is not a measured peak or proof of available memory.

SIMPLE and ORNATE remain512x2048, SYSTEM512x512. No strings, biography text, credit text, XBE hooks, game JAM or ISO were integrated. No UI, emulator, app-process, input or window operation occurred. Font shape/spacing, composed-screen layout, GPU dimension acceptance, memory allocation/free memory, resource residency, language paths and transitions remain unverified. Previous004 evidence, original resources, canonical/catalog files and live project README/STATUS were not written by this task.

See assets/verification.json, assets/write_plan.json, input_binding.json, code_freeze.json, test_results.json and reproduction_report.json for exact hashes and checks.
