# Crate label proposal 001: development evidence, not adopted artwork

## Result

The two exact reviewed labels fit at native 128×128 scale without clipping their font-rendered ink: 파손 주의 (11 px font, 41×10 ink) and 취급 / 주의 (15 px font, two complete lines, 28×15 and 27×14 ink). No character, stroke, word, warning symbol, or gameplay meaning was deliberately omitted. A native RGBA proposal and an isolated mip0 BC3 RGB-only encoding test are supplied. This is NOT a complete texture replacement: mips1–7 have no Korean candidate. Human artwork approval, consumer verification, build selection, runtime verification and release eligibility are all false.

At actual size, the lower label is readable, while the upper warning is visibly tiny and should not be advertised as proven readable in gameplay. Enlarged inspection confirms complete Hangul ink and shows BC3 softening. The synthetic clean plates are conspicuously smooth horizontal bands, especially below. Their visual quality requires a human decision; the result is a bounded technical proposal, not final artwork.

## Review first

- comparison_native_source_rgba_bc3.png: left original, middle deterministic RGBA proposal, right decoded isolated BC3 test; each panel is exactly 128×128. No full texture was resized in candidate production.
- comparison_diagnostic_4x.png: nearest-neighbor magnification ONLY for diagnosis, not a texture input.
- source_all_mips_native.png: original eight mips at their real sizes, laid side by side.
- editable_mask_mip0.png and parameters.json: candidate half-open rectangles [28,4,116,16] and [16,80,108,112]. These are proposed masks, not previously human-approved masks.
- proposal_rgba_mip0.png and isolated_bc3_decode_mip0.png: full native-scale image files.

I directly viewed the original mip0, final native comparison, final 4× diagnostic, native all-mip sheet, and individual original mips1 and 2. Mips3–7 were visible at native size on the sheet; those tiny images do not preserve readable words. The first internal mask trial failed because it left the right half of the English lower label; it was rejected and the lower mask widened to contain the complete original words before the final proposal. No rejected trial was applied to source.

## Source reconstruction and invariants

Original ISO: 3,478,323,200 bytes; SHA256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. The entire ISO was freshly hashed before and after this preparation, not merely inherited.

Exact storage: dinosaur.level / dinosaur.txd, member0 at container offset8192; TXD ISO offset78069760, length4077856, SHA256 7ecd49c6b45a8dbc30533aa7cfa3f41df439bd6fe0786d7d06891da12170ff9c. Texture ordinal10, din_crate, native struct TXD offset733704, size21992, SHA256 d4a8df705a225fd8fbd27fe59964413af5e8d501256e71ec60253c31b197fb29. Platform5, Xbox format15, BC3/DXT5, 128×128, eight mips. All eight native mip lengths and boundaries were freshly parsed and decoded; the cursor ends exactly at the native-struct boundary. Complete offsets and raw/pixel hashes are in source_binding.json.

Mip sizes: 128²/16384 bytes, 64²/4096, 32²/1024, 16²/256, 8²/64, 4²/16, 2²/16, 1²/16. The native structure is copied verbatim solely into this analysis directory. A no-change source copy is byte-identical. This is a narrowly declared byte-splice/no-op contract for this one texture, not proof of a general lossy decode/re-encode round trip or all-TXD support.

Original mip0 RGBA exactly matches the frozen reviewed PNG. All prior review fixed pins match. 1,373 input file pins, covering all files in environment_graphics_review_001, graphics_text_population_003 and graphics_text_population_006, the review's additional fixed references, and the complete original ISO, match before/after. These are the explicit preservation denominator, not a claim that every unrelated project/build file was hashed. No source, prior directory, workspace/build input, current014 container, ISO, or original/live HDD was written. Outputs are only in this new directory.

## Exact wording and deterministic font

reviewed_wording_binding.json preserves the two frozen authored records and verifies their draft_text equals the proposal text. The later independent wording review remains the semantic review source; its source snapshot's historical unreviewed state was not edited. Line wrapping in the lower label is proposed layout only.

