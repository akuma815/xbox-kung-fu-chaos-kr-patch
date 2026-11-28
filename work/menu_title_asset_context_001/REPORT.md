# Post-video main-menu title: source-bound identification

## Answer
The main-menu heading is localized, font-rendered UI text, not a separate static logo image, WMV, or 3D/material logo. The source text is `IDS_MAIN_MENU_TITLE = "Kung Fu Chaos"`. This conclusion is supported by original FES and native XBE text construction/rendering, not inferred only from filenames. Runtime was not observed.

A distinct static title-logo image does exist: `loader_en.group -> loader_en.txd -> load_back`, 256 x 256 DXT5, containing the stylized Kung Fu CHAOS lettering and loading-bar frame. Its original decoded PNG was visually inspected. That loading graphic must not be confused with the main-menu heading.

## Route and variants
- EN `attracttitlemovie.fes` and `attracttitledemo.fes`: SCREEN_TYPE_TITLE; VIDEO references `video\kfc_logo`; separate STATIC uses IDS_ATTRACT_BUTTON; both explicitly select `mainmenu.fes` next. No video bytes were accessed in this task.
- EN `mainmenu.fes`: SCREEN_TYPE_ROOT_MENU; title IDS_MAIN_MENU_TITLE; 8 selectable options; no VIDEO tag. Menu option art is fe_rice_paper1 through 4, with separate localized option text.
- EN `mainmenu_demo.fes`: same root-screen title, 9 options including quit, differing order/locks/scalar. File existence does not prove selection in this retail executable; do not substitute the demo variant for the normal path.
- Equivalent FR/DE original FES and font/string members are recorded in evidence.json. No separate Japanese mainmenu member was found in the inspected original front_end containers.

## Native consumer chain (original default.xbe)
- VA 0x14fa2f–0x14fa5e: reads SCREEN title attribute, calls 0x137fd0 with style index 0, saves title text object at screen+0x1c0.
- 0x137fd0: localization lookup 0x136a20 followed by text construction 0x136af0.
- 0x14fa90: maps SCREEN_TYPE_ROOT_MENU to screen type 0.
- 0x14f4b0: title rectangle (0,20,640,70), text-width measurement and scaling.
- 0x14cbb0: title object +0x1c0, or conditional alternate title +0x1c4, is rendered by text renderer 0x136f60 at 0x14cc01.
- Root-specific 0x1522a0 builds IDS_PERCENTAGE / IDS_UNLOCKED progress text in +0x1c8, not a logo override.
- native_evidence.json supplies exact range bytes through reproducible disassembly, file offsets, SHA-256 anchors and string anchors. Native alternate-title selection details and actual runtime residency were not exhaustively traced; both observed title-object branches use the text renderer.

## Source anchors
- Original ISO SHA-256 (inherited verified identity): 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.
- Original XBE SHA-256 (rechecked): ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- EN mainmenu.fes: ISO offset 205639680; title key at member byte 100; SHA-256 1cdff7c98bf64176895edaf52e81248f1235e3c578e2f4a06dd0fadf47028887.
- EN mainmenu_demo.fes: ISO offset 205635584; title key at member byte 105; SHA-256 cf39406ce790a54b01611e27656fccd551ceaa1998e3255b7fe3eb6bc3549575.
- EN strings.inf: ISO offset 231993344; key at member byte 111774 (UTF-16LE); SHA-256 7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441.
- EN fontstyle.txt: ISO offset 231913472; STYLE_TITLE byte 230; SHA-256 e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490. STYLE_TITLE uses FONT_ORNATE, scale 1, gray text plus shadow.

## Images, fonts and shared use
- `global_en.group -> global_en.txd`, TXD ISO offset 230107136, member 0, JAM member offset 4096. Font texture `fe_font_ornate`, texture ordinal 61, struct offset 1205940, 512 x 512 DXT5. Struct SHA-256 9be51d10769408c108a30fa817245ea7ff9dc2da37eab308dea29d1944e021ed. Existing original PNG `work/graphics_text_population_002/decoded/058_061_fe_font_ornate.png` visibly contains individual letter glyphs, not a precomposed Kung Fu Chaos logo. Same font pixels/struct hash appear in global_de/global_fr at their recorded offsets. This atlas is shared across font styles and UI strings, not title-only.
- `loader_en.group -> loader_en.txd`, ISO offset 339585024, JAM member offset 2048, member 0, texture ordinal 2 `load_back`, struct offset 135476, 256 x 256 DXT5. Struct SHA-256 71b1d17bdf233b648c05b8218bb7ee7f4ec5130addfd2548566dd216de6d62cc. Existing PNG `work/graphics_text_population_002/decoded/080_002_load_back.png`. EN/DE/FR versions have identical logo struct and decoded pixels. Existing native evidence `work/graphics_text_population_002/priority_xbe_references.json` places load_back string at XBE file offset 2936944, VA 0x2dbcf0; native reference VA 0x1a11c5 is separate from root-title text construction. Loader timing and all reuse are not runtime-proven here.
- `global_common.txd` rice-paper menu options are 512 x 128 DXT5. Exact instance records are in evidence.json. Full PNG fe_rice_paper3 was inspected and contains a blank paper strip, no logo lettering. fe_bg_swirl_1 was inspected and is plain yellow background artwork. These are backgrounds, not title typography.
- Front-end fe_level_kungfu_* assets are level-selection images, not evidence of a game-title logo. No movie thumbnail is referenced by either mainmenu FES.

## Reproduction and bounds
From project root:
1. `python work/menu_title_asset_context_001/inspect.py`
2. `python work/menu_title_asset_context_001/native_trace.py`

inspect.py re-reads original JAM headers and selected members, verifies extracted file equality, checks original TXD/texture-struct hashes, and matches saved decoded PNG RGBA hashes. It passed for 21 file members and 12 texture instances. The full ISO hash was not recomputed. native_trace.py rechecks the entire original XBE hash and saves 9 native ranges.

No emulator, GUI, playback, input, focus changes or process inspection was used. No original assets, translation files, video mockups, builds or existing reports were edited. No mockup or new image was generated. Rendering appearance and exact post-video timing remain runtime-unobserved; this report identifies the stored menu-title representation and native consumer, not a passed gameplay or localization test. Translating the heading should follow the existing string/font path; changing a whole font atlas solely for this heading would affect shared consumers.

## Existing Korean development selection (read-only follow-up)
`draft_worklist_017` already selects `IDS_MAIN_MENU_TITLE` as **쿵푸 카오스** for development, independently reviewed but not human-approved or release-eligible. Resource006 strings.inf contains that exact assignment. The final ISO005 directory entry at byte 547200 points to global_en.group at ISO byte 3478323200; all 3934208 archive bytes were re-read and matched resource006 SHA-256 b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430. Its embedded strings.inf matches the standalone file exactly. Final ISO full hash 671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f is inherited from prior verification, not recalculated.

`ui_font_requirements_018` records style 0 / FONT_ORNATE, no missing glyphs, modeled width 147 px and height 31 px. These are static metrics, not actual menu display proof. The direct source/native route above independently confirms text rather than an image. Exact entry, offsets, hashes and static profiles are in `development_selection.json`; reproduce with `python work/menu_title_asset_context_001/verify_development_selection.py`. No rebuild or game execution was performed.
