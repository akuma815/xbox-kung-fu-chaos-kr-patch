# LOCKED native replacement preparation 001

## Result and scope

The source has a precise same-size replacement slot, and unchanged retained-native reinsertion passes byte-for-byte for the English, German and French fe_locked textures, their complete TXDs, and complete JAM archives. English is the only proposed edit target. No artwork, modified native asset, game build, upload, runtime execution, screen capture or input was produced.

An isolated development pixel edit is NOT technically ready to encode yet. The existing loading-logo codec is explicitly opaque; this label requires transparent, antialiased alpha. The next engineering step is an alpha-aware BC3 encoding/protected-block verifier and controlled codec tests, before receiving artwork. This is a small missing conversion gate, not a reason to expand scope to all HUD assets. The existing reviewed wording stays LOCKED → 잠김. Conditional wording review is neither human art approval nor runtime approval.

## Fixed native source

English source: original ISO → global_en.group at ISO 230103040, size 2115584 → member index 0 global_en.txd at archive 4096, size 1772712 → texture ordinal 43 fe_locked. Native struct starts at TXD 884148, length 4188. Header is 92 bytes, pixel payload starts TXD 884240 / archive 888336 / ISO 230991376, length 4096.

The source archive SHA-256 is eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8. TXD SHA-256 is 07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194. Struct SHA-256 is c309221731383f96ea357e96c7d1f8407b4fef42cbe1dc4be76546014d5f8afd. Payload SHA-256 is 294cc4ad60b8fbf56cfd1021f069306da5d107a50901a27d439a7a68108da340.

Xbox native platform=5, raster format=1280, alpha flag=1, unknown=0, width=128, height=32, depth=32, mip count=1, type=4, Xbox format=15. Source payload decodes as BC3/DXT5, 32×8 row-major blocks of 4×4 texels and 16 bytes per block. No additional mip or palette payload is present. Native metadata and all RenderWare wrappers, archive directory, alignment, padding and other members must remain original.

The exact decoded source PNG work/graphics_text_population_002/decoded/058_043_fe_locked.png was viewed with view_image. It shows white/gray LOCKED lettering with edge shading on transparency, no separate icon or decorative panel. Nonzero-alpha bounds are [15,4,113,28), alpha spans 0..255. Pillow and texture2ddecoder independently decode identical RGBA bytes on all three source variants. This confirms the source interpretation, not renderer blending semantics or a modified encoder.

## Editable versus protected proposal

The proposed English-only editable envelope is [12,4,116,28), the source alpha extent rounded outward to complete BC3 blocks. This is 156 blocks: columns 3..28 and rows 1..6 inclusive. The other 100 native blocks and their decoded RGBA pixels remain exact source. Full block lists are in source_and_noop.json. All bytes outside these blocks remain protected, including the 92-byte native header, texture names, filter/address fields, sibling textures and archive padding.

This envelope is a technical proposal, not adopted artwork layout. Korean lettering must fit it; widening requires an explicit revised policy. A transparent text-free reference inside the envelope is plausible because the observed label has no non-text ornament; it has not been adopted or generated here. Before editing, freeze that reference and mask identity and verify protected pixels against source. Preserve source pixels outside the envelope rather than clearing the entire image. Do not flatten transparency against black or bake MULTI_CHAR's 0.65 multiplier into pixels.

## Variants, selection and links

The existing complete texture inventory has exactly three exact-name fe_locked entries: global_de, global_en and global_fr. All three native and decoded identities differ. The English compressed payload has no additional identical-payload match in that inventory. This is not proof against aliases, resource-generated names or unknown consumers. The language copies are not selected/unselected artwork variants: no separate selected or dimmed English texture was established.

