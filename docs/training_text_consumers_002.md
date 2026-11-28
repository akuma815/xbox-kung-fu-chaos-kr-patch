# Training text consumers 002

Static file-only audit. No translated prose or source edits.

## Findings

1. Both training formatter branches obtain receiver from global HUD [0x38DA3C]+0x230. Receiver copies the ASCII key to +0x14, not translated prose, and stores caller argument zero at +0x54.

2. HUD update reads the same +0x230 object. At state zero with a queued key, 0x1700ED/EF pushes 4 then 4; 0x1700F3 invokes key factory. Factory selects style 4 and constructor context 4, explicitly pushing control flag zero. Text object is stored at receiver +4.

3. Style manager slot +0x7C is STYLE_HUD_SUBTITLE. Factory uses +0x6C+4*index. Independent style-name converter returns 4. Source declaration uses FONT_SIMPLE, FontScale 0.9, middle/centre justification, Wonk true, LineSpacing 1.0, VOffset 0.0.

4. Constructor stores flag zero at text +0x3A. Action predicate/mapper yields a=2, f=1, b=8, h=0. Constructor calls 0x136570 with action index and context +0x68, and 0x136570 calls 0xAF630, which resolves context 4 through the current controller and configuration-dependent tables. Tokens are not fixed button labels.

5. HUD draw takes text +4, applies position offset with 0x137230, then 0x137030 at scale 1.0. 0x137030 appends each glyph main and shadow component to render queue [0x38DA10]. This establishes a display consumer, not runtime visibility.

6. HUD setup rectangle is x=0..640 and y=(0.8*480)-100 .. (0.8*480)+100, nominally 284..484. Layout helper copies bounds then calls 0x1376F0; measured dimensions are returned and used to size background with +20 width and +8 height.

7. Measured text width/height are compared with rectangle. On overflow layout switches to left-justified fallback and invokes glyph opacity helper at/after right bound; there is no demonstrated automatic prose reflow or numeric characters-per-line limit. Explicit newline tokens define authored lines. Layout fit requires actual SIMPLE metrics, action icons and Korean glyph metrics; 640 by 200 is a nominal rectangle, not a guaranteed safe visible area.

8. Mystic name comparison at 0x725A5 selects constructor 0x5D1B0. Constructor installs vtable 0x306A80; slot +4 points to initializer 0x5D260. That initializer contains the established mode 1/10 named-spawn selection. This binds that selection to mystic behavior independently of entity names.

9. levels.txt explicitly binds Level(mystic), Group(mystic), Entity(mys_entity.txt). Prior independently hashed ISO scan identifies mystic.level/mys_entity.txt with the two 15-row spawn arrays. This is a stronger conditional source join, not proof that entering modes 1 and 10 necessarily chooses mystic in all routes.

## Authoring implications

Preserve every original action and newline token, exact order and empty segment shape. The JSON retains all 42 complete source records, raw line bytes, code-unit offsets, ordered controls and segments. SIMPLE glyph coverage is required. Do not substitute fixed physical buttons or invent a character count limit. Drafts remain non-product inputs pending contract integration, semantics and metrics review.

## Evidence and limits

JSON includes full raw bytes and gap-free disassembly for 22 bounded ranges (end exclusive), constants and source blocks. These are exact bounded ranges, not a claim that every range is a whole function.

- No UI, emulator, process inspection, configuration or original modifications. No new tests or translations.
- Mode selection before level dispatch, level archive loader, entity overrides and all alias writers remain untraced; conditional domain remains 0..14 only under the prior assumptions. WOOD2_SUB15..26 are not declared globally unused.
- Source style family is established; this audit does not independently establish active language/resource residency or Korean glyph coverage.
- No runtime visibility, pacing, clipping, safe-area or full instruction satisfaction claim. No translated prose authored.
