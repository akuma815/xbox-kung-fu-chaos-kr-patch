# Adjunct 001: CURSOR prompts and generic team TOGGLE boundary

## Result

IDS_CHAR_SUBTITLE_ADD_PLAYER and IDS_CHAR_SUBTITLE_ADD_CPU have a proved CURSOR attribute-to-text-object path using STYLE_CURSOR_INSTRUCTION (style 9), FONT_ORNATE, source scale 0.65. They do not inherit system-warning style. Numeric render predicates are traced, with caller/state meaning retained as a bounded hold.

SPECIAL_TEAM is parsed as special value zero. The generic TOGGLE obtains a string through a property-type virtual method, passes that string to the INF text factory, and renders the resulting value object using style 11 or 13 (STYLE_TOGGLE_VALUE or STYLE_TOGGLE_VALUE_SELECT, source FONT_ORNATE scale 0.7). However, the particular PLAYER_TEAM enum descriptor and that virtual method's returned member names have not been joined. This generic mechanism is not sufficient to promote PLAYER_TEAM_ONE..FOUR or IDS_PLAYER_TEAM_*_FULL to proved displayed labels.

No pinned warning report/evidence was changed. New artifacts: adjunct_001_analyze.py, adjunct_001_evidence.json and this report. Run the analyzer with `python -B`, then append `check` for exact regeneration comparison. Both pass: 20 instruction ranges, 18 hashed source files, 84 source CURSOR/TOGGLE tags. Original XBE hash remains ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Each instruction range has original bytes and file offsets; no runtime, UI, controller, settings, save or process-management actions occurred.

## CURSOR construction and style proof

1. Parser compares CURSOR at 0x14E340, calls 0x150840 at 0x14E358 and sends each attribute through vtable+0x0C at 0x14E3DE.
2. Factory 0x150840 allocates 0x1C4 and calls 0x13B810. Constructor installs vtable 0x2EE45C at 0x13B81A. Its +0x0C entry is 0x13BC80. Exact vtable bytes are captured.
3. Attribute handler first invokes base attributes, then compares deadtext at 0x13BEDD and completetext at 0x13BF11. For deadtext it loads the supplied key, pushes 4 then 9 and calls 0x137FD0 at 0x13BEFD; return goes to CURSOR+0xF4. Completetext does the same at 0x13BF31 and stores CURSOR+0xF8. These are separately built objects, not a single buffer assumed to be replaced.
4. STYLE_CURSOR_INSTRUCTION converts to 9 at 0x138234. Loader 0x137BE3..0x137C06 obtains the named template and stores it at manager+0x90, exactly +0x6C + 4*9. Source EN/FR/DE fontstyle blocks all specify FONT_ORNATE and FontScale 0.65, middle/centre justification.
5. Shared 0x137FD0 performs INF lookup and style-table indexing. The preserved earlier constructor/newline evidence applies through this same factory: initial escape-disable flag is zero. The adjunct does not claim no subsequent writers.
6. 0x13C83C..0x13C990 independently lays out both +0xF4 and +0xF8 using cursor position/size, assigns text geometry and calls 0x1376F0. This joins the objects to layout, but does not prove Korean capacity or clipping.

The 60 captured CURSOR tags across EN/FR/DE use deadtext=IDS_CHAR_SUBTITLE_ADD_PLAYER and completetext=IDS_CHAR_SUBTITLE_ADD_CPU. Relevant files are battlecharacters, battlecharactersteam, champcharacters, champcharactersteam and trainingcharacterfree. The remaining 24 captured tags are SPECIAL_TEAM TOGGLEs from the two team-selection files in each language.

## Render predicates without unproved semantic labels

Cursor draw method 0x13CA40 is vtable+0x28. Full range 0x13CA40..0x13CE4E is retained to avoid hiding local flag rewrites.

