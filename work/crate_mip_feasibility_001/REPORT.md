# Crate proposal002: bounded eight-mip feasibility, unselected

## Result and limits

The fixed proposal002 can be represented across its exact eight-mip protection contract without changing protected RGBA, original alpha bytes, native metadata, or zero-mask tiny mips. This is a bounded codec feasibility result, not an accepted artwork, complete localization, consumer-compatibility, runtime, product-selection, or release result. Only isolated mip payloads and previews are persisted. No complete native replacement, TXD, container, ISO, or product asset is emitted.

Full-image visual review of native and diagnostic comparisons finds the mip0 Korean forms 파손 주의 and 취급 / 주의 complete and unclipped, with the existing two-line lower layout. The grain is materially better than rejected001's horizontal plates, but uneven synthetic vertical smearing and bright transitions remain conspicuous, particularly behind the lower label. There is no authentic hidden-background recovery claim. No legible English word remains in the mip0 or mip1 candidate visual review. Mip1 Korean is severely reduced, especially the top warning; full glyph readability at mip1 and below is not asserted. Mip2 onward is too small to support a complete-character or OCR-like absence proof. At mip3/4, protected mixed-footprint source texels deliberately retain old source blur; mip4's entire top-warning footprint is protected. Mips5–7 remain wholly original. This is not a claim of source-language-free mip filtering.

Important separate codec defect: mip0 changes 477 of 1,805 inside-envelope pixels outside BOTH the old-letter removal mask and Korean ink mask, including 312 lower-label pixels. Those originally visible wood pixels are unchanged by the RGBA proposal but changed by coarse full-block BC3 fitting. This is distinct from donor-interpolation streaking. Outside the broad allowed envelope stays exact; preservation of ALL nontext art within that envelope is false. Consequently the broader 'change text only' art gate is not passed even though the frozen envelope's formal protection gate passes. A future fine-mask constrained codec would be a separately authorized/frozen experiment, not a reinterpretation of this test.

## Exact measured mip matrix

| Mip | Size | Editable texels | Full / partial blocks | Changed bytes | Changed pixels | RGB target RMSE | Protected RGBA / alpha bytes |
|---|---|---:|---|---:|---:|---:|---|
| 0 | 128×128 | 4000 | 250 / 0 | 1258 | 2568 | 5.7465 | exact / exact |
| 1 | 64×64 | 1000 | 54 / 18 | 433 | 903 | 6.7909 | exact / exact |
| 2 | 32×32 | 250 | 10 / 9 | 94 | 205 | 7.6712 | exact / exact |
| 3 | 16×16 | 54 | 0 / 11 | 15 | 34 | 6.8168 | exact / exact |
| 4 | 8×8 | 10 | 0 / 2 | 4 | 5 | 7.3666 | exact / exact |
| 5 | 4×4 | 0 | 0 / 0 | 0 | 0 | n/a | exact / exact |
| 6 | 2×2 | 0 | 0 / 0 | 0 | 0 | n/a | exact / exact |
| 7 | 1×1 | 0 | 0 / 0 | 0 | 0 | n/a | exact / exact |

Partial-block-only editable-texel RMSE is 8.2729, 9.8492, 6.8168 and 7.3666 for mips1–4, over 136, 90, 54 and 10 texels respectively. Error is descriptive, not a visual-acceptance threshold. Protected texels whose integer mip0 footprint intersects a label region number 18/9/12/4/1 at mips3/4/5/6/7; all retain source RGBA exactly. Mips1/2 have no mixed-footprint texels because source rectangles align at those scales.

## Source identity and exact boundaries

`supplement.py` independently traverses the XDVDFS directory tree from the volume descriptor in BOTH the original and current014 images, parses the JAM directory, parses TXD chunk boundaries to find din_crate, and compares the native source bytes. It does not infer compatibility from an ISO filename. `independent_boundaries.json` contains exact outer container extent, directory entry offset, JAM member fields and hashes for both images.

The parsed dinosaur.level starts at ISO byte 78,061,568. JAM member0 dinosaur.txd starts at container byte8192 / ISO78,069,760, length4,077,856, SHA256 7ecd49c6b45a8dbc30533aa7cfa3f41df439bd6fe0786d7d06891da12170ff9c. Its din_crate native struct is TXD offset733704, length21992, SHA256 d4a8df705a225fd8fbd27fe59964413af5e8d501256e71ec60253c31b197fb29. All these exact bytes match in original and current014. Source mip payloads are sequentially parsed with their actual size prefixes starting at native offset88; final cursor is exactly21992. Each raw payload matches frozen001 and each independently decoded RGBA matches Pillow and frozen source PNGs. This establishes the tested texture's unchanged exact source compatibility, not a whole-current014 verification.

## Frozen mip0 validation