The prior bounded consumer evidence was freshly replayed with check_context.py. Factory construction at 13C3F0..13CA32 requests fe_locked at 128×32 only for owner+88 usage 1 (SINGLE_CHAR) or 2 (MULTI_CHAR), storing the sprite at owner+DC. Draw branches in 13CA40 require owner+80==1 and selected-object +18E OR +194 nonzero through predicate 13B7F0. Literal lock/altlock parser paths feed these bytes. MULTI_CHAR draws through 15D1F0 with alpha multiplier 0.65, temporarily scaling/restoring existing color; the other branch calls virtual slot +8, mapped to 38A70. Base sprite RGB tint, effective alpha across all callers, final blend state and background contrast are not established here.

Name lookup 19E820 walks a resident dictionary and resolves handles using base 393670. The actual global_en dictionary load, active-language selection, ownership/lifetime through menu transitions, final GPU upload and reuse by every cursor instance remain unjoined. Concrete screen resources, selected-item lock/altlock arguments, owner+80 meaning and progression producers remain unresolved. Same slot/size/format is necessary but does not waive these link gaps. No all-consumer or normal-play claim is made.

## Exact no-op performed and its limit

Run from project root:

python work/locked_label_native_plan_001/verify_source_and_noop.py

The read-only verifier reads each whole archive range directly from the original ISO, checks its survey header identity and exact equality with the extracted archive, reparses the JAM member table and TXD native chunks, verifies fixed member/struct/payload identities, decodes and compares the existing PNG and independent decoder, then reassembles header + retained 16-byte compressed blocks, splices the unchanged native into TXD and TXD into archive in memory. All bytes, lengths and parsed TXD metadata match source for 3 native structs, 3 full TXDs and 3 full archives. No binary output is written. The full ISO hash is inherited, not freshly recomputed; exact target archive bytes were read and verified.

This proves the proposed native-preserving unchanged reinsertion path. It deliberately does NOT claim decode → lossy BC3 encode produces original bytes, or certify a general-purpose encoder. Future unchanged artwork input must take a hash/equality-checked native-retention path and produce zero Expected Writes. It must not unnecessarily recompress source blocks.

## Next conversion gate and planned modified verification

1. Implement an alpha-aware encoder in this isolated development area, retaining the same native format and exact dimensions. Do not reuse opaque_bc3_v1 unchanged. Pin implementation/tool identities. Exercise all-transparent, all-opaque, alpha ramps, antialiased edge fixtures and mixed-color/alpha blocks; compare independent decoders and rerun determinism. Reject invalid dimensions, formats, sizes and stale source hashes. Source no-op must remain exactly native-preserving.
2. Freeze the mask and text-free reference, then obtain/review artwork for unchanged 잠김 only. Keep a transparent 128×32 native canvas and inspect actual-size readability. Do not invent a larger replacement or change sprite dimensions.
3. Before applying changes, compute Expected Writes for changed allowed 16-byte blocks against immutable source hashes. Reject overlapping writers, protected-block edits, metadata changes, length changes and unknown input. Splice only validated blocks into the original payload; retain all other bytes. Independently decode final native output and require protected RGBA identity. Final diff must equal the registered writes. Verify complete TXD and archive metadata/member/padding identity outside those writes. Add controlled negative tests that deliberately alter protected blocks, headers, sibling bytes, payload size and source hash and require rejection.
4. Review source, transparent artwork and native-decoded result at actual 128×32 size, including the 0.65 alpha presentation against real backgrounds once they are known. Technical encoding is not visual approval.
5. Before runtime/product selection, join concrete cursor resources and selected objects, actual English dictionary load/residency, transitions and GPU consumption. Obtain runtime observation only when the user's non-interference constraints permit it. Exercise single/multi lock states and representative unchanged neighbors against the exact future artifact. Original ISO and builds005/006 remain untouched.

## Files

source_and_noop.json contains full paths, hashes, native values, variant identities, alpha histograms, mask proposal, roundtrip results, source profile provenance and tool versions. verify_source_and_noop.py defaults to read-only comparison against that report; --write-report refuses an existing report. No production catalog or adopted translation input was changed.
