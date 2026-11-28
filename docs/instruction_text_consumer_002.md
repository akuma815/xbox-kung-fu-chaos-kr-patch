# Ordinary/NC instruction consumer 002

Source-bound, file-only evidence. No runtime verification, prose approval, font build, or current-catalog demand expansion.

## Results

- All 37 reviewed records conditionally use SIMPLE through the exact level/NC pointer tables and keyed factory. 43 joins count six shared closing-scene IDs twice as consumers, once as text IDs.
- Initial slots 0/1/2/3 use styles 25/25/24/23. Pause retains style 26 in every slot. All four styles use SIMPLE, scale 1, line spacing 1.2 and center/middle alignment.
- The new records contain 2–11 authored rows and at most 198 UTF16 units. Protected terminal blank rows remain intact.
- No fixed prose-copy buffer, SCROLLY row cap, automatic wrapping, or automatic shrink is established. Slot count is not row count.
- The important additional limit is assembled-block fit: each object is measured independently, then shifted. The composition path has no second fit check.

## Exact selection and composition

| Raw game-state mode | Slots | Selection |
|---|---|---|
| 0 | 0,1,2,3 | Round label + signed decimal (global+0x54)+1; independently indexed combat rule; ordinary level table |
| 3 and state+0x20 != 1 | 0,1,2,3 | Round label + signed decimal state+0x1EC; independently indexed combat rule; ordinary level table |
| 3 and state+0x20 == 1 | 0,3 | Closing-round label and ordinary closing instruction only |
| 1 | 3 | NC table, including six shared ordinary closing keys |

These are conditional numeric branches, not a claim about live game-state validity. File names do not prove which mode is active. Combat index is state+0x14 + 2*(state+0x24); ordinary/NC index is 3*(state+0x1C) + state+0x20.

## Styles, geometry and capacity

Style25 rounds is RGBA(70,110,70,255); style24 combat is (65,65,130,255); style23 level is (130,65,65,255). Their shadow is (34,34,34,210). Pause26 is white with opaque black shadow. Action icons have separately passed white/black colors. All styles retain Wonk.

The at-rest instruction anchor is (320,220.8) on a 640×480 canvas. Each pre-composition rectangle is [0,-19.2,640,460.8], with no narrower text margin found. Rounds label and number share a horizontal row separated by15 units, not two stacked rows. Slot1 is bottom-aligned with slot0. The other present objects stack with15-unit gaps.

- Full four-slot assembled height: H0 + H2 + H3 +30.
- Mode3 closing: H0 + H3 +15. Combat and number are absent.
- Mode1 NC: H3.
- A successful empty source value still creates a present zero-size object; presence-based spacing may remain.

Prose values stay in the resident UTF16 resource via constructor flag1. Only the generated decimal number takes a stack-buffer route: a20-byte ASCII temporary is copied with a20-UTF16-unit limit, then dynamically copied by the text constructor. Signed32 decimal needs at most11 visible units plusNUL, so this does not establish a prose length cap.

## Conditional overflow and unknowns

With all required glyphs supplied at height23, the11-row NC record has nominal height299; a10-row ordinary block has271.4. Mode3 closing plus its one-row header is309.4. A four-row combat block plus a10-row ordinary block and header is430.2. These are metric conditions, not complete Korean width or UI-fit passes.

The verified compositor can exceed the viewport even when individual blocks fit. A synthetic mode0 state combining a9-row advanced combat instruction with a10-row closing instruction gives568.2 units. That state combination has NOT been established as reachable. Mode3 closing specifically bypasses combat, so this example must never be attributed to it.

At anchorY220.8, an assembled centered height above441.6 extends above the top of the480-high viewport. Wonk, shadow, title/subtitle/loading widgets, animated positions and screen overscan can impose tighter limits. The initial files contain neighboring LOAD/SUBTITLE tags; pause files differ. No safe margin or collision-free usable area is proven.

The bounded combat table has50 pointer rows, aliases10/11 to the same NINJA_FREE key, source-empty values, missing named NINJA_TRAIN at18/19, and empty key strings at22/23/48/49. A key lookup miss constructs XXX + key + XXX; it does not silently become empty. Reachability, accepted state ranges and all later writers remain unproven.

## Controls and source meaning

Only literal backslash+n performs the documented row break. Physical LF is skipped. Only escaped hfarsjtgbx action tokens enter controller mapping; ordinary letters or action words are not icons. Token order, blank segments and terminal newlines match the source for all37 records.

The ordinary KUNGFU_DS words “Press JUMP to leap! Press SPIN ATTACK to punch!” are plain source text. NC DINO_DS says “all buttons and wriggle Left thumbstick as fast you can!”, a physical-control instruction with no remappable token there. Do not replace either with guessed button glyphs. NC KUNGFU_DS separately uses dynamic action tokens.

Consumer001 action tables are revalidated, including alternate spin-icon width23/46. Current controller configuration, upstream selector validity, later remapping and dynamic icons are not observed. U+00A0 in the combat TRIP source is preserved.

## Font scope and next check

The exact unified SIMPLE002 manifest and ABC are bound, with878 records,653/675 append cells used and22 free. That candidate covers its prior426-plus-biographies scope. This consumer report deliberately makes no new37 coverage or cumulative deficit claim. Frozen catalog011 (463 records, SHA256 e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85) is bound for the next separate deduplicated demand audit, including its five same-ID revisions.

All13 prior unresolved short UI labels are retained verbatim. Proving differently named long combat instructions does not resolve TAKES/SUDDEN_DEATH short labels.

## Evidence and reproduction

- JSON: `work/analysis/instruction_text_consumer_002.json`
- Script: `workspace/scripts/analyze_instruction_text_consumer_002.py`
- Tests: `tests/test_instruction_text_consumer_002.py`
- New ranges: 7 gap-free bounded disassemblies, plus36 inherited ranges revalidated against the immutable XBE.
- Reproduce without writes: `python -B workspace/scripts/analyze_instruction_text_consumer_002.py --check`
- Run focused tests: `python -B -m unittest discover -s tests -p test_instruction_text_consumer_002.py`
- `--write` is for first publication only and refuses either existing report.

Every package, review, source record, pointer and style is hash/byte bound in JSON. All read inputs are rehashed at completion. No source/font/prose/game/ISO or earlier report is changed.