- The branch at 0x13CB10 tests CURSOR+0x80. When zero, the deadtext object at +0xF4 is drawn by 0x136F60 with alpha 1.0 only when it exists, byte [esp+0x18] is zero and BL is nonzero (0x13CB77..0x13CBA3).
- Initial BL is 1, except for +0x10C == 4 with a zero tested controller-related field, in which case BL becomes 0 at 0x13CAA9. Exact address is [0x38DA74] + 0x118*CURSOR[+0x110] - 0x98. Do not simply call this a physical-port handle without resolving the different base/index representation.
- +0x80 == 1 and == 2 have other rendering branches. They do not draw the completetext object in this range.
- For +0x80 == 3, BL is explicitly overwritten from byte [esp+0x18] at 0x13CDB2. Completetext +0xF8 is drawn at 0x13CE1B only if nonnull, that BL is nonzero, blink byte [esp+0x0F] is nonzero, CURSOR+0x9C != 0x7FFFFFFF, byte [esp+0x1C] is zero, and local [esp+0x0E] is nonzero.
- The blink byte is computed from the time-dependent remainder at 0x13CAE1..0x13CAE4. Local [esp+0x0E] is set when the passed list contains an entry whose +0x80 is zero (0x13CAD5..0x13CB10).

This supports different empty/complete-state presentation and CPU-add availability gating, but exact full mode semantics and the caller flag meanings remain unresolved. In particular, do not equate every +0x80==3 with 'CPU selected' or infer a new join instruction from state numbers. Original source phrases remain authoritative while context is refined.

## Generic TOGGLE path and exact remaining enum gap

Nested TOGGLE dispatch at 0x14E448 calls 0x13E2E0. That calls constructor 0x153BF0 and appends the object to the cursor's nested list. Constructor installs vtable 0x2E9A18. Its attribute handler is 0x154610; create slot +4 is 0x1556F0; value refresh slot +0x44 is 0x155DF0. The raw vtable is preserved.

Gameproperty parsing 0x1546CC..0x15472A resolves the supplied name through 0x113BA0, first against [0x38D8FC], then [0x38D728]. It stores the resulting property at toggle+0x80, maps the name through 0x162FD0 and sets +0x7C=0. Thus source PLAYER_1_TEAM through PLAYER_4_TEAM are supplied property names, but the exact resolved type object is not statically established here.

SPECIAL_TEAM comparison at 0x154943 stores zero to toggle+0x100. This is proved dispatch data, not a string key.

Creation invokes virtual +0x44 at 0x155716. In 0x155DF0, +0xC4==1 is a slider path and ==2 a numeric conversion path. In the default label path at 0x155F44, toggle+0x80 supplies a value pointer at property+4 and type object at property+8. The type object's vtable+0x10 is called with the value pointer, a local 32-byte buffer and length 0x20. Two special returned strings are remapped; otherwise the buffer itself becomes ECX for INF factory 0x137FD0 at 0x155FB4. The resulting text object is stored at toggle+0xE8 and laid out by 0x156020 / 0x1376F0.

The constructor defaults value style +0xF4 to 13. Style switching at 0x15508B..0x1550BE sets title/value styles 10/11 or 12/13 according to +0x104. Name conversion at 0x13825A and 0x138294 establishes value styles 11=STYLE_TOGGLE_VALUE, 13=STYLE_TOGGLE_VALUE_SELECT. Source EN/FR/DE blocks specify FONT_ORNATE scale 0.7 for both. Render 0x153F37..0x153F90 takes +0xE8 to 0x136F60, optionally blink-gated by +0x118.

Remaining required edge: prove the resolved PLAYER_n_TEAM property is bound to the relevant CEnum and prove its vtable+0x10 serializes the exact PLAYER_TEAM_ONE..FOUR names. Without those steps, enumeration membership plus a generic string-producing virtual method is not a complete source-to-consumer join. The parent-reported objects.txt enum membership is background, not independently verified by this adjunct. No claim is made for IDS_PLAYER_TEAM_*_FULL, whose relation remains unlinked.

## Claim boundaries

The ADD_PLAYER/ADD_CPU style and object construction can now be used as concrete translator context. Full state/availability meanings remain held where they could affect wording. Generic TOGGLE style evidence can guide later renderer investigation but cannot yet establish any specific team label's display. No Korean prose, runtime visibility, actual font residency, whole-program completeness, or release eligibility is asserted.
