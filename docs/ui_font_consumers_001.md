# UI font consumers 001

Static audit only. No game data, defaults, windows or emulator state changed.

## Confirmed static routes

- SCREEN title: 0x14FA4D pushes 0; factory 0x137FD0 indexes manager +0x6C+4*style. Slot 0 is loaded from STYLE_TITLE, whose source declaration uses FONT_ORNATE.
- SCREEN positivebuttontext: 0x14F9C5 pushes 1. Slot 1 is STYLE_ACTION / FONT_ORNATE. This covers all 57 recorded SELECT occurrences, not just mainmenu.fes.
- OPTION text: tag factory calls 0x149690, whose 0x14975D stores 6 at object +0x48. Base text setup loads that field at 0x15CE09 and calls the factory. Index 6 is STYLE_OPTION / FONT_ORNATE. Initialization may use 7 (STYLE_OPTION_COMPLETE), also ORNATE.
- STATIC text (IDS_ATTRACT_BUTTON): factory 0x1503D0 calls base constructor 0x15CCE0. At 0x15CD40 it stores 18 at +0x48. Style 18 is STYLE_STATIC / FONT_SIMPLE. Thus the default is no longer merely inferred from tag names.
- OPTION subtitle: parser stores key at +0x13C; vtable slot +0x24 points to 0x14B140, which returns +0x13C unless locked. SCREEN update calls this slot then 0x140B50. That function pushes style 3 at 0x140B92: STYLE_SUBTITLE / FONT_SIMPLE.
- OPTION lock: parser resolves lock object into +0x190; getter can return lock object +0x0C, then the same subtitle renderer uses SIMPLE. Exact lock-record contents/key identity remain unresolved. Do not upgrade this into complete LOCK_GAME_* string reachability.

## Style index is not declaration order

The order of CFontStyleTemplate blocks in fontstyle.txt is NOT the numeric style index. Code 0x1383B6 compares STYLE_SUBTITLE and 0x1383CA returns 3; STYLE_ACTION_NEGATIVE returns 2 at 0x1381A3. The loader pushes STYLE_SUBTITLE at 0x137B76, calls lookup at 0x137B80 and stores the returned pointer at manager+0x78 at 0x137B8E. That is +0x6C+3*4. Factory 0x137FD0 saves three dwords (12 bytes), so [esp+0x10] at 0x137FE4 is its first caller argument; 0x137FE8 uses it as the style index. The subtitle call pushes 4 then 3: first argument is 3, second is 4. This independently verifies the style selection rather than deriving it from source declaration order.

## Coverage

21 draft records, 97 recorded FES references: 57 SCREEN positive labels, 2 titles, 16 option labels, 16 subtitles, 4 locks, 2 STATIC labels. JSON preserves each source path/hash/line/attributes and conditional status.

- FONT_ORNATE: 35 unique draft Hangul syllables (conditional lock requirements included).
- FONT_SIMPLE: 95 unique draft Hangul syllables (conditional lock requirements included).

These are family requirements, not proven .abc/.ftc file bindings. A system-only font candidate does not cover the inspected source routes.

## Evidence and limits

JSON records exact instruction addresses, file offsets, bytes and decoded instructions for 23 bounded code ranges, plus vtable bytes. Style-name conversion and manager lookup/load are independently cross-checked. No whole-function boundary or runtime execution is claimed for arbitrary bounded ranges.

- Lock object lookup 0x113ba0 and object field +0x0c have not been joined to exact LOCK_GAME_* string-key contents. The conditional lock rendering family is SIMPLE, not a proven key lookup for every lock.
- Font-style serialization registration, numeric font enum to loaded .abc/.ftc resources, and selected-language resource load are not fully traced here. Font family labels are exact source declarations joined to code-selected templates, not full asset reachability.
- SCREEN current-option selection and every state transition are not exhaustively traced. Subtitle getter output reaches style 3 on inspected update paths, conditional on the selected OPTION object.
- All other writers, aliases and runtime overrides are not exhaustively excluded. OPTION initialization can switch to STYLE_OPTION_COMPLETE (7) when +0x19c is nonzero; both source styles use FONT_ORNATE.
- No runtime rendering, glyph coverage, text metrics, clipping, locking/unlocking or attract-screen validation was performed.

## Next integration gates

- Provide Korean code-to-glyph coverage and matching metrics/texture for FONT_ORNATE title, action and option consumers and FONT_SIMPLE static and subtitle consumers.
- Do not treat system-only Hangul candidate or 116 unique draft syllables as proof of other font families. Keep per-font repertoires and both normal/completed option styles in the build manifest.
- Validate exact lock record key join before claiming all 21 entries have a complete key-to-glyph chain.
- Runtime verification remains deferred under the background-only instruction; no UI interaction is needed or authorized by this audit.

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635
