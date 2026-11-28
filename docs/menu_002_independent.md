# UI63 corrected 002 independent artifact audit

Status: PASS_STATIC_ONLY_NON_DISTRIBUTABLE. Independently verified actual bytes, not merely producer reports. No GUI, emulator, window, focus, input, runtime configuration or boot operations were used. No original, candidate, builder or ISO was modified. This audit creates only its own checker, report, documentation and test logs.

## Actual image and preservation

- Source: 3,478,323,200 bytes; SHA-256 `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.
- Corrected 002 ISO: 3,482,789,888 bytes; SHA-256 `a15ea526d00d4466c3ef39278321b8742517322d9adb4df0dc0faf42ab12cd0d`.
- Actual appended resource: 4,466,688 bytes; SHA-256 `cce11ee0b7f71e8d1c7ff26a7cf6f4c82675f8cc3e886ab7db602b71e14acf00`.
- Compared every source-prefix byte and every appended byte. Exactly five source-prefix bytes change at offsets 547200, 547201, 547202, 547205 and 547206, all within the single eight-byte XDVDFS sector/size field at 547200. Field changes from `e3b6010000482000` to `60ea190000284400`. There are no other prefix changes or append padding.
- Independently walked both raw XDVDFS directory trees: 400 files and 23 child directories, nonoverlapping bounded extents, exact names/order/metadata except the intended group relocation. All 399 other complete files have matching contents and hashes.
- Original group remains unchanged, with all 58 source members also matched against direct original-ISO slices and extracted copies.
- Prior one-glyph PoC SHA-256 remains `193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd`; prior UI63 001 ISO remains `26d8ab0d0c92551fc89bbc9628a0051e9108918a041ae48dadb7631252e69f7a`.

## Resource and actual text/font checks

The checker does not import builders. It independently parses JAM entries and RenderWare TXD/native chunk boundaries, decodes both actual INF streams, and reads all ABC records. Producer input/write reports are cross-checked only after independently deriving allowed writes and populations.

- 58 JAM members, exactly four replacements, 54 unchanged; original historical member storage preserved. New extents are contiguous, sector-aligned and zero-padded with exact coverage.
- 73 native textures, exactly ORNATE/SIMPLE replaced, 71 unchanged. Other TXD children and ordering are preserved.
- All 63 selected wordings exactly match hash-pinned external drafts and demand wording identities. All 1,052 unselected records retain exact original bytes, with full INF framing reconstructed. An independent UTF-16LE line parser also verifies all 1,115 keys, order and actual values.
- ORNATE: 322 records, 97 added Hangul. SIMPLE: 369 records, 142 added Hangul and two quotation marks. Actual code tables exactly cover the required repertoires without duplicates, omissions or extras. Every added glyph has nonempty decoded alpha within its bounded rectangle.
- All 450 original glyph records across both families preserve U, metrics and codepoints. All 900 old V endpoints equal the actual binary32 bytes of source V/2, with exact `newHeight*newV == oldHeight*oldV`, also checked as binary32 products.
- Old compressed texture blocks and the complete decoded upper halves are identical. Native textures are byte-identical to 001; ABC differences from 001 are confined to old-record V fields. Original header geometry/metric fields remain correct, with expected doubled atlas height, expanded max codepoint and record count.

The previous crop-only oracle is not used to claim normalized sample preservation. New-glyph bounds still use their historical endpoint convention: coverage and nonempty pixels do not prove their sampling design, appearance, baseline, spacing or filtering.

## Full discovered tests

Final stable snapshot: **174 passed, zero failures/errors/skips**. This consists of **163 in workspace/tests plus 11 in tests**. It includes five draft-catalog selection tests and eight Final Cut dynamic-control tests. Exact discovered IDs and source hashes before/after are in `qa/logs/menu_002_tests_final.json`; the before/after snapshots are identical. Test output is `qa/logs/menu_002_tests_final.txt`.

The earlier run passed 169 tests (158 plus 11) but a new five-test file appeared during it. That run is retained honestly in `menu_002_tests.json` and `menu_002_tests.txt`, not represented as final complete coverage. The normal regression suite imports builders for in-memory and synthetic checks; the independent actual-artifact checker does not.

## Reproduction and evidence

Run `python -B workspace/scripts/verify_menu_002_independent.py`. It reads existing artifacts and refreshes only `qa/logs/menu_002_independent.json`. Console output from this run is `qa/logs/menu_002_independent_console.txt`. Full raw directory/file hashes, append evidence, endpoint totals and resource checks are in the JSON report. Run tests with `python -B -m unittest discover -s workspace/tests -v` and separately `python -B -m unittest discover -s tests -v`; retain a file/hash/ID snapshot when work is concurrent.

## Explicit limits

The preserved ISO9660 PVD reports 1,698,400 sectors, whereas the corrected image physically contains 1,700,581 sectors. Its root record is zero. The extended XDVDFS file extent is bounded by actual image length, but this unchanged PVD geometry remains an **unverified media-acceptance risk**, not an accepted format/runtime result.

Actual GPU state, native upload/residency, loader acceptance, allocation behavior, new-glyph sampling design, Korean visual quality, menu transitions, clipping, interaction and gameplay remain unverified. The static normalized-coordinate proof does not establish those outcomes. Conditional SIMPLE lock-key reachability remains unresolved. Draft wording/font design are unapproved; title-video graphics and storage warnings are outside this ISO scope. The ISO remains unrun, non-distributable and not release eligible.
