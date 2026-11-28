# Independent fallback PNG verification

PASS_STATIC_DEVELOPMENT_ONLY. The frozen 1,249-byte candidate has SHA-256 225801bbe6932d4f002469435f32d73bfe5eb939fc9cd3c2e33b251a8ee05ed2. No producer verifier, encoder, or filesystem parser is imported by this verification. All inspected frozen inputs stayed byte-identical before and after.

## Reconstructed facts

- A separate PNG chunk reader checks every CRC, exact chunk sequence, IEND end, zlib stream end, scanline lengths and all five filter types. Independently unfiltered source and candidate RGB equal Pillow decoding. RGB 512x256, 8-bit, no palette, transparency or interlace. Original IHDR, gAMA and cHRM are exact; gAMA is 22727/100000. Only IDAT differs.
- Exact pinned Galmuri11-Bold.ttf at 12px BASIC was rendered afresh from the authored text. Pixels equal both selected artwork and actual candidate. Line boxes are [154,114,357,125] and [136,131,375,142]. All glyphs exist in the font cmap. Pixels outside [96,108,416,148] equal source, including the entire black background.
- Fresh filter-zero, zlib-9 encoding exactly reproduces the frozen candidate twice, including after independent decode. Original no-op identity is retained-byte identity, not original recompression identity.
- A newly implemented recursive XDVDFS parser traverses all 423 entries of both original and current010, checking directory trees, bounds, duplicates and overlapping extents. The actual named loadfail/load_error_en.png record, 6121 source bytes and complete 6144-byte extent are identical in both images. This is bounded identity, not a whole-image rehash.
- In-memory integration simulation writes only 1249 bytes at 1569959936 and changes only directory size bytes at 1569957896 from e9170000 to e1040000. Sector 766582 and all other directory bytes remain exact. Bytes [1569961185,1569966080), including the original 23 padding bytes, are retained. Directory-sized candidate ends exactly at IEND. No ISO was written.
- Fifteen independent negative tests reject CRC damage, truncation, stale tail, valid-CRC wrong gamma/dimensions/chromaticity, valid-PNG protected/interior pixel corruption, missing font glyph, source-as-candidate, payload overrun, wrong directory offset, stale logical size, tail-zeroing plan, and third write. These test the independent structural/art/plan gates, not merely a candidate hash mismatch.
- Prior wording authority and new shared wording hashes match. Both newer representations have the exact same source transcription and Korean draft as the old authority. Review002 binds the same hashes, one semantic unit, two physical representations, zero new translations. Prior review001 files are unchanged.

## Visual review

Opened actual_pixel_review.png and actual_fallback_640x480.png. Actual source pixels show the two English sentences. Actual decoded candidate shows complete Korean strokes and both sentence endings, centered on black with clear separation and no English residue or clipped glyphs. At the native size it is small pixel text but legible in this static view; enlarged nearest-neighbor inspection preserves the exact pixels. The 640x480 composition is pixel-identical to the frozen fallback preview.

This independent agent inspection is not human presentation approval. Raw RGB identity does not establish gamma-adjusted device perception. No actual error-screen rendering, language selection, early suppression guard behavior, or complete failure-route coverage was tested. Native load_error remains unselected because active draw is unresolved. No UI, input, xemu, live HDD, EEPROM, upload or title change was performed. This is development-only and does not establish release eligibility.

## Reproduce

Run python -B work/remaining_image_components_independent_001/disc_png/verify.py. Outputs stay under this review directory. verification.json records hashes, format data, all negative results, source/current named extents and frozen input snapshots. actual_pixel_review.png and actual_fallback_640x480.png are visual evidence generated from independently decoded bytes. No operational blocker or denial occurred.
