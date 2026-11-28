# Closing/deleted-scene graphics-text survey 004

Analysis only. No game files, originals, previous artifacts, text, artwork, UI, or emulator were changed. No Korean copy was authored. All images are original-derived analysis previews, not replacements.

## Exact scope and counts

13 root level TXD dictionaries, 362 physical texture entries selected by closing_scene/deleted_scene container identity from the complete 002 inventory. This is not the whole game pixel population.

- 216 newly visually reviewed mip0 entries, all validated Xbox platform 5 / format 15 BC3. Seventeen contact sheets were actually viewed. Seven selected native-resolution PNGs were also viewed.
- 36 entries already visually reviewed in 003.
- 77 separate physical entries whose decoded RGBA mip0 hash matches an actually reviewed 003 entry. These were NOT newly viewed and are not counted as visual reviews. `identical_to` preserves specific prior IDs. No inference about shared runtime route or lower mip equality.
- 33 unresolved Xbox format 0 entries. Never guessed, decoded, or excluded.
- New review classifications: 6 text, 9 partial text, 9 candidates, 192 no obvious text at contact-sheet scale. The latter is not proof of absence and is not a product-scope exclusion.

Cumulative physical texture mip0 visual reviews: prior 1042 + new 216 = 1258 of the 1737 TXD texture entries enumerated in 002. 479 remain not visually reviewed (including the 77 explicit duplicate evidence entries). This count excludes separate DDS/PNG/video populations and cannot close whole-game graphics coverage. Lower mips were structurally validated but not visually reviewed. Review records inherit source fields from 003; old generic `status` fields are historical enumeration fields, not current decode/review state. `decode_status`, `status_004`, and visual_reviews.json are authoritative for this pass.

## New original-pixel findings

The strongest new text is `kungfu_deleted_scene.level` / `kungfu_deleted_scene.txd`, asset 76 ordinal 21 `kunds_multi_plate_01`, 512x512. Native image: `../graphics_text_population_003/decoded/076_021_kunds_multi_plate_01.png`.

The poster adds review quotes not legible in the prior sci-fi billboard: "Utter Crap" ... Umpire; "2 Fingers Up" ... Gaskel & Herbert (surname spelling provisional); "Fantastic" ... Shao Ting. It also has Lucy Cannon, Chop & Styx, A Shao Ting Film, A FILM WITH NO NAME AND NO PLOT, No Script.No Budget.No Problem, and an 18 rating mark. Fine-print credits remain unresolved. The same texture also contains a slate, decorative imagery, and clothing; those are not separate replaceable surfaces merely because they are separate illustrations. This is additional baked artwork text, not deduplicated into source-language runtime strings.

Other source-specific evidence:
- 70:11 `kuncs_multi_plate_01`: large repeated Chinese pig/snake glyphs; smaller poster/bottle labels unresolved. Original 512x512 PNG viewed.
- 70:10 `kuncs_multi_plate_02`: FRAGILE / HANDLE WITH CARE / CREW plus unresolved camera/badge details. Original 512x512 PNG viewed.
- 24:16 `dincs_turtles` and 24:24 `dincs_turtle_slot`: numeral 4 on shell artwork.
- 32:9 `dojds_clapper`: #14 visible; other slate fields blank/faint in this distinct texture. Do not copy the full slate transcription from another image.
- 32:2 `dojds_toilets`: restroom pictograms and tiny newsprint. Native PNG does not support reliable prose transcription.
- 70:19 / 76:13 birdcage textures contain newspaper clippings, still unresolved at native size. These remain text candidates, not no-text exclusions.
- Four adventure deleted-scene button states carry Chinese glyphs; physical state instances preserved separately.
- Distinct CREW skins and camera marks preserved separately, even if visually similar.

All exact instance IDs, source byte offsets, member indexes/hashes, native struct hashes, format/dimensions, decoded RGBA hashes, PNG paths, and actual inspection granularity are in reviewed_inventory.json and visual_reviews.json. PNG paths resolve against 003, which is unchanged.

## Consumer candidates and variants

All 1210 known DFF members were read from the immutable ISO member index and parsed structurally. 68 matching RenderWare TEXTURE/STRING references were found for this pass's selected text/candidate names. dff_texture_refs.json records DFF member identities/hashes/ISO offsets and exact chunk paths/string offsets. These are static material references, not runtime loading/event proof.

The poster `kunds_multi_plate_01` did not have an exact selected-name DFF reference; its consumer remains unresolved. Absence is not exclusion. By contrast, `kuncs_multi_plate_02` has 28 structural refs, and `dojds_toilets` one. Camera/crew/slate/turtle material candidates also have exact refs. No HUD event reverse engineering was repeated.

These 13 source containers have no EN/DE/FR suffix variants in the selected inventory. This does not establish region equality or prove language independence. The inventory retains every physical member and never merges region routes. Duplicate comparison is decoded mip0 only.

## Provenance and remaining work

Source ISO: original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso, SHA256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 (prior immutable source identity). Member identities inherited from text_population_survey_001.json; all new DFF reads are bound by member SHA256. Existing 003 BC3 decodes were reused and their RGBA hashes verified before sheets were made. This pass does not claim a fresh full ISO rehash.

Remaining: 33 format-0 entries within this subset; fine print/native material presentation; unviewed textures elsewhere (including duplicate instances); lower mips; DDS and video/other formats; runtime dictionary loads and exact material display. DFF geometry cannot globally be excluded. Prior font assets remain separate font work, not excluded from product. Prior title concept is not a game asset. No blanket no-text claims.
