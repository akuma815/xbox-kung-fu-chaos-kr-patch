# Sunscreen native feasibility 001

## Decision

Mipmap 0 passes the bounded preservation and glyph checks. A complete native is **withheld**, not selected: lower-mip presentation/reference policy is not resolved. This directory contains one diagnostic BC3 result per mip, not a usable TXD/native/container/ISO replacement. No product inputs, earlier experiments, crate assets, UI, emulator, disk state or selection were modified.

The strongest positive result is that all 99 Korean ink pixels survive mip0 BC3 at the exact requested RGB [255,251,239]. No glyph ink is lost and no extra ink is classified inside the domain by the recorded nearest-background/cream test. This is a raster comparison, not proof of in-game legibility.

## Independent input verification

- Read actual original ISO and current014 member and native bytes, not merely cached PNGs. Both island.txd members match b0ec924e436531b45d5b836bd5fec7764081a0a71fdf1001931049509438cd43. Native structures match d8f755fa747a69227bfe6e8800686a3013c0083bd5a4611e1c1748291c3f00a0, 11060 bytes. All seven actual mip payload hashes match independently recorded sources.
- The header, format, 64x128 dimensions, seven length fields and seven payload boundaries were parsed and source native reassembly is byte-exact. No changed native is emitted.
- Independently rebuilt exactly the 738-pixel domain, 116 unique source boundary donors, harmonic reference, and rendered PNG. Reconstruction residual is 5.115907697472721e-13. PNG changes are exactly 734; exterior RGBA, every alpha sample, source 15 and all y<75/sun pixels are exact. The 17 text-associated fringes plus 11 expressly permitted ambiguous gradient pixels remain the only added scope. Prior 710/727 artifacts are pinned and untouched.
- PNG RGBA SHA256: 196259413a36ab96adf258c60b87e4adfb5c8d50346f8f9a0345a09b246e2c89. Harmonic reference RGBA SHA256: 778bf93f22d2f6a11f8b59c26019f08a7dc477109ddc674a7b9f168200364a9a.
- Galmuri7 local font SHA256: 3882bd35066c26b0392cd4963ff9b3c151041dec34adc9d5633d137d1d9b9855. Embedded metadata identifies Lee Minseo, version2.403, SIL OFL1.1. All five demanded syllables have explicit non-.notdef cmap entries and nonempty complete raster glyphs. The independently reconstructed phrase ink equals the prior 99-pixel mask. No font digits replace source15. Mixed layout remains26x10, not the fully font-rendered27x7 phrase. This verifies local file provenance/metadata and content identity, not an independently authenticated upstream download history. No font is redistributed.
- Wording remains the conditional development draft 선크림 / 지수 + original15, draft SHA256 4f40a551cb79d10698e53cc43145c5c24cac6bf964c3d09167c229a4be042e6d. Human final approval and product selection remain false.

## One bounded codec experiment

For full editable 4x4 blocks, fit RGB565 endpoints/selectors using the existing deterministic codec while copying all original eight alpha bytes. For partial blocks, retain original alpha, both RGB endpoints, and every protected pixel selector. Only editable pixel selectors may change. Unaffected blocks are copied. No broad envelope or opportunistic smoothing is used.

Mipmap0 has36 full and24 partial blocks. Its persisted diagnostic payload is8192 bytes, SHA256 4d8fa37a0db01d5d40b41415294712790b3a1e2acf6cfbc441292635db4f6e3b. Its decoded RGBA SHA256 is8f43acc6c827a6a9ebab1c7d483a27fd52a8ca68f39b612d83876c3e366be0c9. Actual decoded changes=696; exterior changes=0; alpha changes=0; numeral changes=0; motif changes=0. Editable RGB error against PNG: MAE1.903794, maximum21. These errors are background quantization within permitted pixels; the99 cream text pixels are exact. All390 formerly bright cleanup pixels become non-bright where the reference requests cleanup. Visual enlargement confirms readable intact glyphs and no identifiable residual English forms at mip0. It also shows smooth reconstruction and retained protected block shoulders; neither is authentic recovered art.

## Seven-mip matrix

