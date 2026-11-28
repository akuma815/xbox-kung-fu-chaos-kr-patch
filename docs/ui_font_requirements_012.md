# Font requirements012: current463 plus separate biographies

Exact frozen catalog011:463 current drafts,450 proven/conditional font records and13 unresolved. Separate biography scope is9 profiles/119 logical units. No product approval, font build, integration or runtime result.

## Actual supply result

Combined SIMPLE demand is **717 codepoints/684 Hangul** across225 primary records and119 biography units. Final unified SIMPLE002 misses **33**. Retaining its653 append cells would require **686/675**, an **11-cell shortfall**. Its22 free cells are not enough for the full current demand.

- New37 instructions miss32; the promoted same-ID revisions miss1 more; overlap0. Existing unchanged primary records and biographies add no missing glyphs.
- Exact missing33: 껴꾸꿔납낼닥닫닿둬뒀딪뗏렉멸밀벼삼앉얻잊잎좌짱첫쳤층킨튜펼확휘흔흡
- Revision-only missing: 첫
- Do not build a partial font, substitute fallback glyphs, prune existing supply, shorten prose, or choose another atlas size from this result. Those are separate implementation/product choices.
- ORNATE003 now misses **롱** from the current 조롱 revisions. Its demand remains300 codepoints, but membership changed. One additional cell would geometrically give288/756 used and468 free; the current candidate has not been expanded.

## Exact current family demand

- FONT_ORNATE: 219 primary records, 300 codepoints/287 Hangul, current candidate missing1.
- FONT_NUMBER: 0 primary records, 0 codepoints/0 Hangul, current candidate missing0.
- FONT_SIMPLE: 225 primary records, 616 codepoints/586 Hangul, current candidate missing33.
- FONT_SYSTEM: 6 primary records, 90 codepoints/78 Hangul, current candidate missing0.

## Supersession and deduplication

The catalog helper rebuilds all463 records from exact current drafts and reviews.421 prior entries remain unchanged;37 are appended; exactly five same-ID wordings are replaced: championship lock reference, power-up title, two training titles, and training combo length. Old wording is excluded from demand while its source consumer proof remains applicable. Names002 and earlier miniseries/instruction supersession are retained.

SIMPLE primary demand is616 codepoints; biography demand is485; overlap is384; union is717. New37 alone needs348 unique text glyphs. Six closing IDs have two consumers but contribute once.

## Instruction metrics and composition

Against actual SIMPLE002 metrics, 5 of37 individual records have all required ordinary glyphs and 32 remain incomplete. Every row containing a missing glyph has a null actual width. No hypothetical18-unit width is assigned.

Consumer002 supplies the initial25/25/24/23 and pause26 styles, exact conditional routes, independent combat/level selection,15-unit block gaps, decimal-only buffer distinction and per-object640×480 box. Its composition path does not perform another assembled fit check. Individual metrics are not a full-screen fit result. Mode3 closing omits combat and number; mode1 NC uses only its level text.

Escaped action tokens use source action icons and remappable controller alternatives, not text-font demand. Ordinary control words are kept as words. Current binding, dynamic icon changes, CPU/GPU filtering/blending, Wonk seed, animations and neighbor collisions remain unknown.

## Candidate and unresolved limits

All final SIMPLE002 and ORNATE003 payload hashes are checked. This audit measures their actual codepoint records; it does not repeat raster/UV support verification or extend earlier runtime claims. ORNATE remains a provisional512×2048 candidate with exact sourceV/4 preservation; original textures did not exceed1024 and actual peak memory/GPU acceptance is unknown.

All13 unresolved labels are preserved verbatim with unknown family/control state. Font-membership comparisons are diagnostic only and not allocated in either capacity. Biography plan005 remains a separate unadopted layout proposal.

## Reproduce

`python -B workspace/scripts/analyze_ui_font_requirements_012.py --check`

`python -B -m unittest discover -s tests -p test_ui_font_requirements_012.py`

The generator recomputes audit011 and consumer002, verifies the frozen current catalog with load_current_003, checks381 input files and bounded source-disc slices, and rehashes inputs after analysis. No full ISO hash or game execution is claimed. --write refuses either existing report.

## Limits

- 463 is the current draft catalog, not an approved product or integrated font scope.450 records have static/conditional font evidence;13 remain unresolved. Separate biographies remain119 units across9 profiles.
- 421 prior records are byte-for-byte identical as audit entries. Five same-ID current texts replace prior wording using unchanged source keys, routes and control meaning. Superseded strings are not unioned. Historical ISO flags inside inherited entries are lineage; current catalog selection accounting is authoritative.
- All37 new instruction records join consumer002 through43 pointer rows; six shared closing IDs count once in demand. Physical control words are ordinary prose; escaped action tokens are icons and do not consume these text-font glyphs.
- Current combined SIMPLE misses33 actual codepoints: new37 missing32 plus promoted same-ID revision missing1, with zero overlap. Retaining653 cells requires686/675,11 too many. Do not silently omit missing glyphs, repack, prune, shorten prose or claim partial coverage.
- ORNATE003 misses 롱 from the current 조롱 revisions. One cell fits its provisional atlas geometry, but the existing candidate does not already contain it and no build occurred.
- Biography prose and119 row joins are recomputed through audit011. Biography reflow remains unadopted; its SCROLLY constraints are not transferred to instruction blocks.
- Actual metric rows with missing glyphs have null widths; no18-unit hypothetical substitution is used. Complete individual rows do not prove combined-block, screen, neighbor, controller, blending, Wonk or runtime fit.
- ORNATE512x2048 sourceV/4 static evidence remains provisional: original textures topped out at1024; GPU acceptance, deep atlas visibility and runtime peak allocation remain unknown.
- Unresolved13 remain verbatim without font or control-state assignment. Membership-only comparisons do not allocate their characters to a font.
- Only new generator, tests and reports are written. No UI, emulator, process-state, font, translation, source, game resource, ISO or prior report changed.
