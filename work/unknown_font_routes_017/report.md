# Unknown font routes 017: four team labels joined, 18 held

## Result and scope

Four formerly unknown labels have a conditional original-source route: PLAYER_TEAM_ONE, PLAYER_TEAM_TWO, PLAYER_TEAM_THREE and PLAYER_TEAM_FOUR. They use STYLE_TOGGLE_VALUE 11 / STYLE_TOGGLE_VALUE_SELECT 13, FONT_ORNATE, template scale 0.7. The existing <0.8> prefix and literal backslash-n remain text controls; this report does not flatten them or equate template scale with final rendered size. The four IDS_PLAYER_TEAM_*_FULL labels remain unjoined.

This is a source-to-consumer join, not observed runtime visibility, a font-build allocation, or a release claim. The original GameConfig/type/enum definitions must be loaded without replacement. Later value/type overrides and font residency are not exhaustively proved. The prior 995 conditional routes plus these four would make 999 conditional routes and 18 unknown, subject to independent review and integration. The pinned audit and all prior files were left unchanged.

## Newly completed edge

1. Original disc types.txt at 448380928, size 1867, equals extracted/disc/types.txt. It explicitly defines CEnumType Enum (). At 0x176EB4 the XBE opens d:\types.txt; 0x176ECE invokes 0x111510 against [0x38DA38]. That loader finds a named type, creates it and invokes its parse method.
2. CEnumType constructor 0x12AF20 installs vtable 0x2F07F0. Slot +0x18 is value parser 0x110A30; slot +0x10 is name serializer 0x110B00. These are different functions, independently checked in the raw table.
3. CGameConfigMenu constructor 0xFE3E0 installs vtable 0x2F4668 and itself into [0x38D728]. Property registration 0xFEF4E..0xFF139 names PLAYER_1_TEAM through PLAYER_4_TEAM, binds their values to +0xB8/+0xC0/+0xC8/+0xD0, and resolves each type by exact name Enum. The properties have value pointer +4 and type pointer +8.
4. Original objects.txt at disc offset 388517888, size 298937, contains both CEnum PLAYER_TEAM with its four source names in order and CGameConfigMenu GameConfig with the four explicit (PLAYER_TEAM PLAYER_TEAM_*) bindings. Full blocks and exact bytes are captured in evidence.json.
5. GameConfig vtable+0x10 is parser 0x111C70. It resolves each property with 0x113BA0, then invokes property type vtable+0x18. Enum value parser 0x110A30 resolves PLAYER_TEAM through object-name lookup 0x113A40, stores that enum pointer at value+0, resolves the member through 0x1143B0, and stores the member index at value+4. CEnum parser 0x1142B0 stores member names in the list at enum+0x348.
6. TOGGLE gameproperty parser 0x1546CC tries [0x38D8FC], then [0x38D728], by the exact FES-supplied PLAYER_n_TEAM name. The inherited evidence supplies the real battlecharactersteam/champcharactersteam tags and SPECIAL_TEAM dispatch.
7. At 0x155F44 the toggle passes that property's value pointer to type virtual +0x10. Function 0x110B00 walks the enum member list by value+4 and copies the member name with literal %s. It does not synthesize IDS_PLAYER_TEAM_*_FULL. This is the missing specific member-name conversion edge from the previous adjunct.
8. The unchanged inherited TOGGLE trace joins that ASCII key to INF factory 0x137FD0 at 0x155FB4, value object +0xE8, styles 11/13, layout 0x1376F0 and draw 0x136F60. Twenty inherited instruction ranges were byte-rechecked; 17 new ranges are captured with disassembly, raw bytes, addresses and file offsets.

## Encoding boundary

The local 32-byte buffer in the toggle is an ASCII resource-key buffer. Its contents are PLAYER_TEAM_ONE..FOUR, not the Korean display text. It must not be used as a 32-byte translated-value limit. The existing INF factory and text-control contract apply downstream. This trace neither proposes a new Korean code mapping nor proves expanded atlas residency. Keep the existing dictionary/build verification requirements and verify actual per-font glyph allocation separately.

## What remains unresolved, and why

- Four full team names: source rows exist, but no consumer joins them. The new Enum route proves the distinct short keys only; it cannot establish a result-screen/full-name route.
- IDS_ATTRACT_CONTROLLER and IDS_CHAR_SUBTITLE_INSERT: prior exact source/FES/XBE scans have no joined direct key consumer. Attract FES actually uses IDS_ATTRACT_BUTTON, while the proved cursor dead/complete prompts use ADD_PLAYER/ADD_CPU. Those nearby routes are not substitutes for INSERT.
- IDS_BUTTON_PLAY: the existing audit has no joined consumer. Button-like naming is insufficient to assign a bottom-button style.
- LOCK_COMBAT_KILLS/MOJO/WOODEN_MAN/POINTS: the new captured 0x15F290..0x15F30D selects property descriptors using these spellings, not necessarily localized text. Distinct *_S strings also exist. Passing a name to property lookup 0x113BA0 is not passing it to INF factory 0x137FD0. No unsuffixed display route is promoted.
- LOCK_LEVELS_GENERAL and IDS_LOCK_TYPE_LEVEL: actual key-to-text-object/style edges remain missing.
- IDS_PAUSE_BUTTON_RETIRE, IDS_PAUSE_SUBTITLE_RETIRE, IDS_SPECAIL_BUTTON_ONLINE, IDS_SPECIAL_SUBTITLE_ONLINE: prior bounded consumer scans do not establish a live menu/producer. The spelling SPECAIL is source spelling, not corrected here.
- LOCK_ONLINE: prior context proves descriptor registration and generic lock-getter behavior, but not a concrete current widget/option referencing this descriptor and producing its text. Registration alone is not a route promotion.

The prior scan scope and hashes are retained through context.json and its literal_XBE_evidence/bounded_FES_TXT_scan. Equivalent exhaustive literal scans were not repeated. Absence in that domain is not whole-program nonuse: indirect lookup, generated names, transformed resources, alternate data and state-dependent dispatch can still exist.

## Next discriminating evidence

A permitted later observation should log keys and call sites at INF factory 0x137FD0, plus its supplied style, and follow returned objects through layout/draw. Prioritize team selection, no-controller attract/character selection and the relevant play-button screen. For full team names, record actual keys requested during team result/state transitions. For lock labels, distinguish 0x113BA0 property lookup from real INF lookup and record the selected key at the lock getter/text-factory boundary. A failed observation proves only that tested artifact/path/state did not request the key, not global absence. No trace was started or UI used in this task.

## Reproduce

From project root:

    python -B work/unknown_font_routes_017/analyze.py --check
    python -B work/unknown_font_routes_017/verify.py

Both pass. verify.py additionally compares types.txt to the original disc and rejects two mutated fixtures (wrong enum serializer and wrong team binding). Original XBE SHA-256 remains ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Only this new work directory was written. No Korean prose, canonical catalog, font, ISO, prior report, runtime process, window, input, emulator or settings were changed.
