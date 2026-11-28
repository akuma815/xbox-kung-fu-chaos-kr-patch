# Remaining TXD source-pixel survey 006

## Finite result

Input: exactly397 physical TXD texture entries not directly visually reviewed after005. All are Xbox platform5 BC3/format15. Original member and native STRUCT hashes were asserted, every mip length validated and each STRUCT end exactly matched. New PNGs are lossless original decodes, not game replacements.

- Newly actually viewed:259 mip0 entries on13 contact sheets.
-137 additional physical entries match dimensions and exact RGBA mip0 SHA256 of previously actually viewed entries.
-1 matches a newly actually viewed006 entry.
-Those138 were NOT directly viewed. Their source instances and explicit reviewed target IDs remain separate in pixel_equivalence_not_directly_viewed.json. Every target ID was checked against the actual cumulative review set.

Cumulative exact identities:1599 directly viewed +138 exact mip0-equivalence entries =1737 enumerated TXD texture instances. No enumerated TXD mip0 instance lacks either form of pixel evidence. This does NOT mean1737 directly viewed, whole-game localization complete, all small text transcribed, all mips reviewed, or all consumer routes established. DDS22/132-face coverage belongs to005 and is not added to the TXD denominator.

## New original words and scene evidence

The most useful new independent scene graphic is island_common.group / its TXD, asset67 ordinal0 isl_theend, original256x128, reading THE END. Native PNG viewed: decoded/067_000_isl_theend.png. Exact name occurs in immutable default.xbe at file offset3127260 (0x2FB7DC). No matching material TEXTURE/STRING name among1210 structurally scanned DFF members. This is an executable lookup candidate, not proof of its event/selection/display. Keep separate from global HUD hud_the_end and runtime strings.

stadium asset96 contains:
- ordinal0 sta_test: Black / White
- ordinal3 sta_bump: BUMP
- ordinal4 sta_bump_reflect: BUMP / REFLECT
- ordinal5 sta_flippy:1 /2 /3 /4 in four panels
- ordinal6 sta_batman: Batman emblem, protected non-prose artwork

These diagnostic-looking graphics remain in the physical population. No exact selected-name DFF references were found; no inference of unreachable or excluded content. Their render-state consumers remain a finite unresolved question. The prior005 sta_bump_norm is a separate texture.

Character/clothing/weapon skins add tiny glyph-like marks, including the Chop alternate weapon, ninja clan weapons, school/costume badges and medallions. Sixteen entries are explicitly marked microtext_or_glyph_candidate, not no-text. Original512x512 Chop alternate texture was additionally viewed; the blade and decorative marks are still not reliably transcribed. Symbols/brand-like marks are not authorization to edit them.

## Locale variants

125 distinct DE/FR mip0 images actually viewed and transcribed. Remaining locale entries that match reviewed pixels are recorded as equivalence, including shared artwork/font assets. locale_instance_joins.json joins73 texture names across EN/DE/FR by physical asset and ordinal; this is a name/instance join, not event proof or semantic equivalence.

Examples of meaningful original differences:
- hud_kill: German SIEG; French TUER.
- hud_super_kill: German SUPER SIEG!!!; French SUPER COUP!!!.
- hud_good: GUTER SIEG / JOLI COUP !.
- hud_amazing: TOLLER SIEG / SUPER MORTEL !!!.
- French fe_actionbuttons uses G/D shoulder labels where language variants differ.
- hud_last_combo: LETZTE KOMBI / DERNIER COMBINÉ. Both64x32 native PNGs inspected.

Do not infer Korean combat terminology from these key names or replace KILL and SUPER KILL as one event. The separate HUD event worker owns the runtime selection analysis. Transcriptions in visual_reviews.json preserve original wording, including unusual source grammar. Line wrapping, superscript ordinal layout and typographic spacing are normalized in plain text; the PNG is authoritative. No Korean prose authored. Small accents or punctuation can be reviewed against the source PNG before use as a final localization reference.

## Artifacts and reproducibility

- prepare.py: immutable ISO read, validated existing BC3 decoder contract, PNG output, exact pixel-equivalence analysis and contact sheets.
- inventory.json: initial397-instance selection and source identity (initial pending states retained as audit).
- reviewed_inventory.json: authoritative final states and complete mip bounds/hash records.
- visual_reviews.json:259 actual inspection records, source-bound original text or uncertainty, exact original PNG and sheet.
- pixel_equivalence_not_directly_viewed.json:138 physical instances and their actual-reviewed match IDs.
- locale_instance_joins.json:73 locale name groups with physical source STRUCT hashes.
- dff_texture_refs.json and consumer_hints.json: selected-scene static consumer evidence; no selected structural DFF hits, one XBE lookup candidate.
- coverage.json: asserted finite counts; all1737 identities partitioned exactly.

Source identity and BC3 contract are unchanged from002/003/005. Every source member SHA256/native STRUCT SHA256 is checked before reading pixel bounds. Mip0 equality does not imply encoded-byte equality, lower-mip equality, palette equality, shared load route, state equivalence, or region-equivalence. Each physical entry is retained with container, member index, ISO offset, size and hashes.

Only006 was written. No originals or previous artifacts changed; no UI/emulator/input, image replacement, Korean drafting or game modification.

## Remaining completion questions

1. Trace isl_theend lookup to event/screen consumer and actual selected texture. File-only evidence stops at the exact XBE string.
2. Complete independent HUD event/table/selection context; this pass supplies actual DE/FR pixel wording without duplicating reverse engineering.
3. Establish real consumption and scope decisions for diagnostic-looking stadium/sky assets. No blanket exclusions.
4. Resolve tiny costume/weapon/poster/newspaper text and protected artwork boundaries. Contact-sheet screening cannot certify absence.
5. Lower mip visual/invariance policy, real sampling/LOD, sharing and selected variants remain untested. DFF geometry stays in scope.
6. Finite TXD mip0 pixel accounting does not close video/PNG/other storage, runtime composition, fonts, translation/edit/repack/round-trip testing or whole-game release readiness.
