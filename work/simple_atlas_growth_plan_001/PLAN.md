# SIMPLE atlas growth plan001

**Static plan and in-memory dry-run only. No production font was built.**

## Recommended branch

Use512x2048 as the first separately versioned engineering candidate after final scope binding. Keep all653 inherited20x28 allocations and their order. Its64 rows by25 columns give1600 cells. Current audit012 demand needs33 additions,686 total cells,914 spare. The old512x1024 arrangement is11 cells short. Its projected ABC has911 records and21892 bytes; empty cells do not add lookup records.

All878 inherited records, including fallback, retain metric/code bytes. At512x2048 each existing V is divided by2 exactly; every U byte remains unchanged. The original225 records are additionally compared directly with immutable256-high source. New V=oldV*1023/2047 is explicitly rejected. Both rational and binary32 W*U/H*V equality are required.

## Proven static contracts

- Original SIMPLE:512x256, line metric23,225 records. Native Xbox platform5, raster0x500, alpha1, depth32, one mip, kind4, compressed format15. This matches the native BC3 reader branch used by the ORNATE investigation, not ORNATE cell or metric geometry.
- Native reader0x207220 widens uint16 dimensions, creates the compressed resource through0x1F2540/0x2BAA10, and reads stored mip bytes into its allocation. File fields alone do not establish safe maximum dimensions. Require stored payload=W*H exactly: an oversized copy is not safe.
- Driver model0x2BF100 uses BSF dimension exponents through0x2BE9E0. Require power-of-two axes, format15, one mip.512x2048 has exponents9/11 and descriptor0x0B910F29. The modeled payload request is1048576 bytes plus a20-byte resource-object request.
-24 prior bounded native-path ranges and six tables are rechecked against the pinned XBE bytes. A no1024-clamp observation on this joined path is not exhaustive CFG or GPU proof.
- Prior pinned scan:88 named TXDs,1737 textures in176 root containers, maximum observed axis1024. No original2048 precedent. This dry-run rechecks the scan report identity, not the entire ISO population.
- Selector19 returns4096; another image conversion routine clamps to4096. Those are engine facts, not a demonstrated native-compressed/hardware2048 or4096 capability. No theoretical GPU maximum is promoted to compatibility evidence.

## Options

|Dimensions|Cells|Free after686|BC3 bytes|Delta vs002|Preservation operation|
|---|---:|---:|---:|---:|---|
|512x1024|675|-11|524288|+0|Scale U by512/W and V by1024/H exactly|
|512x2048|1600|914|1048576|+524288|Only V /2|
|1024x1024|1575|889|1048576|+524288|Scale U by512/W and V by1024/H exactly|
|512x4096|3425|2739|2097152|+1572864|Scale U by512/W and V by1024/H exactly|

512x2048 keeps the old compressed atlas as a524288-byte contiguous prefix and adds a transparent524288-byte extension. The1024x1024 alternative retains the old image at its origin by relocating each intact2048-byte BC3 block row into a4096-byte stride. It scales inherited U by1/2 and leaves V unchanged. Its preserved left-grid plus right region has1575 cells, not1600. This is an axis-specific fallback with the same memory cost, not a memory-saving option.512x4096 is representable in the static model but costs2MiB and is not justified as the first experiment.

## Planned write contract

