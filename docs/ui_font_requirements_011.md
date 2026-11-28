# Font requirements011: current426 plus separate biographies

Exact current primary catalog010:426 candidates,413 proven conditional family records,13 unresolved. Separate biographies:9 profiles/119 logical units. No approval, product selection, font build or runtime verification.

## Key result

Combined SIMPLE demand is684 codepoints/651 Hangul across188 primary records and119 biography units. The standalone biography candidate misses **125** unique characters: **25 + 117 − 17 = 125**, with no biography-only deficit. Retaining528 existing appendix cells and adding125 would occupy **653/675**, leaving **22**. This is geometry, not a completed font or layout pass.

## Current primary family demand

- FONT_ORNATE: 219 records; 300 codepoints/287 Hangul; unchanged candidate002 missing144.
  Candidate002 appendix143/252; after this primary-only shortage, free-35, shortfall35.
- FONT_NUMBER: 0 records; 0 codepoints/0 Hangul; unchanged candidate002 missing0.
- FONT_SIMPLE: 188 records; 553 codepoints/529 Hangul; unchanged candidate002 missing270.
  Candidate002 appendix261/675; after this primary-only shortage, free144, shortfall0.
- FONT_SYSTEM: 6 records; 90 codepoints/78 Hangul; unchanged candidate002 missing0.
  Candidate002 appendix78/225; after this primary-only shortage, free147, shortfall0.

## Deduplicated SIMPLE union

- Old134 SIMPLE demand:341 codepoints; new54 instruction/lock demand:485; deduplicated188 primary demand:553.
- Biography demand:485; overlap with primary:354; combined:684.
- Missing from old134 against biography candidate: 갚걸깨꾼끔낚높누떨뛰롱림몽빙빚솟엉줘째춤칠탐통팀휴
- Missing from new54 against biography candidate: 갑같걷걸겁견괴궂깨꼭꾼꿇끄끔냐냥넷녔녕놈높놓뇌누늘닉댄덕던듣떠떡떤떨똑뛰뛸뜩런롱뤄류륭릎릴림릿맥맨멀멈몇몽묘뭉민밖뱅변볼북빈빙빼쁜숨숲숴슷씨앗업열엽옮외욕웰잠점접졌종즈즉짙째쨌쫓창채철쳐추춤칠칼키탔턴튀튕틈팀퍼펜플핀필학협혹효훌휴흐흩
- Shared17 deficits: 걸깨꾼끔높누떨뛰롱림몽빙째춤칠팀휴
- Combined125 missing characters: 갑같갚걷걸겁견괴궂깨꼭꾼꿇끄끔낚냐냥넷녔녕놈높놓뇌누늘닉댄덕던듣떠떡떤떨똑뛰뛸뜩런롱뤄류륭릎릴림릿맥맨멀멈몇몽묘뭉민밖뱅변볼북빈빙빚빼쁜솟숨숲숴슷씨앗업엉열엽옮외욕웰잠점접졌종줘즈즉짙째쨌쫓창채철쳐추춤칠칼키탐탔턴통튀튕틈팀퍼펜플핀필학협혹효훌휴흐흩
- The same combined demand against unchanged SIMPLE002 needs392 additions to261 retained cells, also653/675. Exact current supplies are incomplete; no fallback counts as coverage.
- All119 current biography prose units match their exact draft/review and plan005 rows. Superseded wording is not unioned. Biography controls and instruction action icons are not literal text-font glyphs.

## Existing ORNATE003 comparison

- Its219-record,300-codepoint ORNATE demand is unchanged from audit010. Missing0;287/756 appendix cells used,469 free. All candidate payload hashes and its independent verification report are pinned and rechecked.
- This is a separate existing512×2048 static candidate, not integrated or runtime-approved. SourceV/4 endpoint preservation remains static evidence. Original textures did not exceed1024; GPU acceptance, deep lower-half visibility and actual peak memory are still unknown.

## Unknown and excluded scope

- All13 unresolved records remain verbatim, without a family or interpreted difficulty-prefix assignment. Membership-only comparisons do not allocate them to a font.
- Newly authored37 ordinary/NC instructions, the combo alternative and any future prose are excluded. The22 remaining SIMPLE cells are not a promise that these future inputs fit.
- Instruction001 retains literal newline/action tokens, initial/pause style differences, no-copy pointer ownership, explicit row geometry and missing-glyph layout blockers. Its18-unit hypothetical layout scenario is not used to fabricate this actual glyph supply comparison.

## Reproduce

`python -B workspace/scripts/analyze_ui_font_requirements_011.py --check`

`python -B tests/test_ui_font_requirements_011.py`

The generator recomputes audit010 and instruction001, joins426 exact catalog rows and119 biography units, then checks346 input files plus the prior bounded objects.txt disc slice. No fullISO rehash is claimed. Default/check do not write; --write refuses existing output.

## Limits

- 426 is the exact current primary catalog, not a product selection. There are413 proven conditional consumer records and13 unresolved, plus separate9 biographies/119 logical units. Newly authored37 ordinary/NC instructions and combo alternative remain outside this scope.
- All372 audit010 entries are retained verbatim, including names002 and miniseries002 supersession, token meanings, conditions and unknown later writers. New54 consumers are joined through instruction001. Source action tokens create icons and are not literal font demand.
- Current SIMPLE supplies remain incomplete. Deduplicated combined shortage125 is the union of old25 and new117 with17 overlap, and zero biography shortage. Do not add deficits without taking this intersection.
- 653/675 occupied append cells and22 remaining is a static geometric projection after retaining all528 existing biography candidate cells and adding125 missing glyphs. No pruning, glyph build, UV layout, raster fit, atlas edit, integration, actual text fit or runtime approval is established.
- Biography demand is recomputed from current119 exact prose units and joined reversibly to plan005 rows/styles. Control declarations are not counted as prose glyphs. The layout plan remains a proposal; SCROLLY constraints are not transferred to INSTRUCTION.
- Existing ORNATE003 covers this unchanged219-record ORNATE demand statically, with287/756 cells used and469 free. Its512x2048 GPU acceptance, deep lower-half rendering and actual peak allocation remain unverified; original textures topped out at1024.
- Unresolved13 retain unknown family/control state and are not allocated to any appendix. Membership comparisons are not evidence of the consuming font. No release/full-game or new37 coverage claim.
- No UI, emulator, input, window or process-state manipulation. No fonts, prose, sources, INF, JAM, ISO or prior reports changed. Only new audit011 generator/tests/reports are created.
