# ORNATE004 standalone font candidate

Static-only, unapproved development asset. No game integration or runtime verification.

## Frozen scope and supply

- Audit014 SHA256: `eb70028065f54ef1f5fd80d886528c573e4bec6bf2104021ffe09585fe5ba445`.
- Catalog013 has 668 primary drafts, 667 statically joined routes and one unresolved PLAY record.
- This font covers 252 primary records plus 0 separate biography units. Required repertoire: 341 codepoints, 328 Hangul. New glyphs: 41; missing after: zero. No missing-character fallback or prose change.
- 553 ABC records including fallback, 328 occupied append cells of 756 geometric cells. Existing glyph-map objects and every inherited ABC record are byte-exact.
- Dimensions remain 512 x 2048. The inherited mixed historical endpoint-denominator conventions remain unchanged. Actual sampling is always W*U and H*V.

## Transparent guard cell

A rejected preflight correctly found changed transparent RGB in an inherited linear support, despite identical alpha. No assets were published for that preflight. The current candidate reserves the entire empty slot 287 rather than changing the verified BC3 encoder.

- Reserved rectangle, exclusive end: [476, 1052, 504, 1088].
- Protected inherited support: [{'codepoint': 55176, 'support': [448, 1052, 477, 1086]}].
- New occupied slots: [288, 289, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 323, 324, 325, 326, 327, 328].
- Unoccupied cells: 428; one is the reserved guard. Safely appendable remaining cells: 427.

All new cell rectangles are disjoint from every inherited sample support. All inherited sampled RGBA bytes, including transparent RGB, remain exact. Historical glyph allocations never move.

## Verification

- 22 tests passed; all 12 final outputs reproduced byte-for-byte.
- Full inherited and final atlas RGBA independently decoded by a separate pure-Python algorithm and compared with Pillow. This is not independently authored external review.
- All 65,536 uint16 lookup cases checked; required glyphs never use fallback.
- Complete glyph inventory, all inherited sample support hashes, BC3 expected row writers, and new raster/decoded-alpha checks are included under assets.
- 2583 BC3 blocks changed within 2583 allowed blocks; all other blocks exact.
- 579 input hashes rechecked before/after. Prior candidates, original assets and canonical text remain unchanged. Live project README and STATUS are not build inputs.
- Separate reviewer completion is not claimed in this document.

## Payload and memory quantities

BC3 payload is 1,048,576 bytes, unchanged from003. Native texture is 1,048,704 bytes. Standalone TXD is 1,048,744 bytes and contains ONE texture only; it must never replace the full game dictionary. ABC is 13300 bytes, +984 bytes versus003.

Offline decoded RGBA is 4,194,304 bytes per atlas. It is not a GPU allocation measurement. Loading, 2048 texture acceptance, residency, total peak memory, composed-screen layout, readability and font design remain unverified.

## Reproduction

From project root:

`python -B work/ornate_expanded_candidate_004/build_candidate.py --check-existing`

`python -B work/ornate_expanded_candidate_004/test_contracts.py`

The build without --check-existing refuses an existing assets directory. Frozen code and source identities fail closed. `completion_summary.json` lists exact paths and hashes. The new-glyph PNG is static decoded atlas evidence, not a gameplay screenshot.