Inherited original/prior pins plus all001/002 files are SHA256-checked before and after `test_mips.py`; `pins_before.json` and `pins_after.json` match. The whole original ISO is included. All prior files remain untouched. `supplement.py` reproduces all2007 same-column donor pixels, checks nearest eligible donor bounds and exact synthetic plate, verifies the installed font hash, reproduces exact glyph mask/placement and entire RGBA proposal, and compares exact wording to both parameter and wording-binding records. The glyph extents lie inside the unchanged label boxes. Existing wording-binding records explicitly retain human_approval=false and individually_authored_unreviewed_working_proposal; matching them does not convert them to human-approved translations.

## Explicit filter and BC3 fit

- Mip0 is the exact frozen002 RGB-only BC3 payload, independently decoded; no re-fit or art change is made.
- For every eligible mip1–4 texel, average the frozen uncompressed proposal002 mip0 RGB over its entire integer 2^level square footprint, then use NumPy nearest-even rounding to uint8. This is a local box average in encoded RGB values, not linear-light filtering, not sequential lower-mip downsampling, and not a demonstrated replica of the original game's mip generator. Outside the mask target RGB is the original per-mip decode.
- Recompute footprint eligibility independently and require equality with every frozen planned mask. No masks are expanded.
- A full editable 4×4 block is encoded alone using the pinned installed Pillow DXT5 encoder; only its eight RGB bytes are copied. No whole lower texture is re-encoded. Exact Pillow version is in struct_checks.json.
- A partial block keeps original RGB565 endpoints. Fit each permitted texel to the closest source palette RGB by squared Euclidean RGB error; ties choose the lowest palette index. Change only that texel's two-bit index. Protected indices and all endpoint bytes are verified unchanged.
- All original per-mip alpha bytes are copied, including unused endpoint/index bits. Alpha is never downsampled from mip0. All source-decoded alpha pixels match.
- The independent BC3 decoder uses RGB565 bit replication and integer interpolation, matching Pillow exactly for all8 source and all8 candidate mips. The frozen plan's descriptive luma calculations used scale-and-floor expansion; those approximate lumas are not used for fitting. This avoids treating approximate plan metrics as codec truth.
- Mips5–7 are original byte-for-byte, including padded storage outside the logical 2×2/1×1 dimensions. They are not re-encoded.

## Preservation and test evidence

`expected_writes.json` enumerates each actual byte difference with unique native offset, source byte and target byte. In-memory assembly starts from the immutable native and applies those writers, checks source preconditions and nonoverlap, verifies every final difference is owned, verifies the size and all unowned metadata, and inverses exactly to the original. The unchanged no-op serializes the original bytes exactly; it is intentionally not a lossy decode/re-encode claim.

`acceptance_negative_controls.json` records eight corruptions rejected by the actual acceptance validator: duplicate writer, wrong source byte, metadata-size corruption, alpha-byte corruption, forbidden tiny-mip mutation, outside-mask block mutation, protected partial-block index mutation, and truncated native. A separate truncated BC3 control is rejected by the independent decoder. `persisted_readback.json` confirms every saved isolated payload decodes exactly to its saved candidate image. `test_mips.py` plus `supplement.py` reproduce the bounded experiments; commands are `python work/crate_mip_feasibility_001/test_mips.py` then `python work/crate_mip_feasibility_001/supplement.py` from any directory. Paths resolve from the scripts; the font is read from the existing pinned installed location. No software/font installation occurs.

## Review artifacts and next choices

- source_target_candidate_native.png: source / target / actual BC3 candidate, all eight mips at native sizes, top to bottom.
- source_target_candidate_diagnostic4x.png: nearest-neighbor enlargement for analysis only.
- decoded_mip0.png through decoded_mip7.png and target_mip*.png: isolated images.
- isolated_mip*.bc3: unselected development payloads, not complete native replacements.
- mip_results.json, partial_fit_and_retained_blur.json, codec_collateral.json, mip0_reconstruction_checks.json, struct_checks.json, independent_boundaries.json, persisted_readback.json, acceptance_negative_controls.json: measured evidence.

No technical protection blocker required relaxing the frozen masks. The actual blockers to adoption are artwork quality and codec collateral, tiny-mip/source-blur scope, and unresolved real consumer behavior. Feasible next choices are (1) a separate constrained fine-mask encoder/repair study with a fixed art reference and independent tests, (2) human review of a deliberately styled treatment and its allowed losses, or (3) defer this crate. The full native candidate is withheld because strict nontext-art and consumer gates are not all satisfied. Do not integrate mip0-only, disable mips, or alter dimensions to conceal limits. Runtime consumer evidence belongs to the separate crate_texture_consumer_001 investigation and cannot be inferred from these codec passes.

All writes are confined to this new work directory. No UI/input/emulator, live/original HDD, EEPROM, title movie, upload or installation was used. No final asset/container/ISO was changed or selected.
