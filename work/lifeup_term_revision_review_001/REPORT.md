# LIFE UP wording review 001

Result: semantic and protected-structure checks pass for bounded development review. Component emission is blocked by missing U+C99D 증 in both current012 text font families. No INF, font, archive, ISO, ledger, or prior file was modified. Human wording/presentation approval and runtime verification remain outstanding.

## Independent semantic review

IDS_INSTRUCT_VAR_CHIKI_3 still explicitly instructs the player to collect the named award to increase 체력 in Poison Lair. 생명 증가 보상 is the category name tied to the shared HUD fallback; it does not change the subsequent effect to stock gain. All earlier sentences, ghost count 5, wizard appearance/victory rule, poison depletion, eight literal backslash-n controls, nine rows and the internal blank row are unchanged. The broad category can remain contextually ambiguous in isolation, but this complete sentence explicitly resolves energy versus stocks. This is consistent with the recorded shared-label decision, not a claim that all Life Up contexts are stock increases.

STAT_LIVES_GAINED source Life Ups names the award category. 생명 증가 is a reasonable corresponding category label under that shared-label decision. It adds no numeric amount and does not change the dynamic table index41, formatter, counter, or event behavior. No claim that this label alone establishes counter increment semantics. No other life/lives/energy wording or character names were changed.

## Actual font and geometry checks

ABC tables extracted directly from the freshly hash-verified current012 ISO match selected SIMPLE006 and ORNATE007 supplies byte for byte. Binary-search lookup traces and actual ABC UV/left/bitmap/advance records for every codepoint in 생명 증가 are recorded in review.json. 생, 명, space and 가 exist in both; 증 U+C99D does not. Coverage of complete draft strings fails only on 증 in their actual required families. ORNATE is not an instruction consumer.

Instruction styles23/26: SIMPLE, scale1, header height23, spacing1.2. Established source consumer has nine explicit rows, no auto-wrap/shrink, and a single populated slot3. Nominal rest anchor320,220.8 and rectangle[0,-19.2,640,460.8]. First eight rows retain actual widths252,205,282,217,0,391,235,301. The changed final row has no valid full width until 증 is supplied; maximum block width and actual height are therefore null. Conditional nominal nine-row height is243.80003356933594. Do not turn that conditional height or the unchanged391 row into a full layout pass. No finite character-count limit was invented. Wonk, shadow, animation, neighbor widgets and safe-area fit remain unverified.

Statistics style28: ORNATE scale0.6/header31/spacing1; style29: SIMPLE scale0.85/header23/spacing1. Both are one row, with conditional nominal heights18.600000381469727 and19.55000114440918. Full widths are null due to the missing glyph. Existing statistics consumer evidence establishes styles and up-to-six selected SINGLESTAT rows, not a proved label clipping rectangle or complete composed-screen fit. The prior640x480 metric audit explicitly disclaims widget fit. This review does not promote that nominal envelope into a statistics-widget constraint.

No complete draft specimen was rendered because it would necessarily omit, replace, or invent 증. No missing-glyph fallback is counted as coverage. Rendering and measuring the exact complete strings must follow actual glyph supply.

## Scope and next gate

All1115 current INF records were parsed and compared with frozen source and selected1010 authority. All1010 selected values match current012; all105 held records remain exact source lines. Only two proposed existing-ID overrides are reviewed, leaving1113 records unaffected. Source line hashes, control order, blank rows and per-row leading/trailing spaces match. No candidate INF was emitted.

Next technical gate: supply exactly U+C99D 증 to FONT_SIMPLE (styles23/26/29) and FONT_ORNATE (style28), with source-first append allocation, ABC sorted lookup, raster/UV preservation and dictionary identity checks. Recompute complete line widths, ink support and applicable consumer geometry after supply; review actual-glyph specimens then. This is not permission for a broader corpus transform or font rewrite.

The frozen expanded_text_resources_006/build.py rejects wording differing from catalog017/audit018 and its pinned selected authorities. Do not bypass that policy or pretend these drafts already belong to it. A later separately adopted source-first component generator must take immutable original strings.inf, frozen catalog017 + audit018 selection (1010), a hash-bound two-entry override input carrying ID/source-line hash/current-line hash/old exact text/new exact text, reviewed font identities, and development-only eligibility. It must enforce an exact two-ID allowlist, raw prefixes/suffixes/control preservation,105 held exact-source lines and1113 other current012 line comparisons. Current patched INF may only be a comparison target, never the construction source.

No UI/input/focus, emulator, live HDD/EEPROM, upload, installation, title change, archive or ISO build. This is a deterministic prerequisite failure, not a tool denial or uncertain external action.