1. Pin the final catalog, route audit, biographies, any accepted additional drafts, SIMPLE002 manifest and independent review. Derive sorted new demanded codepoints, preserve inherited slots0..652, append missing codepoints in sorted order. Do not prune retained supply or shorten prose.
2. At512x2048, use x=(slot%25)*20 and y=256+(slot//25)*28. Slots653..674 finish old row26 at y984. Slot675 begins y1012 and crosses old1024; slot700 begins y1040 wholly below it. Last slot1599 is(480,2020), allocation ending2048. Actual sample height remains25, leaving a3-row gutter.
3. Create new extension as transparent BC3 blocks. Existing whole payload remains byte-exact until declared new-cell writers are applied. A cell owns seven80-byte compressed row spans. Source expectation hashes, disjoint writes, exact output bounds and non-target bytes must be checked. Existing blank pixels may change only within those declared new slots; all878 inherited sampling-support RGBA regions must remain exactly equal.
4. ABC edits: dimensions at+8/+12 as needed, both V float fields per inherited record for the tall option, max/count when adding records. Keep24-byte records, metric height23, per-glyph metrics and codepoints, sorted unique table, fallback0. All65536 uint16 lookups must agree with explicit mapping and fallback behavior. Required corpus must never fall back.
5. Native edits: height at+106 (and width+104 only for the wide option), mip0 byte length+112, root chunk length+4, struct chunk length+16. Preserve names, format, platform, mip count, filter/address fields, extension and all other header bytes. Native length isW*H+128. Standalone one-texture TXD root length must agree. This isolated TXD is not a replacement for the73-texture global dictionary.
6. Proposed NEW-record UV generation mirrors the historical per-dimension endpoint profile: x/511,(x+19)/511 and y/2047,(y+24)/2047 for512x2048. This is explicitly separate from inherited V/2. Support is always checked with512*U,2048*V. New letters must be rasterized from the pinned16px Galmuri source and independently checked for cmap coverage, nonempty ink, clipping, decoded binary ink mask, alpha loss and foreign neighbor ink. No actual newly demanded glyph has been rasterized in this plan.

## Dry-run and deep boundary evidence

All four geometries pass878 full sample-support preservations,3512 exact endpoint checks, independent full RGBA decoding versus Pillow, all65536 lookup cases and compressed source-row preservation. The preferred option is then stress-filled in memory with947 copies of a preserved cell under synthetic, non-translation codepoints. This produces1825 synthetic ABC records and6629 disjoint row writers. All947 cells are nonempty with no foreign sampled ink; all878 inherited support regions still match. Both the first crossing cell and cells deep in the new lower half are checked.

The saturated atlas checks slot1599 at(480,2020). A separate literal opaque-white4x4 diagnostic block at(508,2044) proves the static decoder reaches exact texel(511,2047), rather than pretending the natural bottom gutter of a letter proves the final row. Neither copied letters nor this non-letter marker were saved as assets. Runtime proof would require separately authorized probe artifacts and actual sampling of identified bottom-half/deep-end regions.

Mutation tests reject non-power-of-two geometry, exponent overflow, truncated native payload, an oversized stored length, ABC count mismatch, duplicate codes, overlapping/protected writes, wrong expected-source hashes, slot1600 and the old endpoint-ratio mistake.

## Memory and runtime boundary

From SIMPLE002 to512x2048, BC3 payload and modeled driver request increase524288 bytes. The unchanged-other-assets TXD staging extent increases the same amount. If normal staging and deserialized resource coexist, that two-buffer increment is1048576 bytes. It is not total peak memory. The4MiB decoded RGBA image is an offline check, not the compressed texture allocation. The20-byte resource object excludes allocator metadata. Highest-address argument0x07FFFFFF does not prove128MiB is available. Free/contiguous memory, fragmentation, simultaneous dictionaries, ORNATE and other resource lifetimes remain unknown.

When runtime work is permitted, hold an exact baseline and verify selected language/dictionary identity, allocation/upload success, actual dimensions/format/mips, lower-half and near-bottom samples, Latin/accented glyph regression, actual font styles/scales/backgrounds, and the most demanding frontend/level transitions across residency lifetime. A title-only pass or glyphs confined above1024 cannot establish the expanded region. No JAM/ISO integration is authorized by this plan.

## Tentative demand sensitivity

- level_descriptions110: 110 authored entries; 6 further codepoints after current demand; conditional692 cells, 908 free.
- combat_rules_rounds16: 16 authored entries; 4 further codepoints after current demand; conditional690 cells, 910 free.
- Both: 10 further codepoints after current demand; conditional total696 cells, 904 free; projected ABC921 records.

These110 description and16 combat texts remain separate sensitivity inputs. Exact missing sets, including non-Hangul punctuation, are in report.json. Only literal\n tokens are excluded here, after verifying there are no other escapes. No claim is made that these drafts belong to current catalog011, have a proven SIMPLE route, are selected or approved. Final scope must be bound before any production candidate.

## Reproduction

Run python -B work/simple_atlas_growth_plan_001/dry_run.py --check from the project root. It reconstructs all simulated bytes in memory and compares reports exactly. --write is initial publication only and refuses existing outputs. All writes remain in this new directory. Report inputs name the exact files/hashes read; the source/current ISO was not rehashed by this dry-run. No UI, process/window/focus/input operations, existing-file edits or font/JAM/ISO outputs occur.
