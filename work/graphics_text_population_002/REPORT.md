# Graphics-text population 002: source analysis, no modified game assets

## Findings

The English global texture dictionary contains **66 baked word/number labels**, separate from font-rendered strings.inf. Exact observed transcriptions and source identities are in visual_reviews.json (asset 58). These include combat commands, wrong-button feedback, penalties, lives, victories/failures, rank and score labels. Four font atlases and the controller-glyph texture are recorded separately. Neither string translation nor changing the fonts changes these baked phrases.

loader_en.txd independently contains load_error (512x256) and load_back (256x256, actual Kung Fu Chaos logo plus bar). It is distinct storage from loadfail/load_error_en.png. DE and FR loader error pictures contain their own translated text; three loader TXDs are not identical. No edit or equivalence claim between PNG and TXD was made.

Nine character-name pictures in dojo_deleted_scene_en and nine autographs in multipayoff_en were viewed. Each dictionary is byte-identical to its respective DE and FR counterparts, verified by complete member hashes. Physical identities and route distinctions remain separate. Autographs are preserved source artwork candidates, not an automatic instruction to redraw them.

front_end_common additionally contains two LOCKED FOR E3! pictures, plus in-scene book marks, a visible 危 character and $100,000 reward poster. E3 wording is not proof that the resource is unused. global_common mip0 inspection additionally found RIP on a tombstone, GM on an award, and tiny unresolved clapperboard writing. DFF geometry cannot therefore be dismissed as a non-text population.

## Source-bound denominator

- All 176 root JAM containers were re-read at immutable ISO offsets, header SHA256 matched to prior full-source-hashed survey, and bounded member metadata independently re-parsed. Source revision SHA256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. No new whole-ISO hash was computed.
- 88 TXD + 22 DDS = 110 physical members, 100 distinct full-member hashes. assets.json binds container/member index, offset, size and SHA256. duplicate_assets.json records all six duplicate groups; identical bytes do not merge consumer paths.
- All 88 TXDs structurally parsed: **1,737 native textures**. Xbox format values: 1,655 at 15, 81 at 0, one at 12. These are texture counts, not translation-unit counts. Empty TXD is retained.
- Existing verified platform-5 BC3/DXT5 interpretation decoded 664 single-mip priority textures. 13 additional global_common top mips were decoded only after every length-prefixed mip size and whole-struct boundary matched the BC3 block equation. mip0_analysis.json records that evidence. Lower mips remain visually unreviewed. Unknown format 0 and 12 were not guessed.
- **487 actual texture entries visually screened**, including 13 top-mip-only entries. 190 front_end_common, 197/200 global_common, 73 global_en, nine dojo_en, nine multipayoff_en, and all nine loader DE/EN/FR entries. Three global_common formats remain unresolved. No unviewed item is classified non-text.
- Contact sheets are labeled analysis derivatives with unchanged source decoding, resizing and dark preview compositing. They are not game assets or replacements. No protected-pixel clearance claim comes from thumbnail screening. Individual native-resolution PNGs were also viewed for English load_error/load_back and three embedded-scene candidates.
- Remaining TXD entries outside this visual review: 1,250 physical textures. This includes DE/FR global dictionaries, duplicate name/autograph instances, other characters and all level dictionaries. 22 DDS are header-inventoried but not decoded. The 1,210 DFF population, 15 WMV, audio and demo content are not closed here.
- Full disc direct visual-file metadata has six PNGs, not three: three main loadfail PNGs plus three under cdx demo paths. There is also one demo XMV. Prior three-PNG main-game scope did not cover the whole disc. Disc inventory is listed separately rather than claiming root JAM is all visual content.

## Consumer status and limits

consumer_hints.json contains 72 exact original-XBE name-byte hits for inspected text-bearing textures. For example load_error at file offsets 2936932 and 2972249, load_back at 2936944. These are candidate lookup evidence, not decoded code calls or proof of screen selection/residency. A whole established JAM FES/TXT/DFF byte-name search produced no matching references for this selected name set; absent matches do not exclude runtime-generated or hashed/material consumers. All visual population records retain unresolved consumer status. Actual pixel wording is established; whole-product translation-target closure is not.

