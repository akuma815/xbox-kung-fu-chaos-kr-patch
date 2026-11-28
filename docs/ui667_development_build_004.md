# Frozen 667-record development build 004

This is a local, non-distributable development artifact. Wording, font design,
whole-screen layout and runtime have not received approval. No emulator, game,
window, focus, input, settings, process-control or save operation was performed.

## Exact artifact

- ISO: `build/poc_ui_667_004/KungFuChaos_UI667_Dev_004.iso`
- Size: 3,482,265,600 bytes.
- SHA-256: `2175ddb821559f61757c310baa85ceea176c2252ae66c4aa3fd9daf43a3be417`
- Resource: `work/ui667_resource_candidate_004/global_en.group`
- Resource size: 3,942,400 bytes.
- Resource SHA-256: `30abef31d4f98907f80430b09a7cbda299ee3f64206aa758ddafb84d2d7e8bad`

The immutable original image, previous candidates and ISO003 were not used as
incremental patch bases or modified. The build starts from the original image,
SHA-256 `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.

## Fixed selection and input policy

The frozen catalog is `workspace/text/reports/draft_worklist_013.json`, SHA-256
`8d28e99449d50e94b9c83289c97ca9174f222f688e007704cdfdc90797a71fb9`.
Its route audit is `work/analysis/ui_font_requirements_014.json`, SHA-256
`eb70028065f54ef1f5fd80d886528c573e4bec6bf2104021ffe09585fe5ba445`.

Exactly 667 statically or conditionally font-joined current wordings are selected.
All 448 remaining original primary records, including `IDS_BUTTON_PLAY`, remain
byte-identical. The denominator is 667 + 448 = 1,115. All 14 saved-film aliases
remain original. No prose was shortened, changed, silently omitted or substituted.
The later epilogue64/training-menu21 catalogs and all nine biography translations
are outside this trial. Extra available glyphs do not select additional text.

Clarification of one frozen notice sentence: “all other448” in
`NON_DISTRIBUTABLE.txt` means 448 retained records in total, including PLAY, not
449. The machine-checked manifests and product bytes use the correct denominator.
The frozen artifact is preserved rather than rewritten for this wording issue.

## Font integration and mechanical gates

The accepted three-font dictionary is
`work/expanded_font_dictionary_004_three_font/assets/global_en.txd`, SHA-256
`8a58062e82e017c3dff60da7a7456da9851829408f272157b7a8f4c42405f3cb`.
It carries all 73 textures, with 70 untouched native chunks and the accepted
SIMPLE004, ORNATE004 and SYSTEM002 replacements. Its independent parent review is
`work/expanded_font_dictionary_004_parent_verify/verification.json`, SHA-256
`9054f503121085d51b8e351ad80737d4aec4e453b76551856830f14f998acc93`.
The three separate ABC files are matched byte-for-byte to that accepted input.

Fresh metrics use the actual accepted ABC records, not hypothetical advances or
missing-glyph substitution. All 667 selected records are covered across 874 style
profiles: SIMPLE409, ORNATE252 and SYSTEM6. The largest individual nominal width
is 500.0 units; the largest individual height is 299.0000305175781 units. No
confirmed individual capacity violation was found. Width640 is only a nominal
diagnostic for consumers without a narrower proven bound. The confirmed
instruction640x480 and subtitle/HUD640x200 capacities are checked separately.
These are not complete-screen, safe-area, animation or runtime fit claims.

The primary builder rejects stale pinned inputs, source identity drift, invalid
protected controls, integer changes, changed quote counts, changed segment-end
spaces, unpaired surrogates, missing glyphs, malformed lookup populations,
established capacity overflow, overlapping writes and unexplained output bytes.
Source keys, framing, BOM, non-record ranges and all unselected raw rows are
preserved. All 1,115 rows also pass a no-op roundtrip and inverse reconstruction.

## Container and final-image proof

The adopted JAM layout is source-based, contiguous, sector-aligned and follows
directory order. It does not use the rejected append-only001/002 arrangement.
Unknown header fields and other record fields are preserved. Of 58 logical
members, exactly five change: strings.inf, global_en.txd and three font ABCs.
The other 53 payloads remain exact. Both record-sector lookup and an independent
accumulated sequential-read model resolve all 58 expected payloads.

The ISO write plan changes only the eight XDVDFS location/size field bytes for
global_en.group and appends the complete new resource. Only five of those eight
field bytes actually differ. Every original prefix byte is compared with its
expected source-based value. The entire append is read back. The ancillary
ISO9660 PVD is deliberately preserved according to the existing raw-media
capacity evidence; this does not claim guest acceptance.

The independent filesystem parser agrees with the source survey. All 400 files
and 23 directories are preserved. The other 399 file payloads are directly
compared. The XBE remains SHA-256
`ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`.
All 58 JAM members were re-extracted from the final ISO into
`build/poc_ui_667_004/readback_global_en/`. A second expected-output stream is
reconstructed from the immutable source and has the exact final ISO hash.

## Evidence and reproduction

- Product report: `build/poc_ui_667_004/verification.json`.
- ISO plan: `build/poc_ui_667_004/expected_writes.json`.
- Resource plan, exact wording bindings and source hashes:
  `work/ui667_resource_candidate_004/verification.json`.
- Current actual metrics and preserved composition caveats:
  `work/ui667_resource_candidate_004/actual_metrics.json`.
- Frozen code and 27 passing fixture cases:
  `work/ui667_build_tooling_004/code_freeze.json` and `test_results.txt`.
- Input manifest: `workspace/scripts/ui667_build_004_pins.json`, 630 pinned files.
- Additive completion binding: `work/ui667_build_tooling_004/completion_binding.json`.

Commands run from the project root:

```text
python tests/test_ui667_build_004.py
python workspace/scripts/build_ui667_resource_004.py
python workspace/scripts/build_ui667_resource_004.py --check-only
python workspace/scripts/build_ui667_iso_004.py
```

Creation commands refuse existing output directories. To reproduce into another
new local directory, supply `--output-dir`; never replace the frozen trial. The
resource builder can compare the complete deterministic resource outputs with
`--check-only` without changing them. The ISO builder always reruns resource
gates and checks exact resource reproduction before writing a new image.

## Remaining questions

Independent postbuild review is separate and pending in the producer report.
SIMPLE/ORNATE2048-height texture acceptance, SYSTEM512 texture acceptance,
transient allocations, peak GPU memory, residency, guest filesystem loading and
actual glyph consumption have not run. Accepted game state, conditional source
routes, later overrides, clipping, shadows, jitter, neighboring controls, menu
transitions and complete screen composition remain unverified. Synthetic
level/combat combinations are not proof that the game accepts those states.

The Korean title video is not part of this trial. No distribution output, release
candidate or human approval is implied. Runtime work still requires permission
consistent with the user's background-only restriction.
