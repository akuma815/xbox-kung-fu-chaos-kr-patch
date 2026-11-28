# Film banner native plan 001

## Result

All five English film cues are BC3/DXT5 alpha textures, with one mip, a 92-byte native header, row-major 4x4 blocks and 16 bytes per block. The black appearance in a viewer is not an opaque black background. Every target has zero-alpha exterior, fully opaque text interiors and intermediate alpha edges. Full alpha histograms and native color statistics are in source_and_noop.json. No artwork, modified texture, TXD, JAM or ISO was produced.

Fixed drafting scope remains the five texts in graphics_wording_worklist_007.json. No wording was changed or independently translated. These are technical layout proposals, not human artwork approval.

## Exact edit/protection proposal

All rectangles are half-open [left, top, right, bottom], snapped outward to whole native BC3 blocks from the complete nonzero-alpha bounding box. Coordinates at right/bottom are excluded.

| Texture | Canvas | Visible alpha bounds | Proposed editable rectangle | Editable / protected blocks |
| --- | --- | --- | --- | --- |
| hud_lights | 256x64 | 35,8,227,62 | 32,8,228,64 | 686 / 338 |
| hud_camera | 256x64 | 14,3,243,57 | 12,0,244,60 | 870 / 154 |
| hud_action | 256x64 | 24,7,232,62 | 24,4,232,64 | 780 / 244 |
| hud_cut | 128x64 | 13,5,120,60 | 12,4,120,60 | 378 / 134 |
| hud_that_a_wrap | 512x64 | 55,4,460,60 | 52,4,460,60 | 1428 / 620 |

Exact integer block lists are recorded per English asset. Block address is payload + 16*((y//4)*(width//4)+x//4). Only entire blocks inside the envelope may be replaced. Every other native block, including RGB hidden under zero alpha, remains byte-identical. Protect all 92 header bytes, RW chunks/extensions, sibling textures, JAM names/records/members/padding, dimensions, mip count, and texture identities.

A proposed clean reference is transparent RGBA zero inside each envelope and the exact original outside. This is a deterministic proposal, not a generated/adopted background asset. Source visual classification inherited from the reviewed originals reports text-only visible content. No permission to enlarge these envelopes follows from unused transparent canvas. Glyph diagnostics must fail on alpha spill before any restoration. Native output must also check protected decoded RGBA and exact expected block writes. Original colors are warm colored pixels, not a white mask: replacing all visible RGB with white would alter the source visual language. No shared indexed palette exists; color endpoints are local RGB565 pairs per BC3 block.

## Source and current dictionary proof

The source archive was re-read directly at the original ISO's surveyed container location and byte-compared with extracted/disc, then its JAM member table was parsed by name. TXD chunks and named natives were parsed and checked against frozen inventory hashes. Full original ISO rehash is not claimed.

The entire known same-name inventory contains 15 natives: these five names each in global_de, global_en and global_fr. All 15 native/TXD/JAM unchanged round trips pass. Independent standards BC3 decoding agrees with Pillow within one integer channel value and Pillow exactly reproduces the frozen PNG pixels. This is retained compressed-block reinsertion, not a claim that lossy decode/re-encode returns original bytes.

Current source is work/locked_label_native_codec_001/font_candidate_001/global_en.group (SHA256 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8) and its global_en.txd (SHA256 d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9). Current JAM name resolution locates member 0, global_en.txd, offset4096, size3607720. Every named film native in this expanded dictionary is still byte-identical to its original. Current in-memory native/TXD/JAM no-ops also pass exactly. These offsets were parsed in current files; they were not copied blindly from original offsets.

Current payload offsets (TXD / JAM): lights119568/123664, camera818192/822288, action457360/461456, cut1287568/1291664, wrap379024/383120. Future tools must reparse names and assert hashes, not blindly trust these numbers. ISO007 identity and embedded current-resource binding are the parent's separate verification; this report does not establish them.

## Connected static consumer and sharing

The frozen source executable SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635 was verified. Saved earlier consumer raw slices were reread byte-for-byte. New exact raw disassembly slices are in additional_consumer_evidence.json.

- Table0x2D8030 has27 16-byte records. These five are enums0..4. Record width/height are respectively256x64,256x64,256x64,128x64,512x64, matching native canvases. Animation pointers:0x2D6CE0,0x2D6E18,0x2D6F50,0x2D7244,0x2D7244. CUT and WRAP share animation program, but remain separate events and images.
- Loader0x16C700 iterates all27 names, resolves resident texture dictionary entries via0x1EFEB0/callback0x19E7F0, uses dictionary base0x393670, retains texture/material handles at owner+D4/+140. This is lookup of already resident objects, not proof of locale container loading. Same names in the three locale dictionaries make actual residency/selection important; no German/French replacements are authorized by this five-English scope.
- Dispatcher0x16B699..0x16BCC4 selects countdown enums0,1,2 on distinct crossing branches0x16B7BB/0x16B7E9/0x16B813. CUT and WRAP have outcome branches; exact scene identities and normal-play coverage remain open. Do not equate ACTION with Attack or WRAP with completion of every game mode.
-0x16CB70 creates the event object and loads animation pointer from table+12.0x16D050 reads dimensions from table+4/+8 and changes scale/position with time.0x16D1D0 processes timed28-byte records. Therefore native canvas dimensions must remain fixed even when Korean word widths differ.
- New slice0x16CCA0..0x16CE5A joins event to actual sprite queue: dimensions+20/+24 and position+14 are copied to sprite geometry, enum indexes both retained-handle arrays, vtable+10/+14 bind those handles, and sprite pointers are queued at manager0x38DA10. An initial game-mode/flag guard can suppress this draw path. This establishes static selection-to-queued-consumer, not observed GPU output.
- Three banner sprites are built by0x16C7EC..0x16C8D4 using factory0x387C0. Descriptor contains0x302 and0x303 at source+0x18/+0x1C, copied into sprite+0x20/+0x24 by the saved factory code. These values are consistent with source-alpha/one-minus-source-alpha conventions, but the final rendering-state translation was not traced; do not certify the runtime blend equation from numeric resemblance. The descriptor also includes0xFFFFFFFF at source+0x40, passed into sprite extension initialization.0x16D050 computes an alpha-high-byte/white-RGB value at event+28 on one branch. This new queue path does not visibly copy event+28, so it is not evidence that this computed tint actually controls these queued sprites. Final tint/color modulation remains unresolved.

## Remaining finite gates

1. Bind these original executable slices to the selected patched executable, plus verify current TXD/JAM really embedded in chosen ISO007.
2. Before edited-native acceptance, review source-style glyph/artwork fit and clean background, then verify alpha-aware encoding for each exact envelope, exact expected block writes, protected bytes and RGBA, current container no-op baseline and final-write checks. Existing locked-label codec has hard-coded geometry/identity and must not be used unmodified as a generic banner encoder.
3. When user permits runtime interruption, cross the actual English resource load, observe countdown0/1/2 and distinct CUT/WRAP routes, confirm texture residency/handle identity, animated sizing, blend/tint, readability against gameplay and transition lifetime. Include512-wide wrap and128-wide CUT as size boundaries. No runtime action was taken here.

The work is a bounded static preparation plan, not build selection, runtime pass, final artwork, translation approval or release eligibility.
