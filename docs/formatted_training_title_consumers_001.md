# Formatted training-title consumers 001

Static, file-only evidence for four IDs. No product changes.

## Result

All four IDS_NC_TRAIN_1_TITLE through IDS_NC_TRAIN_4_TITLE require FONT_ORNATE on both inspected routes. Their five-unit <0.9> prefixes and two literal backslash-n tokens are interpreted with initial control-disable flag zero. This closes the prior font/initial-control gap for these exact routes, not runtime or layout verification.

| ID suffix | Unlock pointer / record index | Level-list pointer / record index | Styles |
|---|---|---|---|
| TRAIN_1 | 0x35E960 / 92 | 0x35EF0C / 1 | 39 and 14 |
| TRAIN_2 | 0x35E99C / 95 | 0x35EFFC / 5 | 39 and 14 |
| TRAIN_3 | 0x35E988 / 94 | 0x35F0EC / 9 | 39 and 14 |
| TRAIN_4 | 0x35E974 / 93 | 0x35F218 / 14 | 39 and 14 |

## Exact consumer chains

1. All four formatted IDS_NC_TRAIN title keys have two exact conditional static routes. Neither route is inferred from the plain TIT title table.
2. Unlock route: 0x145BCC reads [0x35E230 + 20*object(+0x7C)]. TRAIN_1/2/3/4 are indices 92/95/94/93. At 0x145BD3/BD5, push 4 then push 39 makes style 39 the first stack argument. 0x145BD7 calls 0x137FD0 and saves the result at owner +0xA4.
3. Unlock index prerequisite: initializer 0x1452F0 takes the first queued payload integer from [0x38D6EC]+0x1C/+8 when count +0x24 is nonzero, stores it at owner +0x7C, and calls 0x145B90. Empty queue selects sentinel 126, not a training ID. Training records' category field is zero, so the separate category-label factory is skipped; the formatted title factory still executes.
4. Level-list route: mode field owner +0x134 == 0 calls 0x156630, which copies 15 dwords from each 60-byte record in [0x35EEC8,0x35F51C). TRAIN_1/2/3/4 are record indices 1/5/9/14. Their byte +0x34 is 1, so the original title pointer at copied +8 survives. The non-special branch would overwrite +8 from another table and is not applicable to these records.
5. The copied record is appended as list node payload +8 to the same owner list (+0x120 sentinel, +0x124 tail), and selection offset +0x1C is initialized to zero. 0x159920 traverses this list and selects the first record whose +0x1C equals zero. 0x159997 reads its +8 title pointer, then 0x15999E calls 0x137FD0 with style 14 and context 4. Its result is owner +0x1C8.
6. Style 39 is STYLE_UNLOCK_LARGE: manager +0x108, exact name loaded at 0x137E3D and returned template stored at 0x137E58. Style 14 is STYLE_LEVEL_NAME: manager +0xA4, name loaded at 0x137C49 and stored at 0x137C5B. Independent name-to-index branches return 39 and 14. Both exact source declarations use FONT_ORNATE, with source scales 0.9 and 0.7 respectively.
7. Factory 0x137FD0 passes the ASCII key to 0x136A20 using string map manager +0x68. That resolver hashes the key with multiplier 129 and binary-searches hash/value pairs. On a hit it returns the UTF-16 value pointer; on a miss it constructs a visible XXXkeyXXX fallback. Manager initialization constructs this map through the strings.inf loader. Actual English map residency and a successful lookup remain runtime prerequisites.
8. The factory pushes initial control-disable flag 0 at 0x137FFE. Constructor stores it at text +0x3A at 0x136BB0, then calls prefix parser 0x136E50 before glyph creation. With flag zero, the exact source <0.9> prefix is consumed as five UTF-16 units and multiplies style scale by 9*float32(0.1), nominally yielding 0.81 for style 39 and 0.63 for style 14. This describes a product with the style scale, not an absolute 0.9 font size.
9. Source strings contain two literal backslash-n pairs, not U+000A. With flag zero, constructor 0x136C64..0x136D8F excludes these pairs from glyph creation. Layout measurement 0x1373BB..0x13741D recognizes them, resets line width, and accumulates line height. Both title layout paths call 0x1376F0 and set text +0x38=1. No rendered glyph demand is assigned to <0.9> or backslash-n on these routes.
10. Both text-object fields have direct render calls at scale 1.0 into 0x136F60, which gates on text +0x38 and dispatches main/shadow glyph components. This is a static display path, not evidence that a screen was entered or that Korean layout fits.

## Evidence and reproduction

XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635

The companion work/analysis/formatted_training_title_consumers_001.json contains per-ID source lines and bytes, eight full source records, exact title pointers, two style blocks, 25 bounded gap-free disassemblies, instruction anchors, file offsets, range SHA-256 values, and all input identities.

Run python workspace/scripts/analyze_formatted_training_title_consumers_001.py --verify to recompute and compare both report bytes without writing. Default mode refuses existing output paths. This analysis does not edit or supersede ui_font_requirements_007.json.

## Limits

- File-only analysis. No UI, emulator, window, input, process inspection, source asset, existing report, translation, font, ISO, or product build changes.
- The source profile remains survey_only; region/revision support and product eligibility are not promoted. ISO identity is copied from source_profile and was not rehashed in this audit; the actual XBE and source text/style bytes were rehashed.
- Claim denominator is these four IDs and their two inspected stored-pointer routes, not every incoming reference, call, alias, record writer, screen, or executable byte in the game. Bounded disassemblies are gap-free; arbitrary range endpoints are not asserted to be whole-function boundaries or complete control-flow graphs.
- Unlock event generation/queue insertion and all user transitions to a desired selected level are outside this trace. The report states the exact required queue index, load mode, special-record flag, and selection predicate instead of claiming unconditional visibility.
- Text manager, style templates, localized strings map, resource records, font enum bindings and glyph textures must be successfully loaded. This audit does not prove active English resource residency, all map mutations, font texture residency, or Korean code-to-glyph coverage.
- Initial flag +0x3A=0 is proven on both creation paths. All later aliases/writes are not exhaustively excluded. Prefix parser validity beyond these exact well-formed source prefixes is not generalized; malformed-token behavior is not a contract.
- FONT_ORNATE is an exact source-family requirement, not a layout pass or glyph-capacity approval. Korean metrics, line fit, clipping, safe area, transitions, timing and full runtime behavior remain unverified.
- No wording approval, token-movement permission, translation adoption, font acceptance or release eligibility is implied. Existing ui_font_requirements_007.json is deliberately left unchanged; a later version may integrate this scoped evidence.