Existing local C:\Windows\Fonts\NotoSansKR-Regular.ttf is used as the identifiable letterform source. Its embedded version is 2.004-H2, with SIL Open Font License1.1 metadata. The binary hash, license/name metadata and Pillow12.3.0, FreeType and fontTools versions are in font_provenance.json. No font binary was copied, installed or downloaded, and no image was transmitted externally. Required characters exist in the cmap; complete rasterized ink boxes are measured before compositing. This is deterministic rendering of existing glyphs, not invented per-pixel Hangul strokes.

## Masks, clean plate and protection

The total editable area is4000 pixels. Every original RGBA pixel outside those rectangles is retained exactly, including glass icon, upward arrows, diagonal timber, frame, screws and exterior wood grain. All alpha is retained exactly; source alpha is255 everywhere. Inside the candidate rectangles the original lettering and some wood are replaced with an EXPLICIT SYNTHETIC clean plate: for each row, RGB is interpolated between the immediately adjacent left and right source pixels. This is not authentic recovered hidden wood and must never be described as restoration of original background. Horizontal banding and loss of inside-mask grain are material visual compromises. No frame or protected icon pixel is changed.

## BC3 feasibility and limits

All mip0 masks are aligned to4×4 blocks. The isolated test encodes RGB using Pillow's DXT5 encoder but copies only the eight RGB bytes of the250 fully-contained blocks. All alpha bytes and all other source blocks remain byte-identical. Decoding the isolated result proves exact outside-mask RGBA preservation and exact alpha preservation. isolated_expected_rgb_writes.json records every allowed RGB block write against the immutable mip0 source. It is not a container/product write plan.

Lossy BC3 RGB encoding changes3923 pixels relative to the uncompressed proposal, all inside the permitted masks. That count is not a perceptual-quality score. Source-to-decoded-test changes3995 pixels. The direct comparison shows slightly weaker/softer fine strokes; it does not establish runtime legibility. No headers, mip count, dimensions, native structure or TXD were rebuilt for a modified output.

## Mip-specific unresolved work

At mip1 the top ink footprint would be only about20.5×5 pixels, and the lower lines about14×7.5. At mip2 they halve again. Original mip1 already has materially weaker English labels; mip2 text is severely collapsed. Full Korean stroke fidelity cannot be claimed from the mip0 fit. No Korean mips were generated, no original mip was silently replaced, and no mip0-only payload is eligible for product integration.

Naively projecting the top mask into mip1 yields [14,2,58,8], which is not4-pixel block aligned. Re-encoding enclosing blocks would touch protected pixels outside that projected region. The same problem worsens at smaller levels; a tiny mip eventually shares a single BC3 block with protected source art. A full-texture downscale/re-encode would violate the preservation contract and was not performed. An indices-only or constrained-endpoint partial-block scheme could preserve protected texels but has not been implemented or shown to retain required glyph contrast. A complete all-mip source-preserving candidate remains unresolved, not technically impossible in all conceivable schemes.

Bounded alternative for review: retain this larger lower two-line treatment, but request a deliberately taller upper text mask or redesigned small label plate before trying larger Korean lettering. That changes more inside-mask grain and does not solve tiny-mip readability by itself. Do not silently enlarge masks, remove strokes, simplify wording, replace the glass/arrows, change mip count, or disable mipmaps. A human may instead defer this asset pending actual screen-size evidence; that is a scope decision, not a claim that it is unused.

## Actual consumer and next safe step

Known storage and imagery establish a shipping warning, not an interaction instruction. The prior DFF-material reference inventory contains no exact din_crate match. The006 population contains no decoded-RGBA-identical entry to this texture; its other crate-named texture titcs_crate_new is different and is not included. The prior source-only consumer-route report establishes other textures' paths, not this crate's. Exact model/material selection, TXD residency, normal-play camera route, shared use and actual sampled mip are still unresolved.

Next safe step: independently review this exact proposal's lettering, masks, synthetic plate, protected bytes and isolated BC3 output. Then perform bounded source-only tracing for din_crate's actual consumer; choose mip strategy against that evidence. Human visual approval is required before adopting artwork; separate consumer/runtime evidence is still required before claiming completion. Keep this directory out of current014 and all product selection. No UI, input, xemu, game, live/original HDD, EEPROM, title movie, installation, upload or external transfer was used.
