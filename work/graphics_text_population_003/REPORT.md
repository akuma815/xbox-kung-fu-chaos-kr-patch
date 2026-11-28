# Graphics-text population 003: environment source-pixel survey

## Results worth using

This pass adds 555 actually viewed mip0 texture entries from eleven level dictionaries, with no overlap with the prior 487 reviewed entries. It discovers 25 readable text-bearing entries, four partial-transcription entries and twelve unresolved small-writing candidates. The remaining 514 reviewed thumbnails have no obvious writing at contact-sheet scale; they are not globally excluded as non-text.

Priority original-size images (all under decoded/):

- 089_012_sci_billboard3.png, 256x128: A Shao Ting Film / Lucy Cannon / Chop & Styx / A FILM WITH NO NAME AND NO PLOT / No Script.No Budget.No Problem. A small red III rating emblem is also present. The wording is environmental artwork, not an INF string.
- 100_076_tit_titanic_side.png, 512x256: GIGANTIC. Do not translate the source name as Titanic merely from the level filename.
- 089_042_sci_exit.png, 64x128: EXIT.
- 023_010_din_crate.png, 128x128: FRAGILE / HANDLE WITH CARE. 069_042_kun_multi_plate_02.png is a 512x512 mixed atlas containing those labels, playing cards, camera and other art. Replacement boundaries must protect its other regions.
- 036_010_for_newspaper2.png, 256x256: $1000000, interpreted as $1,000,000. This corrects the previous 002 contact-sheet transcription of $100,000. The original is preserved and analysis_reward_amount_crop_4x.png is a nearest-neighbor enlargement of source box (20,195,250,252), only for counting the six zeros after 1. The earlier report is left unchanged as requested; this is the explicit erratum.
- 109_038_war_clapper.png, 128x128: KFC / ACT #6 / TAKE / 18:10:02 / #14. Small date punctuation is retained as a reading, not executable metadata.
- 066_040_isl_suncream.png, 64x128: SUN CREAM / FACTOR 15.
- 069_036_kun_banners.png, 256x256: dense repeated Chinese glyph banners. Partial readable characters are recorded, but no full text or language normalization has been invented. 085_008_mys_lantern.png reads 山寨, with the second glyph marked probable pending language review.
- Adventure red and blue trigger pictures are distinct on/off source assets: red 命 at ordinals 0/18, blue 大刀 at 2/9. adv_lantern has 危 twice. These state pairs must remain separate; glyph appearance does not prove gameplay function.
- CREW lettering occurs on crew character skins; MP on kun_cop. Multiple camera and badge microtexts remain unresolved.

No Korean artwork or prose was authored here. These observations do not decide whether environmental decorative language should be translated or preserved.

## Exact scope and denominator

level_texture_inventory.json binds all 941 textures in all 26 root .level TXDs, including the empty stadium_deleted_scene dictionary. Each TXD was read from the original ISO at its existing verified member index/offset and freshly checked against the prior full-member SHA256. Source revision remains 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Whole-ISO hashing was not repeated.

863 textures passed established Xbox platform-5 BC3 checks and were decoded at original mip0 dimensions. Every mip's individual size prefix and complete native-struct boundary was checked against block dimensions. The other 78 stay undecoded/unresolved; no ARGB, palette or swizzle guess was used. Lower mips were structurally bounded but not visually reviewed.

Actual viewed dictionaries: adventure, dinosaur, dinosaur_deleted_scene, dojo, forest, island, kungfu, mystic, scifi, titanic and warehouse. Their 555 decoded entries have explicit review records. 308 other decoded level textures and 78 undecoded level textures remain unreviewed, totaling 386 of this 941-entry level population. The earlier pass reviewed 487 distinct textures outside this level subset. Thus 1,042 / 1,737 original TXD entries have had some mip0 visual screening, with **695 still unreviewed**. This is screening coverage, not localization or release completion. DDS, videos, other images and actual screen/state coverage are separate populations.

All contact sheets viewed are recorded in visual_reviews.json. Original-size images were additionally viewed for the billboard, GIGANTIC, banner atlas, mixed crate atlas, clapper, lantern, reward poster, sunscreen, champagne label and representative trigger-state glyphs. An attempted nonexistent sheet_100_04 was not viewed or counted; Titanic has four actual sheets 00..03.

## Consumer and reuse evidence

All 1,210 original root-JAM DFF members were read and their bounded RenderWare chunk trees parsed, without rendering. dff_scan_status.json preserves the denominator. For inspected text names, 106 references were found specifically in STRING chunks inside TEXTURE chunks, reached through clump/geometry/material-list/material structures. dff_texture_refs.json contains source member/index/ISO offset/hash and each chunk path. This is material reference evidence, stronger than a raw byte-name search, but not proof that a particular screen/level branch loads or displays it.

Concrete links:
- sci_billboard3 appears in sci_ent_last_buildings.dff (string data offset 85396), sci_scene.dff (38162 and 952770), and sci_ent_area_3b.dff (52216).
- sci_exit appears in sci_scene.dff at 175378, 257730, 326166 and 456152, and sci_ent_area_2.dff at 9896.
- The selected exact-name DFF reader did not establish a material link for every discovered text atlas, including GIGANTIC and the reward/mixed atlas. These remain unresolved, not unused. Other model/container representations, truncated names, or lookup indirection require further investigation.

text_pixel_reuse.json records six groups of identical decoded mip0 pixels involving inspected text candidates. Examples: sci_exit equals scics_exit; the 128x128 clapper is shared pixel-for-pixel across adventure, its closing/deleted scenes, forest closing/deleted scenes, and warehouse. Crew/camera instances form additional groups. Equal pixels do not establish shared runtime dictionaries or permit dropping physical variants. Unviewed duplicate instances remain explicitly unviewed.

This pass inspected common level resources, not locale-specific TXD alternatives. No new regional-language equivalence is asserted. The English-labelled HUD event tracing is assigned elsewhere and was not repeated.

## Next work

1. Review remaining closing/deleted-scene dictionaries, focusing first on different artwork rather than re-reading pixel-identical clappers/cameras. Keep every physical instance in the inventory.
2. Resolve non-BC3 textures and DDS with confirmed format definitions, then review their actual pixels.
3. Connect DFF materials to TXD load/selection and runtime state. Seek the missing representation for atlases without exact DFF name references.
4. Before modifying art, establish text-region masks, protected pixel boundaries, all mip variants, source round trips, and human decisions about decorative scripts/names. No current screening record is replacement authorization.

All files are new analysis artifacts in this directory. Originals and earlier reports were preserved. No emulator, app window, input, process, game build, source edit or image replacement was used.
