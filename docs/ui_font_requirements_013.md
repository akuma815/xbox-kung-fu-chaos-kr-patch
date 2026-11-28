# Font requirements013: current573 plus separate biographies

Frozen catalog012:573 current drafts,560 proven/conditional font records and13 unresolved. Separate biography scope remains9 profiles/119 logical units. The16 tentative combat/round texts are excluded. No font build, product approval, integration or runtime verification.

## Exact supply result

**SIMPLE needs723 codepoints/690 Hangul** across335 primary records plus119 biography units. Final SIMPLE002 misses **39**. Retaining653 append cells requires **692/675**, a **17-cell shortfall**. Current22 free cells cannot cover the complete scope.

- Deduplicated deficit: prior33 + new110 deficit9 − overlap3 =39.
- Six additional missing characters beyond audit012: 곁둑둣벨싼탕
- Exact missing39: 곁껴꾸꿔납낼닥닫닿둑둣둬뒀딪뗏렉멸밀벨벼삼싼앉얻잊잎좌짱첫쳤층킨탕튜펼확휘흔흡
- The font-planning input is combined_SIMPLE.deduplicated_union; actual missing supply is combined_SIMPLE.actual_unified_SIMPLE002.combined_missing. Both include characters and U+ codepoints.
- No partial glyph supply, fallback, prose shortening, pruning, repack or atlas growth has been chosen.
- ORNATE demand is unchanged and still misses 롱. Its provisional geometry could hold one more cell, but the current candidate does not already contain it.

## Current family demand

- FONT_ORNATE: 219 primary records; 300 codepoints/287 Hangul; actual candidate missing1.
- FONT_NUMBER: 0 primary records; 0 codepoints/0 Hangul; actual candidate missing0.
- FONT_SIMPLE: 335 primary records; 628 codepoints/598 Hangul; actual candidate missing39.
- FONT_SYSTEM: 6 primary records; 90 codepoints/78 Hangul; actual candidate missing0.

## Exact110 consumer proof

The110 joins comprise23 ordinary descriptions,13 battle descriptions,6 championship descriptions,23 DESC_3 variants,23 DESC_4 variants and22 locks. Every source key/pointer and source line is bound in JSON.

Ordinary/BAT getters use3*first+second. The championship getter0x1647F0 uses only its first argument; its second argument is ignored. The source state-vtable writes and virtual+0x40 pointers are verified. The copied mode0 list contains23 normal nodes and4 specialized training nodes; the latter are outside this110.

For normal copied nodes,0x160BF0 return3/4 selects DESC_3/DESC_4 into record+0x2C; other values call the virtual description getter. Other list modes use the independently bounded builder0x156470. Locks enter record+0x30. Getter0x15A950 returns the last node with+0x1C==0: flag+0x0C==0 selects description; a nonzero flag selects the ordinary lock when owner mode0, or a separate general-lock fallback for modes>=2. Miniseries owner mode1 is outside this new110.

The screen virtual+0x24 result reaches0x140B50, which creates keyed style3/context4 text. This connects source pointer selection to FONT_SIMPLE, not just to an enum or an unused key occurrence. Selection, live state and all later writers remain conditional.

## Subtitle geometry and actual metric limits

Style3 is SIMPLE, scale0.8, line spacing1, center/middle, textRGBA(200,200,200,255), shadow(34,34,34,170), with Wonk. Its rectangle is x0..640 and y480*restY ±100. The four selection FES files use restY0.82, giving center(320,393.6) and rectangle[0,293.6,640,493.6]. Its lower edge extends below the canvas; the rectangle is not a visibility guarantee.

All110 current strings have one authored row and no action/newline/prefix controls. There is no automatic wrapping or shrinking. The shared keyed constructor retains resident prose; no fixed copied prose buffer or static row cap is established. One supplied row has nominal height18.4. The separate dark background uses measured width+20 and height+10 padding, not a larger wrap width. Its time-dependent offset and CPU/GPU blending are not simulated.

Actual SIMPLE002 supplies all ordinary glyphs for94 of110 records;16 remain incomplete. Missing rows have null actual widths. The widest complete row measures465.600 nominal units. Complete rows over640: 0. These are metric checks, not a screen-fit or runtime pass.

## Integrity and pending work

All463 previous entries are unchanged; source-only descriptions add exactly110 new current IDs. The catalog helper recreates all573 current draft/review bindings. Biography119 remains exact, separate and unchanged. The13 unresolved short labels remain verbatim without family/control assignment.

ORNATE512×2048 remains provisional: static sourceV/4 preservation does not establish GPU acceptance, deep-atlas visibility or runtime peak memory. Source textures did not exceed1024.

## Reproduce

`python -B workspace/scripts/analyze_ui_font_requirements_013.py --check`

`python -B -m unittest discover -s tests -p test_ui_font_requirements_013.py`

Audit012 is recomputed first. The new consumer helper checks13 additional bounded ranges, inherited source ranges, exact pointer tables and110 draft/review bindings. All438 input files and prior bounded disc slices are rechecked. No fullISO hash is claimed. --write refuses existing reports.

## Limits

- 573 is the frozen current draft catalog, not an integrated or human-approved build.560 records have static/conditional family evidence;13 remain unresolved.119 biography units are separate. Tentative16 combat/round records are excluded.
- All463 previous audit entries remain verbatim. Exactly110 reviewed description/lock records are appended. Prior names002 and five current supersessions remain intact; historical alternatives are not added to demand.
- Description consumers are derived from exact tables and selection/getter/factory chains, not enum spelling. Runtime accepted state, resource residency, last qualifying node, later writers and visibility remain conditional.
- 335 primary SIMPLE records plus biographies need723 codepoints/690 Hangul. Actual SIMPLE002 misses39, the union of prior33 and new9 with3 overlap. Retaining653 cells needs692/675,17 too many. No partial glyph supply is accepted or built.
- Current ORNATE demand is unchanged from audit012 and still misses 롱. The512x2048 capacity is provisional: sourceV/4 static preservation is proven, original textures topped out at1024, runtime GPU/peak budget is unknown.
- All110 descriptions/locks use style3/SIMPLE conditionally, scale0.8, line spacing1 and one authored row. Shared layout has no automatic wrapping/shrink.640x200 is a rectangle, not a verified display safe area.
- Rows lacking actual font records retain null widths. Complete metrics do not verify raster/blend, time-dependent jitter, neighboring controls, overscan, dynamic state or runtime fit. No hypothetical missing-glyph metrics are used.
- The13 unresolved short labels keep unknown family/control interpretation. Font membership diagnostics are not an allocation decision or evidence that source keys are unused.
- No fonts, translations, source files, game resources, ISO, prior reports, UI, emulator or process state changed. Only new source-evidence helper, audit generator, tests and reports are created.
