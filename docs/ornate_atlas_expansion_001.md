# ORNATE atlas expansion001: static capacity decision

## Finding

**512×2048 is the lowest-change next engineering option, not a compatible or approved build.** It provides756 appended28×36 cells. Pinned demand009 needs244, leaving512 geometrical cells. Compared with the unchanged512×1024 candidate002, the BC3 payload and driver allocation request each grow by524,288 bytes (512KiB). No prose shortening or glyph-size change is needed for that pinned demand.

The54 separately authored miniseries drafts, thirteen unresolved font-family records, future corpus and runtime insertion values are deliberately not folded into this count.318 drafts,305 conditional/static family records and13 unresolved remain the evidence denominator. None is human-approved by this report.

## Actual source and loader

Original English ORNATE is512×512, metric height31,225 ABC records of24 bytes, native format0x0F, one mip, raster format0x500, alpha field1, depth field32 and raster type4. The compressed payload is262,144 bytes, not width×height×4. Native chunk overhead is128 bytes, including the empty12-byte extension. Header field offsets and source bytes are in JSON.

Type4 JAM member →0x1947BC stream setup →dictionary reader0x1F54B0 →standard callback[0x393730]. Device setup0x1F12C9 requests29 standard functions at0x3936C8; selector11 at0x2008A8 calls0x200470, which installs native reader0x207220 at index26. The device descriptor0x344E40 binds system callback0x2006B0. These are inspected setup edges, not observed bootstrap state.

Native reader0x207220 validates platform5 and version, reads72+16 header bytes, widens uint16 width/height into the raster constructor, and follows the nonzero-format branch. It temporarily sets do-not-allocate flag0x80, creates the raster, then calls0x1F2540 with the stored compressed format and mip count.0x1F2540 passes width,height,depth1,mips1,format15 to0x2BAA10. No height1024 clamp occurs on this joined compressed path.

0x2BF100 computes compressed sizing from dimension exponents. Its helper0x2BE9E0 uses BSF, so power-of-two inputs must remain a contract; non-power-of-two dimensions are not a safe alternative. Format15 has property byte8 at0x2C83E7, giving8bits/texel. The proposed exponents9 and11 and single-mip descriptor are representable. This is a static request/descriptor calculation, not hardware acceptance.

The reader locks each mip with flags9, reads its32-bit stored byte count directly into the locked resource, and unlocks. Compressed-format checks skip the uncompressed conversion buffer/transform in the inspected lock/unlock paths. The size must equal the driver allocation: the inspected native copy does not establish a defensive check against an oversized stored payload.

The raster extension holds the allocated resource.0x1FC410 caches it at0x393620;0x1FB270 flushes through0x2B9FA0. At0x2BA05C the driver copies resource+0xC (the dimension/format word) and resource+4 (data address) to the push buffer. No further1024 clamp is visible in this inspected submission path. Actual GPU execution is unobserved.

## Limits versus observed usage

- Native width/height fields are uint16. That is a file-format limit, not a supported texture-size promise.
- Device selector19 returns4096 at0x2008D9. A separate image-to-raster conversion routine0x201DD0 clamps axes to4096. This is target-engine evidence for a4096 design boundary, but this report does not turn it into a proven native BC3/GPU limit. The compressed native path does not call that conversion routine.
- An independent source-ISO scan joins all176 root group/level directory records, then parses all88 named TXDs and1,737 textures. Maximum observed width and height are1024. Eight textures have an axis1024; all are format15, with9 or10 mips. There is no2048 precedent in this declared population.
- Demos, other containers/extensions and unnamed embedded textures are excluded. Observed use is not a hardware maximum.
- No platform-memory total, safe VRAM budget, free contiguous memory or peak-residency budget is invented. No proprietary SDK source or online specification is required for the recorded target-byte facts.

## Options and byte costs

|Option|Appended cells|Free after244|BC3 bytes|Native bytes|BC3 delta vs002|Old U,V|
|---|---:|---:|---:|---:|---:|---|
|512×1024|252|8|524,288|524,416|+0|512/512, 512/1024|
|512×2048|756|512|1,048,576|1,048,704|+524,288|512/512, 512/2048|
|1024×1024|756|512|1,048,576|1,048,704|+524,288|512/1024, 512/1024|
|512×4096|1782|1538|2,097,152|2,097,280|+1,572,864|512/512, 512/4096|

512×2048 appends one1536-row region below the immutable512×512 source.512×1024 is the current geometry only; a244-glyph version has not been built.1024×1024 has the same payload/capacity when using a512×512 right region plus1024×512 lower region, but it requires both U and V scaling and re-striding old BC3 block rows.512×4096 buys substantially more reserve at2MiB payload and approaches the target4096 boundary; it is not justified as the first experiment by the present244-cell demand.

The demand009-only ABC would contain469 records and11,284 bytes at every option, versus368 records/8,860 bytes in candidate002: +101 records/+2,424 logical bytes. It is5,856 bytes larger than the immutable source ABC. Empty atlas cells consume no lookup records. Keep uint16 codepoint identity, sorted explicit records, fallback0,24-byte stride and existing31-pixel metric height.

