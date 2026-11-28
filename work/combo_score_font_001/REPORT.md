# Combo / score / kill font candidates 001

## Result
Six exact authored phrases rendered in Galmuri11 Bold and GamjaFlower, 12 transparent PNG candidates total. Source KO is fully retained and counts as zero newly translated assets. These are unadopted artwork candidates, not BC3-encoded replacements, human-approved artwork, native patches or runtime evidence. All writes are confined to this directory.

Seven originals were individually opened before drawing. Red LAST COMBO remains red and two-line; gold errors remain gold and two-line; PTS/KILL are cream; SUPER KILL is gold. Each has a 1px black outline. Gradient colors are explicit candidate styling based on those observed categories, not an exact source palette reconstruction. No separate ornament was seen or redrawn.

## Fixed text and layout
- 최근 콤보 becomes layout `최근\n콤보` only.
- 너무 느려! becomes `너무\n느려!` only.
- 버튼 실수! becomes `버튼\n실수!` only.
- 점, 킬, 슈퍼 킬!!! remain single-line, unchanged.

Raw text, UTF-8 hashes, layout newlines, source pins and reviewed authored-input pins are recorded in verification.json. Only existing spaces are replaced by layout linebreaks. No punctuation, phrase, proportional width, source spacing or numeric token is rewritten.

## Fixed profiles and explicit fit limits
Galmuri uses 11px for the 64×32 heading and 24px elsewhere, no supersampling. Gamja uses 16px for the heading and 32px elsewhere, 4× rasterization with BOX reduction. Those sizes are explicit proposals, never automatic fit-down searches. Neither font is condensed. Both use 1px outline, no extra fill stroke, no offset shadow. Multiline fill gap is 2px.

All Galmuri entries fit with at least one transparent pixel on every side. Three Gamja entries fail that conservative margin target: heading, KILL and SUPER KILL each have 31px effects in a 32px canvas. Their initial failures are preserved as `*_unplaced_fit_failure.png`; an explicit alternative places exactly the same 31px effects inside the unchanged source-snapped mask, with 0/1px vertical margin. No glyph shrink or clipped ink is used. This tight edge remains a review/native-encoding risk. Both error labels and 점 meet the conservative margin target. No wider rectangle is needed or adopted.

Clean references zero complete RGBA inside source-snapped rectangles and exactly preserve decoded source outside, matching the plan's clean hashes. Every candidate passes no-spill and exact outside-RGBA checks. Full-canvas masks for heading, WRONG BUTTON and PTS necessarily have zero protected pixels; that check is explicitly vacuous there, not evidence of native/header safety. No native writer runs.

## Visual review and useful comparison
comparison_native.png, comparison_actual.png and comparison_diagnostic75.png were opened and inspected after correcting board row spacing. Galmuri is visibly heavier and more robust at the roughly half-size error consumers. Gamja is thinner and less legible at 75% stress, especially 최근/콤보, so geometric fit must not be called a readability pass or human preference. Native and actual-size images preserve all syllables and punctuation; the red heading has substantially narrower ink than the source Latin because two Korean syllables fit each line without horizontal expansion. This is not automatic approval.

`comparison_actual` uses 96×48 heading; 67×34 error diagnostics for the known 67.1999969×33.5999985 descriptor; 44×22 점; 102×26 킬 and 205×26 슈퍼 킬!!!. Additional individual files cover PTS 44×22,48×24,50×25,56×28,64×32; KILL/SUPER KILL style0/trough, style3 base, terminal .95/.99 anisotropic sizes; and 384×48 SUPER KILL feedback. Each has bilinear and nearest versions. The 75% diagnostic derives from the smallest nonterminal view (including native for the heading); it is a stress image, not another proven consumer. Float descriptor rounding, sampler, GPU blending and motion remain unverified.

## Exact neighbors and source baseline
compositions.py loads the selected action14 BC3 candidate and source global_common native digits/punctuation through the original token table. Its 276 Source cases reproduce every saved baseline result exactly, including the 50 pre-existing numeric/PTS overlap cases. Both font replacements have zero alpha>=32 overlap cases across the same 276 fixtures, hence no new or increased pairs. The 50 source cases are not hidden, repaired in code, or called new Korean defects. Narrower Korean 점 ink removes those sampled intersections while all number-first/suffix token positions and 0.8 advances remain unchanged.

Individual transparent images for all 828 cases are in compositions/Source, compositions/Galmuri and compositions/Gamja. composition_*.png presents the 27 first-line recipes; two_line_*.png adds exact LF and numeric100p, retaining COUNTER token I's second-line leading space. Two-line 33px origin separation is explicitly diagnostic and not a claim of engine baseline spacing. Score100 is a fixture, not an inferred gameplay award. KO and 킬 remain visually/semantically distinct; source KO is reused unchanged. All nine ordinary action tokens, TAUNT, COUNTER, S/K, double/triple KO/KILL, dw/Dw and numbered 5/10/95/100 KO/KILL COMBO neighbors are included. No action14 byte is changed.

## Pins, reproduction and open gates
Font SHA256, version/name metadata, exact cmap for all required characters and embedded SIL OFL statements/URLs are pinned in verification.json and *_license.txt. These local inputs are not redistributed as font binaries. render.py checks all required codepoints; rasterization is deterministic. verify.py reruns compositions.py (which runs render.py), compares every generated PNG/JSON hash and independently checks decoded PNG protected pixels and KO equality. SHA256.json pins all deliverables and recipes.

The native source-header/block/locale/container tests, newly encoded BC3 legibility, history/controller icons and separate +84 red effect composition, actual GPU/trigger/visibility/timing, storage-to-consumer route and final human wording/style/mask choice remain separate open gates. Nothing here closes them. No emulator/UI/input, process inspection/control, live HDD/EEPROM, XBE, native, JAM, ISO, prior art, or source prose was modified. No action was denied.

Run `python work/combo_score_font_001/compositions.py`, then `python work/combo_score_font_001/verify.py` from any working directory using the existing environment. No installation or external access required.
