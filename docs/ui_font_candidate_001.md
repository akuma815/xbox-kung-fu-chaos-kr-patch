# UI font candidate 001: isolated static assets

This is an unapproved, development-only candidate for the 21-entry UI draft. It is not an ISO, a patched container, a production input, a release candidate, or evidence that the game renders Korean. No emulator, GUI, focus change, or runtime verification was performed.

## Outcome and limits

- The draft needs 126 distinct characters: eight existing characters plus 116 Hangul syllables and U+2018/U+2019 curly quotes. All 118 additions exist in the fixed Galmuri11 source CMAP, rasterize without touching the 20×28 cell edges, and remain nonempty after BC3 compression.
- A 512×512 atlas retains the original 512×256 BC3 stream as its first 131,072 bytes without recompression or movement. The lower half fits 25×9 = 225 cells; 118 are occupied and 107 remain unused. This is sample capacity, not full-corpus capacity.
- All 225 original glyph pixel crops, horizontal UVs, metrics and codes are preserved. Vertical UVs use V × 255/511, not V/2, because the observed format uses dimension−1 endpoint normalization. Both fallback and ordinary records are transformed. ABC header height also changes from 256 to 512; line height remains 26.
- The index-zero fallback is retained. Sorted codes 32–255 remain followed by the sorted additions. Exhaustive simulation covers all 65,536 uint16 inputs, including missing-code fallback.
- ABC grows from 5,428 to 8,260 bytes (343 records), beyond the original 6,144-byte allocation. This candidate cannot be integrated by the old fixed-allocation patch. The native texture grows by 131,072 bytes as well.

## Deliverables

`work/font_ui_candidate_001/` contains:

- `fe_font_system.abc`: standalone ABC candidate, 8,260 bytes.
- `fe_font_system.native_texture.bin`: standalone RenderWare native texture chunk, 262,272 bytes. It is deliberately not a TXD dictionary or JAM container. Outer native chunk, inner struct, texture height and pixel payload lengths are updated, and the original empty extension chunk is retained.
- `atlas.bc3`: raw 512×512 BC3 payload, 262,144 bytes.
- `atlas_preview.png`: independently decoded static atlas preview, not an in-game capture.
- `glyph_map.json`: deterministic codepoint-to-cell assignment derived from draft text, with ink bounds.
- `verification.json`: input identities, checks, dependencies, output hashes and claim limitations.

Builder: `workspace/scripts/build_ui_font_candidate.py`.
Tests: `workspace/tests/test_ui_font_candidate.py`.

From the project root, use `python -B workspace/scripts/build_ui_font_candidate.py --output-dir work/font_ui_candidate_001_rebuild` for a fresh output directory. Existing directories are refused before building. Use `python -B workspace/tests/test_ui_font_candidate.py` for file-only static regression tests. All data inputs have fixed SHA-256 guards and are rechecked before writing. No existing source, draft, ledger or artifact is modified.

## Font provenance and transform

Galmuri11 version 2.403, SHA-256 `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`, size 16, drawing offset (2,5), ABC metrics (0,18,18). This reuses the existing PoC source and rasterization settings; it does not imply human visual approval. Unicode font license metadata is checked. Copyright © 2019–2025 Lee Minseo, SIL OFL 1.1: https://github.com/quiple/galmuri/blob/main/ofl.md . Preserve applicable copyright and license notices before any eventual redistribution. The original game assets are local-only analysis inputs, not distributable deliverables.

Python 3.12.10, Pillow 12.3.0, FreeType 2.14.3 and fontTools 4.63.0 were used. Pillow DDS DXT5 encoding is checked for deterministic repeat output; Pillow's BC3 decoder separately checks pixels and preview readback. This is an independent decode path, not independent confirmation by another application or the game.

## Next discriminating evidence

The proposed storage layout passes these static checks, but loader acceptance of enlarged ABC/TXD resources, all references and allocations during repacking, texture memory/residency and GPU sampling remain unknown. Pixel-crop identity does not prove normalized GPU sampling identity. Real screen layout, baseline, spacing, readability and all relevant font/style consumers still require coordinated runtime observation later. No runtime launch is authorized by this document.

Before integration, implement and verify isolated container relocation with complete offset/size propagation and protected-range checks. If enlarged resources are rejected by the loader, investigate consumer limits or separate state-specific glyph providers; do not silently remove characters or shrink approved wording. The original 512×256 blank area is not sufficient evidence for this 118-glyph repertoire. No product-design choice, wording approval, logo approval or full-game compatibility is implied.
