# Filter/addressing addendum 001

## Result
All six English native texture headers contain bytes 02 11 00 00 at native offset+4: little-endian filterAddressing=0x00001102. Named parsing of both original and current ISO007-bound TXDs reconfirmed the complete six native records are identical. Filter=2, U=1, V=1; each texture still has one mip. This is LINEAR filtering with WRAP on both axes under the Xbox RenderWare native texture convention.

This supports using bilinear-style downscaled previews for the 38/40-sized rank review rather than treating nearest-neighbor jaggedness as the expected game result. It does not prove the final draw's GPU sampler state, nor make a Pillow bilinear preview pixel-equivalent to Xbox output. Pixel-center conventions, UVs, minification kernel, BC3 decode rounding and alpha/blend handling can still differ. Keep nearest previews as stress diagnostics, not as the sole rendering model or an automatic artwork rejection criterion.

## Exact format basis
The open-source compatibility implementation librw reads a platform u32 followed immediately by filterAddressing u32 in its Xbox native reader, then the name and mask. Its Texture declaration assigns NEAREST=1 and LINEAR=2, with WRAP=1 for addressing. Its accessors select low8 bits for filter, bits8..11 for U and bits12..15 for V. Thus 0x1102 decodes unambiguously as2/1/1 within that format.

- Xbox native read/write layout: https://raw.githubusercontent.com/aap/librw/master/src/d3d/xbox.cpp (lines821-845 and889-899, inspected for this addendum).
- Enum and bit packing: https://raw.githubusercontent.com/aap/librw/master/src/rwobjects.h (lines327-365).

These are primary source for librw's implementation, not the original game's renderer source. They provide an explicit externally corroborated format interpretation, not proof that the game never overrides the stored setting.

## Existing target sprite evidence
Original source XBE slices were rechecked against their saved raw bytes. Prior supplement.json already binds those slices to the selected ISO007 executable.

- Live rank constructor170410 initializes a sprite descriptor. Values3,2,2 at descriptor+24/+28/+2C are copied by sprite factory387C0 to sprite+30/+34/+38. Existing target evidence has not established the semantic names of those fields or their final GPU translation. In particular, a literal2 here must not be renamed LINEAR just because a different API enum uses2.
- The same factory sets other render-related values, including source/destination blend-like values302/303 and an alpha-test-like204 field. None is texture filtering evidence by numeric resemblance alone.
- Live170C90 queues the selected rank or penalty sprite; the saved range does not establish a sampler state call. Results144D90 creates a rank sprite at40x40 with the same factory, but does not close the final sampling-state link.
- Native metadata is therefore the positive linear-filter evidence. The existing creation/queue evidence neither proves a nearest override nor establishes that stored filtering reaches the final draw unchanged.

## Scope and preservation
No graphics, textures, headers, native blocks, builds or runtime state were changed. This follow-up deliberately stops before broad renderer reverse engineering. Existing plan/report/hash files are preserved; filter_addendum_001.json records exact per-native offsets/hashes, reference provenance and prior-file hashes. The earlier unresolved final-renderer limit remains.