| Mip | Size | Bytes | Editable pixels | Changed pixels | RGB MAE / max | Result |
|---|---|---|---|---|---|---|
|0|64x128|8192|738|696|1.904 /21|Preservation and glyph raster pass|
|1|32x64|2048|172|161|4.764 /40|Blurred glyphs; residual bright sample; presentation unresolved|
|2|16x32|512|36|33|12.954 /72|Strong palette restriction; no readable Hangul claim|
|3|8x16|128|5|5|5.400 /20|Six projected glyph-support samples fall outside safe mask|
|4|4x8|32|0|0|0 /0|Entire source mip retained|
|5|2x4|16|0|0|0 /0|Entire source mip retained|
|6|1x2|16|0|0|0 /0|Entire source mip retained|

Every row has zero decoded exterior, alpha, digit and motif changes under both decoders. `mip_result_matrix.json` records all exact source/reference/candidate/decoded hashes and counters. `mip_comparisons.png` shows each source, reference and decoded result at enlargement and native scale without overlap.

Each experimental lower mask includes only pixels whose complete aligned 2^level by2^level mip0 footprint belongs to the738 domain. Every any-overlap source-digit/motif footprint stays protected. Each lower reference starts with that actual decoded source mip; only safe RGB samples use a BOX-filtered PNG. Source alpha is copied everywhere. This is an explicit conservative geometry policy, **not** proof of the original game's mip generation filter or an adopted lower-mip art reference. It cannot justify expanding an ownership boundary.

Naively downsampling the entire PNG would change24/9/4/2/2/1 protected digit-footprint samples in mips1–6 compared with the actual source mips. The composite references and persisted outputs change zero. These are explicit measured checks, not reliance on unchanged mip0 digits.

Source bright-text support crosses the protected boundary at1/7/9/6/2/1 samples in mips1–6; those original samples are intentionally retained. Mip1 also retains one bright cleanup sample inside its allowed mask due to fixed partial-block palette. The support counts diagnose possible residual source contributions, not readable English OCR. Mip1 is visibly blurred; mip2 and below do not retain independently legible Korean syllables. At mip3 six of eleven projected glyph-support samples are outside the permissible mask and cannot be authored by this experiment. Mips4–6 have no safe editable pixels and remain source byte-for-byte. Claiming a complete localized mip chain would therefore be unsupported.

## Controls and scope

Both a separate pure-Python BC3 decoder and Pillow's compiled decoder agree byte-for-byte on decoded RGBA for every actual source and every persisted diagnostic payload, including logical2x4 and1x2 mips with physical4x4 blocks. Agreement is static codec evidence, not target-runtime proof.

Source-first no-op is identity preservation of valid source encoding, not falsely calling a lossy recompression lossless. Each diagnostic's inverse restores source bytes exactly. `write_ownership_inverse.json` enumerates each unique block writer and old/new bytes; final byte changes equal the declared writer set. Original alpha bytes are retained even in full editable blocks. All prior input pins are rechecked.

Fourteen meaningful negative controls independently corrupt protected color endpoints or alpha endpoints, then actually decode and fail exterior equality at all seven mip levels. An initial attempted selector flip was ineffective on a constant source block and was not counted as a passing negative control; it was replaced by deterministic decoded corruption. No art variant resulted from this control correction.

The full current014 ISO was additionally hashed after experimentation and matches0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307. The source/current member reads and ISO size/mtime checks are in independent_png_review.json; the whole-file check is separately persisted in final_verification.json. Original whole-ISO hash is not claimed recomputed.

Static reachability remains isl_suncream -> isl_ent_spa_nc0_lotion.dff -> ent_spa_nc0_lotion attached to ent_spa_nc0 in island, as previously established in work/custom_material_refs_001. No draw, cache, load transition, residency or runtime readability evidence is added.

## Next decision, no automatic adoption

The evidence supports retaining this mip0 candidate for review. It does not support silently making all mips a product replacement. A human quality/scope decision is needed on the thin compact glyph appearance and lower-mip policy: permit an explicitly source-retained small-mip fallback with limited localization/readability claims, or invest in a separately justified lower-mip artwork/ownership reference. Neither option is selected. The current masks must not widen merely to improve a score. Runtime validation remains a later authorized gate after an actual complete candidate and policy exist.

Reproduce with `python -B work/sunscreen_native_feasibility_001/verify_and_test.py`. The script writes only this directory; final_verification.json records the independent repeat comparison and whole current014 hash. No complete modified native, TXD, group, ISO, install or upload is present.
