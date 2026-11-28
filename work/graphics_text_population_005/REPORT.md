# Graphics format and population pass 005

## Result and exact denominator

New actual visual review: 82 TXD mip0 textures (81 previously unsupported compression=0, one compression=12) and 132 DDS face mip0 images from all 22 known DDS physical members. All 12 contact sheets were actually viewed. Native-size images additionally viewed: 96:1 sta_bump_norm, 106:9 titds_crew, DDS asset56 posX.

TXD cumulative: 1340 distinct physical instances reviewed of 1737; 397 remain unreviewed, enumerated with source identity in remaining_texture_instances.json. None of these 82 overlap prior 1258. DDS is a separate denominator: 22/22 members, 132/132 face mip0 images visually reviewed. All 276 DDS subresources and all 310 mip levels of the 82 selected TXD entries were decoded/hashed; lower mip pixels were NOT visually reviewed. No proof of whole-product text absence or runtime reachability is implied. Formats 0 and 12 no longer block this enumerated TXD subset.

No original, game asset, prior artifact, or source image was edited. Analysis PNGs are source decodes, not replacements. No installation, UI, emulator, or input actions. No Korean wording authored.

## Primary implementation/specification and finite contracts

Fresh GitHub API lookup resolved current librw master to 18532c2e13efbc1aa43f0b00b4459831f9414de0. Downloaded implementation text is retained, never executed. spec_sources.json records exact URLs and SHA256. Applicable sources:
- https://github.com/aap/librw/blob/18532c2e13efbc1aa43f0b00b4459831f9414de0/src/d3d/xbox.cpp lines 661-692: dimension-derived U/V bit masks and rectangular unswizzle address rule; 766-794: PAL8, BGRA palette and unswizzle; 918-940: compressed versus uncompressed branch and palette distinction.
- https://github.com/aap/librw/blob/18532c2e13efbc1aa43f0b00b4459831f9414de0/src/d3d/rwxbox.h lines 150-154: 0x0C DXT1, 0x0F DXT5.
- https://github.com/aap/librw/blob/18532c2e13efbc1aa43f0b00b4459831f9414de0/src/rwobjects.h lines 283-292: C8888/C888 and PAL8=0x2000, MIPMAP=0x8000 flags.
- https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-file-layout-for-cubic-environment-maps
- https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-header
- https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-pixelformat

No Xbox-specific skill platform chapter exists. These are the decision-relevant Xbox/native storage constraints, not generic platform assumptions. librw is an open-source implementation, not a Microsoft original-game specification. Its CURRENT stream reader uses a totalSize field at +88; THIS GAME demonstrably uses palette-at-88 plus per-mip lengths. The current reader must not be applied verbatim. Format/address/palette semantics are reused only where supported by flags and complete source-byte partition below.

### TXD compression=0: all 81 are PAL8, not generic ARGB

Native STRUCT offsets are payload-relative. +0 platform=5; +72 raster flags; +76 alpha; +78 unknown=0; +80 width; +82 height; +84 depth=8; +85 levels; +86 type; +87 compression=0. All have PAL8 0x2000 and no PAL4. Palette spans +88 through +1111 inclusive, exactly 256 BGRA8888 entries. First mip length uint32LE at +1112, indices at +1116. Each mip is uint32 length followed by width*height one-byte indices, with width/height halved and clamped at one. Every level and every STRUCT end matched exactly for all81; no unexplained tails or gaps.

For each level, the source unswizzle address map is a proven permutation of [0,width*height). Every index byte is consumed exactly once. Reverse permutation reproduces source index bytes exactly. Palette entries map BGRA to RGBA without palette inference or remapping. Palette and all mip byte hashes and absolute-within-member offsets are in format_contracts.json. PNG readback equals decoded RGBA. This proves the reversible index address transform, not an artwork edit/repack or runtime render test.

Correction to prior inventories: `pixel_size` at +88 is NOT a pixel length for these81 entries, but the first palette DWORD. The inherited field is retained for audit only. The `palette_offset`, `mips[].offset/length`, `struct_end_equal`, and decode_status fields supersede it. Old files were not changed.

