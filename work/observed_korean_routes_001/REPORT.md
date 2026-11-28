# ISO008 observed Korean routes 001

## Result

The three actual F12 images support representative Korean display in three already-known font families: main-menu and bottom-action ORNATE, the disconnected-controller warning SYSTEM, and an in-game defense tutorial SIMPLE. No formerly unknown key-to-consumer route is resolved; the 22 unknown routes remain unknown. No general all-glyph, all-state, or full-play pass is justified.

Baseline: ISO008 SHA256 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56, not ISO009. Source catalog, draft017 and font audit018 were hash-checked against ISO008 frozen pins. Every mapped key's source text equals the immutable source record and its draft equals the 1010-entry resource selection's wording binding. Historical NOT_RUN/build flags within immutable draft/producer records were not modified or treated as current runtime conclusions.

## Screenshot mapping

| Actual capture | Readable evidence | Source ID / selected wording | Known consumer/profile | What remains open |
|---|---|---|---|---|
|002 / 13-14-19|닌자 챌린지; 대전; 미니시리즈; 프리스타일; 리허설; 특별 수록; 게임 설정|IDS_MAIN_MENU_BUTTON_STORY/BATTLE/VARIETY/FREE/TRAIN/SPECIAL/OPTIONS, respectively; exact same Korean draft017 wording|mainmenu.fes OPTION text; ORNATE styles6/7, template scale1.0|Normal versus complete style not identifiable; no other profile on these IDs is credited. Dimming and smaller lower boards limit detailed glyph QA.|
|002 / 13-14-19|Third menu board partly hidden|IDS_MAIN_MENU_BUTTON_CHAMP is a position/FES candidate; selected 챔피언십|Same menu OPTION; catalog also contains other profile39|Not a complete readable-string observation.|
|002 / 13-14-19|연결된 컨트롤러가 없습니다. / 아무 포트에나 컨트롤러를 연결하세요.|IDS_CONTROL_DISCONNECT_ALL; selected raw Korean uses literal backslash-n between those exact lines|warncontrollerall.fes STATIC, STYLE_SYSTEM31, FONT_SYSTEM, scale0.9|This exact two-line warning is complete. Does not resolve IDS_ATTRACT_CONTROLLER or IDS_CHAR_SUBTITLE_INSERT.|
|003 / 13-31-05|뒤로 with B graphic; 계속 with A graphic; P1|IDS_BUTTON_BACK / IDS_BUTTON_CONTINUE are bottom-label matches; P1 has no text-source ID assigned|SCREEN negative/positive prompt styles2/1, ORNATE, scale0.7|Exact FES/state and button response are not traced. A/B icons are adjacent UI, not protected tokens in these strings. Same-literal result OPTION is not evidence of that separate route.|
|003 / 13-32-50|방어 [icon]를 누르고 있어 약한 공격을 막아라; terminal punctuation uncertain|IDS_TRAIN_BLOCK_SUB; selected raw: 방어 \b를 누르고 있어 약한 공격을 막아라.|STYLE_HUD_SUBTITLE4, SIMPLE, scale0.9; exact key producers 0x7AB94→0x7AB99 and 0x199845→0x19984A call 0x16FFE0|Image does not identify which producer executed, exact physical button, or punctuation shape. Full Korean word sequence fits in this sample; no demonstrated truncation/tofu.|

All IDs above have the global_en: prefix. observations.json includes full English source/raw line hex, exact Korean wording IDs and draft hashes, protected controls, selected profiles and source-route evidence for each entry. Same-literal alternative source IDs are retained there rather than silently merged.

## Defense token contract and actual advance

Immutable English: Hold BLOCK \b To Fend Off Weak Attacks.
Selected Korean: 방어 \b를 누르고 있어 약한 공격을 막아라.

The screenshot contributes a real gameplay/HUD sample, beyond the earlier menu warning. Existing training_text_consumers_002 joins receiver HUD+0x230 to the key factory at 0x1700F3, style4/context4, then layout and draw. Its token contract maps b to action index8, through 0x136570→0xAF630 and current controller/configuration tables. Thus the observed non-text slot is consistent with the protected BLOCK action icon; neither its exact marking nor physical mapping is inferred from plausibility. It must not be called literal B. No new token interpretation or translation correction is made.

Known static model width is approximately317.70 at scale0.9, nominal height20.70. These are existing metric estimates, not newly measured GPU bounds. The screenshot supports the actual word sequence and one icon slot fitting this displayed sample, not every tutorial or control configuration. The selected source/draft ends with a period; the native image is insufficient here to distinguish that terminal mark confidently. An exclamation claim would be unsupported.

## Visible residuals and next useful test

No definite missing-glyph box, truncated Korean word, or untranslated English sentence was found in the inspected evidence. P1 and numeric5/star are visible UI elements, not evidence of a localization bug and not a source join for IDS_C_RESULTS_LIFE_STAR. The warning partly occludes the championship board; that is an overlay condition, not a truncation claim.

If further runtime testing is separately authorized, prioritize an unobscured main-menu frame and a clear native-resolution defense-icon/terminal-mark frame with the current controller configuration documented. To resolve unknown IDs, capture actual lookup key/call-site/style evidence in their relevant states; similar visible prose or adjacent HUD symbols are insufficient. Do not repeat broad ISO hashing or general route exploration on the strength of these samples.

## Provenance and limits

- Actual images were opened and visually inspected, not rendered previews. Screenshot hashes are in observations.json.
- Existing work/runtime_cache_refresh_002 establishes byte-exact008 regeneration of the named global/loader/frontend cached files; the task provenance says003 uses the verified002 HDD copy. This task did not read any live HDD or EEPROM or independently retrace buffers.
- User reports title/Korean, loading-logo and character-selection normal. Those specific claims remain USER_REPORTED, not screenshot-verified here.
- xemu0.8.136 / Vulkan /128MiB only. Not stock64MiB, real hardware, full play, all memory paths, all fonts/glyphs, all styles or all control states.
- No GUI, process inspection, emulator/input operations, transfer/install, translation/source/build edits were performed. Only work/observed_korean_routes_001 was created/written;003 remained untouched and may still run minimized.

## Source references

- workspace/text/source/global_en_strings.json
- workspace/text/reports/draft_worklist_017.json
- work/analysis/ui_font_requirements_018.json; inherited exact IDS_TRAIN_BLOCK_SUB reference in ui_font_requirements_015.json
- work/expanded_text_resources_006/verification.json (1010 wording_bindings)
- build/poc_integrated_1010_008/frozen_pins.json
- docs/ui_font_consumers_001.md; docs/training_text_consumers_002.md
- extracted/jam/front_end_en/mainmenu.fes; extracted/jam/global_en/warncontrollerall.fes
- work/unknown_font_routes_017/report.md (historical unknown discussion); docs/ui_font_requirements_018.md (current22)