The game resource accountant0x19E8C0 sums mip width×height for format15 and rounds to4096. All listed one-mip payloads are already4096-aligned, so its isolated ORNATE resource-counter delta is the same as the BC3 delta. This counter is not complete real process memory.

0x2BAA10 requests a20-byte resource object and the computed payload through kernel import ordinal166, with128-byte alignment and upper-address argument0x07FFFFFF. That address argument is not evidence that128MiB is available. Allocation can fail, and actual allocator overhead/page policy and fragmentation are unknown. Neither the native depth value32 nor an offline RGBA preview means a4×RGBA texture is allocated on this compressed path.

With all other assets fixed, moving from the candidate002 texture geometry to512×2048 increases the rounded TXD staging extent by512KiB and its texture payload request by512KiB. The normal type0 loader retains staging until deserialization returns, so those two larger buffers overlap: a conditional1MiB two-buffer increment. This is not the total peak-memory delta or a safe-memory claim. Other staged members, fonts, level textures, caches and simultaneous dictionaries are unmeasured.

## Exact preservation and build contract

For every old endpoint, require newWidth×newU=512×sourceU and newHeight×newV=512×sourceV, both as exact rationals and binary32 products. The script checks900 endpoints per option directly from immutable ABC bytes. For512×2048, U is unchanged and V is sourceV/4, not an incremental candidate rescale and not V×511/2047. Metric/code bytes are to remain untouched.

Old linear-filter support reaches at most column507,row366, safely inside the preserved512×512 source region; top/left clamp boundaries remain unchanged. The static coordinate proof therefore does not cross into appended pixels. Preserve all262,144 source BC3 bytes. A wider option must relocate intact16-byte blocks by block-row, not concatenate the original stream as a full-width prefix. No pixel regeneration, raster resizing or new source-glyph packing is allowed.

For new glyphs retain the current24px Galmuri raster source,28×36 allocation,33px sample height,31px font metric,draw origin(2,5) and advance26 unless a separate reviewed design changes them. The current endpoint-denominator UV convention for new glyphs is still unverified: original H×V preservation does not validate new sampling bounds or gutters. Before any candidate build, independently define/check those normalized texel bounds, clipping, nonempty ink and filter support.

Future construction must derive the complete sorted repertoire deterministically from an explicitly pinned demand, fail on missing mappings/ink/capacity, and never use the thirteen unknown paths or54 pending drafts as proven ORNATE demand. Do not reclaim source pixels/unused-looking cells or shrink wording to avoid an unresolved resource question.

Native edits, if later built, are limited to declared dimensions, payload length and both enclosing native chunk lengths, plus outer TXD length. Preserve platform, format, mip count, filter/address fields, names, extension and other native header bytes. The512-wide option keeps source compressed bytes at their original payload offsets.

JAM type0 must stay sequential in directory order with2,048-byte padding. Recompute logical member sizes, absolute sectors, payload extent and every subsequent member offset. Do not resurrect append-only layout. JSON gives an ORNATE-only source-group simulation for each option; this is not the current UI63/ISO003 layout, and no JAM or ISO was written.

## Next discriminating question

Once runtime work is explicitly permitted and a separately versioned candidate satisfies the static contracts: can the selected-language global dictionary allocate and sample the512×2048 format15 resource, including bottom-half glyphs, throughout the most memory-demanding applicable frontend/level transitions while preserving old Latin/accented glyphs, Korean layout and other resident resources? Capture actual allocation/residency, failure behavior and transitions against the fixed baseline. A title-screen-only pass cannot answer peak-lifetime feasibility.

The current 244 dense-packed additions all fit below row 1024: their last 33-pixel sample ends at row 1013 exclusive. Merely seeing those glyphs cannot prove the added lower half is sampled. A later authorized boundary probe must deliberately place an identified test glyph above row 1023, including near the new bottom edge, or otherwise verify those exact resource rows. That probe is separate from normal corpus placement and has not been built.

If the larger height fails but allocation headroom is adequate, the equal-payload1024×1024 layout discriminates an axis-specific consumer issue. If allocation fails under the same residency, changing aspect ratio does not save memory; reconsider residency/representation only with evidence. Neither choice authorizes prose loss.

## Reproduce and limits

`python -B workspace/scripts/assess_ornate_atlas_expansion_001.py --check` recomputes the report read-only. `--write` is initial publication only and refuses collisions. The script independently parses source headers/mips, verifies the full ISO SHA before/after, rereads demand009 dependencies, hashes every inspected TXD and verifies exact XBE machine bytes. It emits only this Markdown and the JSON, never font/INF/JAM/ISO assets.

24 gap-free bounded instruction ranges, pointer/jump tables, every source TXD texture header, mip extents, option arithmetic and source endpoint proofs are in `work/analysis/ornate_atlas_expansion_001.json`. Bounded decoding is not exhaustive CFG/writer discovery. No UI/emulator/input/window/focus/process operation, live memory inspection, compatibility approval or translation approval occurred.

XBE SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`. Demand009 SHA-256: `c46691e0c187dd1f89f09193d060ce849e24b4becd487d4af189a46c4d3ec5e7`.