### TXD compression=12

Exactly one: global_common asset53 ordinal33 fe_bg_swirl, 256x256, one mip. Header identifies DXT1; 32768 bytes exactly equals ceil(256/4)^2*8, begins +92 after mip length at +88, ends exactly at STRUCT end. Pillow BCN1 decodes the complete block stream without swizzle. Alpha range is255..255, so librw's hasAlpha=false opacity handling does not alter these pixels. This is a yellow background swirl, no obvious text in viewed image.

### DDS

16 members use DXT1/DXT5 explicit FourCC and face flags. Six use explicit RGB masks: one 32-bit BGRA normalization cube; five16-bit RGB565 cubes. All have all six cubemap faces. Face order +X,-X,+Y,-Y,+Z,-Z, each face's full mip chain then next face. Block byte sizes or linear mask-based row widths partition every file exactly from offset128 through file end. RGB565 channel expansion uses bit replication; no guessed format/swizzle. Four RGB565 files have seven mips; their 6*sum(mipbytes)+128=65660 exact end also verifies the tiny mip rows. Pixel encoding, dimensions, face/mip boundaries, row stride (RGB), masks, all raw and decoded hashes are in dds_final_contracts.json. Initial dds_contracts.json intentionally preserves the first unsupported-RGB result; dds_rgb_contracts.json supplies the resolution and dds_final_contracts.json is authoritative.

## Actual text and consumer evidence

- sta_bump_norm, asset96 ordinal1: BUMP visibly baked in a 512x512 normal-map-looking texture. Source location stadium.level. This is not automatically player-facing prose. Exact-name structural scan of all1210 known DFFs found no matching material reference; runtime use remains unresolved, not excluded.
- titds_crew, asset106 ordinal9: CREW twice in the original 256x256 costume. Two structural DFF TEXTURE/STRING references at titanic_deleted_scene.level/titds_scene.dff data offsets162820 and216990. Separate physical instance and source palette from earlier similar crew skins. Four camera texture refs recorded; tiny camera labels remain unresolved.
- global_common.group/sky_cubemap.dds asset56: six actual pixels labels +X,-X,+Y,-Y,+Z,-Z. Each face is64x64. Do NOT dismiss as developer-only just from its appearance. global_common/levels.txt explicitly assigns this exact filename in19 Level blocks, including adventure, forest, dojo and closing/deleted-scene routes. sky_config_consumers.json records each exact value and source offset. It is a configuration dependency, not proof of final selected file after load overrides or actual screen display. No runtime path tested.
- Other selected textures and cube faces: no obvious text at contact-sheet scale, not blanket no-text or product exclusions. DDS sky/normal/specular assets remain protected artwork, not ordinary text localization targets by default.

The current normal-map/axis-label result is useful new evidence but cannot authorize text editing. Runtime lookup, dictionary priority, residency, material sampling and eventual display remain to be established. No HUD event reverse engineering was duplicated.

## Reproduction, provenance and handoff

Run decode.py, decode_dds_rgb.py, then finalize.py only in this analysis directory context. They read original ISO/member indices and write only005. Source member SHA256 and native STRUCT SHA256 are asserted before decode. ISO identity remains the previously verified 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; no fresh whole-ISO hash claimed. Existing full physical/member index supplies ISO offsets. DFF reads are member-hash-bound.

Remaining397 TXD entries are all established BC3-format candidates, with many earlier-known duplicate skins/region instances. Their complete identity list is supplied for the next bounded visual pass. Important unread groups include global_de/global_fr73 each, eight character frontend dictionaries7 each, styletest9, stadium6, and small common/character dictionaries. Earlier77 pixel-identical instances remain physically unviewed unless a subsequent exact review says otherwise. Preserve them as separate routes.

A release claim still requires exact consumer reachability, source text scope decisions, tiny text review, lower mip visual/invariance policy, palette sharing/protected regions and unchanged full build round trips. No source language or region instance is merged on appearance alone. No font exclusion, DFF blanket exclusion, video/PNG completion, or title concept-as-game-asset claim.
