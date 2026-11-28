# Credits source context 001

Source-only context; no Korean prose, source/game edits, canonical updates, runtime or release claims.

## Population and actual consumer

specialcredits.fes SCROLLY textfile=credits.inf -> attribute handler 0x152880 -> loader 0x153080 -> line parser 0x152E80 -> leading markup 0x138600 -> per-row text factory 0x1380E0. Evidence instruction bytes were checked directly against the fixed original XBE; see context.json.

Unlike biographies, credits uses default left/right margins 100/50 (490-wide), no added line spacing, automatic scrolling and seven style templates. f0 selects ORNATE for the title; f2 selects SIMPLE for other rows. T0 and T4 are declared but not restored by source. The T5 definition has one trailing space, which emits a real spacer row. The final {t1} emits no row. Preserve both distinctions.

Only one brace block at physical row start is interpreted. T saves and t restores; style persists. CR is discarded and LF closes a row. No soft wrap. Source BOM is skipped by loader, not validated. Record capacity is 512 with 79 UTF-16 payload units plus terminator. The game does not check these bounds. Preserve all controls, whitespace, row order and hard breaks.

## Static layout and timing

- EN: 373 physical rows, 366 emitted slots, 278 nonblank body rows, 59 maximum payload units, extent 7324.000, max scroll 6844.000, max summed metric width 456.000; missing-glyph rows [], width-overflow rows [].
- FR: 390 physical rows, 383 emitted slots, 294 nonblank body rows, 63 maximum payload units, extent 7648.000, max scroll 7168.000, max summed metric width 483.200; missing-glyph rows [], width-overflow rows [].
- DE: 386 physical rows, 379 emitted slots, 290 nonblank body rows, 60 maximum payload units, extent 7576.000, max scroll 7096.000, max summed metric width 494.000; missing-glyph rows [], width-overflow rows [161].

FES textfile precedes scrollpos=-380 and timeout=185. Initialization derives speed from computed max scroll / (185 * timing constant). Update clamps to minimum zero, so -380 is not a proven lasting introductory offset. Countdown separately requests return after 185 seconds. Target row-count/scale edits change speed and timing; runtime visibility/end reachability remains unverified.

## Editorial boundaries

Headings and explicit role/instrument annotations can be translated after review. People, organizations, affiliations, cast character names, title and locations are protected here. Role parentheses are distinguished from company parentheses such as (Volt), (Aditi), (Weird Music), and from character casting parentheses. Every legal/copyright/music licensing row is protected verbatim. The original authorship must not be replaced by fan patch authorship. Mixed prose retains named parties; do not mistake all t2 rows for names or all parentheses for roles.

{'layout_only': 95, 'protected_title_name_pending_title_scope': 1, 'translatable_heading': 39, 'protected_proper_name_or_location': 178, 'protected_legal_attribution': 19, 'mixed_name_and_role': 38, 'mixed_prose_and_proper_names': 2, 'mixed_platform_attribution': 1}

45 contiguous nonblank context groups are supplied; these are not 45 approved translation entries. Legal blocks retain wrapped row boundaries; associated headings and names remain together in reader context.

## Cross-language discrepancies

- FR/DE add ten localized voice-actor rows with a heading and blank; these do not imply Korean voice actors exist.
- EN Peter G. Kim (Volt) is absent in FR and DE. Do not remove from EN.
- Jason Evans moves after Laura Kippax in FR/DE. Preserve EN order.
- FR localized voice credits spell Captin Won Ton and Candi, while the English cast has Captain Won Ton and Candi Roll. Preserve source spelling as evidence, do not silently normalize.
- EN Music Mastered by Mike Brown at Lansdowne. followed by Mastering, London, United Kingdom. has ambiguous punctuation/line continuation. FR/DE are contextual evidence, not authority to repair EN.
- French expands RenderWare attribution to two rows; legal wording and wrapping differ in each language. Preserve full original EN legal attribution.

## Deliverables and checks

- source_reader.txt: complete EN/FR/DE readable rows and EN context groups.
- context.json: exact offsets/raw bytes, controls, styles, classification, full comparisons, FES chain, metrics, protected hashes and bounded XBE instruction evidence.
- credits_en/fr/de.source.bin: byte-exact preservation copies, local research only.
- en_fr_complete.diff.txt / en_de_complete.diff.txt: complete comparison, no truncation.
- build_context.py --verify: deterministic reproduction from originals; no writes in verify mode.
- Independent verification report is under independent/.

All generated output is confined to work/credits_context_001. Source bytes and prior evidence are rechecked. No personal saves read.
