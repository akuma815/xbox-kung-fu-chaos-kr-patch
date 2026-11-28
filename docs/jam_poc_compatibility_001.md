# JAM PoC compatibility 001

## Result

**PASS for the identified normal-group sequential byte-selection and 2,048-byte extent invariant only.** The append-only layout defect found in menu candidate002 does not occur in the actual one-glyph PoC ISO inspected here. This is not an execution, rendering, memory-capacity, cache-selection or release pass.

Target: `build/poc_hangul_001/KungFuChaos_HangulGlyph_PoC_001.iso`.

- Actual full ISO SHA-256: `193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd`.
- Actual size: 3,478,323,200 bytes. Both match the existing PoC verification record.
- Actual ISO-contained default.xbe SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`, binding the code analysis to this image.
- Evidence: `work/analysis/jam_poc_compatibility_001.json`.

## Scope and actual-image method

The existing `expected_writes.json` contains 16 writes, all within two JAM containers: front_end_en.group and global_en.group. Actual XDVDFS entries were traversed from the ISO using the existing read-only `verify_ui_trial_iso.parse` function, without importing or invoking any builder. Every expected write was checked for containment within its named ISO file and equality to its expected after bytes and SHA-256: 16/16 passed.

Both complete JAM extents were then read directly from the ISO, not from extracted folders or build asset copies. Each has group type 0 at +0x21C. For each directory member the audit compared:

- Declared bytes: absolute member sector times 2,048, with the member's current logical size.
- Sequential bytes: rounded header +4 extent plus every preceding member's current size rounded to 2,048, with the same current logical size.

The comparison uses PoC bytes against PoC bytes. It does not require unchanged content relative to the original game. The original member sizes are consulted only to explain why changed logical sizes do not shift subsequent reads.

## Findings

- front_end_en.group: 109/109 offsets match and 109/109 logical byte slices match. Every rounded read remains within the container. The sequential final position is exactly its 391,168-byte file size.
- global_en.group: 58/58 offsets match and 58/58 logical byte slices match. Every rounded read remains within the container. The sequential final position is exactly its 2,115,584-byte file size.
- Header payload start plus payload length equals file size in both containers.
- All 167 rounded member extents remain the same as the original layout. Specifically, attracttitlemovie.fes grows 561 to 586 bytes and attracttitledemo.fes grows 559 to 584; both remain within their 2,048-byte extent. fe_font_system.abc grows 5,428 to 5,452 and remains within its 6,144-byte extent.

Thus the specific loader mechanism established in `jam_loading_constraints_001.md` selects the intended member bytes throughout both modified PoC JAM files. No relocation assumptions were used in place of actual-image checks.

## Evidence and limits

JSON records the actual ISO/full-container/XBE hashes, on-disc directory entry locations, all 16 write checks, and all 167 member positions, sizes, rounded extents and paired byte hashes. JSON readback passed. The complete recorded ISO hash pins the exact PoC artifact; this task did not rerun the historical complete source-to-output diff.

This does not reinterpret earlier runtime observations or establish that Hangul displays correctly. Actual group selection, cache refresh, resource transformation, memory headroom, GPU upload and rendered layout remain separate claims. No emulator, window, input, process, configuration, source, PoC, existing code or test files were changed. Only this new document and its JSON report were written.