No Korean artwork, source write, game build, UI operation, emulator launch, window/input manipulation or process intervention occurred. The prior Korean title PNG remains a concept only. All new outputs are inside this directory.

## Next lowest-cost work

1. Trace XBE references to global label/load_error/load_back lookup calls, then distinguish each HUD consumer family and loader branch. This is needed before adopting replacement scope.
2. Visually review regional global dictionaries and compare same-name decoded-pixel hashes (duplicate_decoded_pixels.json), retaining distinct physical variants. Do not infer actual language solely from filename.
3. Reuse validated BC3 mip framing to screen the remaining level/environment dictionaries; inspect original-sized textures when sheet text is ambiguous. Resolve formats 0/12 and DDS from authoritative format evidence rather than guessing channel layout or swizzle.
4. Resolve rendering/material consumers and lower-mip text, including tombstone/clapperboard/reward art, before any preservation or localization decision. Translation artwork needs explicit source/protected-region plans and unchanged round trips.

## Quick review files

- sheet_058_00.jpg through sheet_058_03.jpg: all 73 English global textures.
- sheet_080_00.jpg: English loading/error/logo; 079 and 081 are DE and FR.
- sheet_034_00.jpg: nine original character names.
- sheet_083_00.jpg: nine original autographs.
- sheet_050_00.jpg through 07: frontend common inventory.
- sheet_053_00.jpg through 07 and sheet_global_common_mip0.jpg: global common.
- assets.json + textures.json + visual_reviews.json: join on asset_index, texture_ordinal for exact source identity and recorded transcription. textures.json initial decode status is retained; visual_reviews.json is the authoritative later visual-review log.

## Consumer follow-up: join to existing dynamic context

priority_xbe_references.json, priority_disassembly.json and hud_table_neighbors.json record new original-XBE evidence. The selected image names do not all follow one consumer family:

- WRONG BUTTON: instruction 0x1D0E5E places hud_wrong_button in the construction descriptor, 0x1D0E77 calls 0x387C0, and the returned object is stored at owner +0x80 (0x1D0E82). This joins the already documented combo HUD constructor: work/analysis/combo_length_unit_001.json identifies the same constructor's global owner 0x38D7B0, last-combo field +0x40, action recorder 0x1D1000, and history renderer. It does not yet establish the branch that displays wrong-button feedback; inspect reads of +0x80 in this owner rather than infer a phrase-to-event join from filenames.
- load_back: descriptor name at 0x1A11C1, object construction call 0x1A11DA -> 0x387C0, result stored at owner +0x34. load_error: descriptor name at 0x1A127A, call 0x1A1293 -> 0x387C0, result stored at owner +0x3C. These are distinct original image objects. Texture lookup inside the shared constructor and language/TXD selection are still to be traced; this is stronger than a name hit, not complete rendering proof.
- KILL, KO, SUPER KILL and SPIN ATTACK are distinct entries in a regularly spaced 40-byte data-table neighborhood. Their texture pointer fields are 0x35D7B4, 0x35D78C, 0x35D714, 0x35D82C. Preceding dwords are respectively 75,107,83,119. These values are preserved as raw evidence, not yet adopted as event enums or character commands. hud_combo at 0x35D7DC is the same pointer location already noted as a data reference in combo_length_unit_001.json. That earlier report expressly did not establish a display consumer from this table.
- GOOD KILL points through another table at 0x2D8320; SUPER KILL also has a pointer at 0x2D8368. Multiple table consumers may exist. No semantic equivalence between KILL, KO, GOOD KILL, SUPER KILL and AMAZING KILL is adopted, and no Korean wording was changed.

These findings give a concrete next trace: table indexing/load sites for the two distinct families, and combo-owner +0x80 reads, then join only proven event meanings to existing training/combat prose. The current exact images and source-level distinctions remain valid while that link is unresolved.
