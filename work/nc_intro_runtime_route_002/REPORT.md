# nc_intro future runtime route 002

## Result and cheapest next test

The source-declared route is **mainmenu.fes → Ninja Challenge → storydemo.fes → video\nc_intro → storycharacter.fes**. It is not the startup/title movie. The first/default menu option is IDS_MAIN_MENU_BUTTON_STORY, source English label “Ninja Challenge”, command START_GAME_STORY, with nextscreen storydemo.fes. The source has no lock attribute on this option. Its root screen declares A / IDS_BUTTON_SELECT.

The cheapest discriminating future test is to use this ordinary menu option on a separately authorized isolated runtime copy, before creating a new save or playing any level. Let the clip finish, observe character selection, then attempt normal Back to the root menu and select Ninja Challenge again. This tests replay and selection without assuming a one-time intro or resetting progression. No new profile, save deletion, flag edit or forced state is presently justified by the inspected evidence.

This report supplies a concrete candidate route and confirmed static links, NOT a completed runtime route. Actual repeated playback, exact B/back-stack behavior, language/file selection, and any overriding first-play/save conditions remain unverified. If the ordinary route bypasses the clip, stop and record the actual screen/state; do not silently create a new profile or change flags.

## Confirmed static links and bounded code evidence

- Main menu first option: IDS_MAIN_MENU_BUTTON_STORY, command START_GAME_STORY, nextscreen storydemo.fes, active=true. Exact labels above are source labels, not a new verification of the Korean label selected into015. Use the resource ID and first menu position if display wording differs.
- storydemo.fes: SCREEN_TYPE_CHAIN; A / IDS_BUTTON_CONTINUE and B / IDS_BUTTON_BACK. VIDEO has filename video\nc_intro, character-volume=true, 640×360 display, no film effect, and 0.3-second black entrance/exit fades. Its countdownscreen is storycharacter.fes. An invisible active OPTION also names storycharacter.fes.
- storycharacter.fes: title IDS_CHAR_TITLE_SINGLE, source label “Select a Character”; SCREEN_TYPE_CHAR_SELECT, A Select / B Back. Its nextscreen is storydetails.fes. No level play is required merely to reach this screen in the declared route.
- Command comparison at0x14AD63..0x14AD94 matches START_GAME_STORY, allocates0x274 bytes and invokes0x1494B0. That constructor calls base0x149350, assigns vtable0x2EB998 and initializes fields. This bounded constructor path does not consult an intro-seen flag, but this does NOT establish that no other caller/transition path has one.
- SCREEN_TYPE_CHAIN maps to numeric4 at0x14FB3D..0x14FB59. On widget completion,0x14C940 calls virtual+0x28; VIDEO predicate0x139AA0 tests its+0xF4 finish flag. For a nonempty countdownscreen and no alternate+0xAC destination,0x14C9D4 copies widget+0x8C into screen+0x11C. Type4 takes the ordinary transition branch, sets screen transition flags and invokes0x151DA0. The VIDEO FES destination therefore connects to the existing completion transition.
- VIDEO draw0x13A0D0 calls movie0x1D06E0 and marks+0xF4 if it returns false. Prior source evidence shows both clean terminal and error terminal paths can produce completion; a transition alone does not prove successful decoding.
- An exact storydemo.fes comparison also exists in0x147A50..0x147C01, grouping it with several other screens and setting screen+0x220/+0x221 before0x14CF10. This is not evidence of a persistent seen-intro flag. The outer call context and user-input semantics of this branch were not established here.
- Existing VIDEO initialization and destruction allocate/init and tear down the movie per VIDEO object. This supports a fresh-object playback route but does not prove the screen is recreated on every ordinary reentry.

Ten complete, byte-accounted instruction ranges, source offsets, raw bytes and hashes are frozen in evidence.json. None overlaps the cumulative014 expected writes. That is plan nonintersection, not a fresh exact014/015 executable hash. The builder/independent verifier must bind the route to the final015 executable and unchanged FES structure. No unbounded xref or whole-program absence claim is made.

## Once-only, progression and skip status

**Known:** The inspected FES route exposes Ninja Challenge directly from the main menu, without a lock attribute or a declared intro-seen/save condition. Natural completion and the active A option both declare character selection. This is positive route evidence.

**Unknown:** Whether an outer consumer overrides the route for a particular existing save/profile; whether first versus later selection differs; whether Back from character selection skips the chain screen or revisits it; whether B during the movie returns to the root menu or another history entry; and exact input acceptance during fades. Neither the filename nc_intro nor SCREEN_TYPE_CHAIN proves once-only behavior. The source has not established a need for a new save.

**Future ordinary controls:** At the root menu select the first Ninja Challenge option with A. For the first run provide no input until completion. Later, on a successful reentry, A is the declared Continue-to-character-selection action. Test B separately and record the actual destination rather than assuming it. No input was sent in this task.

## Storage → lookup → playback boundary

The approved native payload is video/nc_intro_en.wmv, 12,248,429 bytes, SHA2560f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39. The authoritative approval selection is workspace/text/translation/nc_intro_user_approval_001.json, SHA25638be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0. Approved review MP4 version2 SHA256f9b1c2d449a497ed36b0ac4b52ef7ab91501ab246465297c98f495e13d4504bd is a visual review artifact, not the decoder input.

015 is being built separately through append relocation. Its final filename/hash, file-table location/length and rebuilt member hash must come from the completed builder plus independent verifier; this report does not invent or freeze an unfinished015 identity.014 remains prior development artifact SHA2560be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307, with runtime NOT_RUN. Historical008 observations do not verify014 or015.

The established source movie initializer0x1D0140 forms %s%s_%s.wmv, probes language choices then en fallback, and calls the filename decoder factory. Reader0x285444 opens the supplied filename, queries the opened handle's current size and bounds reads against that size. No source-sector or old-size constant is required on that bounded path. Append relocation must therefore preserve filesystem lookup and expose the new logical size, rather than retain the old extent. The old loader report's in-place recommendation was for its earlier smaller candidate and is superseded by this payload's size/015 relocation, not by a new code path.

Actual selected language/path remains a runtime boundary. Seeing Korean baked-in captions is strong visible evidence of the new video, but still record exact ISO identity and selected environment. Source audio is copied exactly in offline verification; new WMV2 extradata, ASF preroll, packet count, duration and bitrate metadata differ. FFmpeg/PyAV acceptance is not native player, buffer or EOF compatibility.

## Existing HDD/cache knowledge, reports only

No HDD, frozen HDD, EEPROM, save data, runtime process or UI was opened here.

work/cache_excluded_hdd_001/REPORT.md covers removal of three stale direct root group files: global_en.group, loader_en.group and front_end_en.group. work/exit_cache_baseline_check_001/REPORT.md combines six named group/level-file checks and explicitly limits them to those filenames and the established group/level selector. Neither report covers video/nc_intro_en.wmv, a video subdirectory, localized movie alternatives, movie selected-path identity or the filename passed at runtime to the WMV decoder. Therefore “cache excluded” is not proof this video is cache-clean or selected from015.

The loader trace directly opens a generated movie filename, but its prefix/language globals and runtime path must not be conflated with the separately traced group/level cache selector. Do not delete caches, copy disks or inspect saves as part of this report. If future verification needs a runtime copy or new save/profile, the parent must obtain the applicable authorization first. Never run the immutable frozen baseline writable.

## Future runtime checklist, not executed

1. **Identity and isolation:** After authorization, use a separately prepared isolated environment. Record015 filename/full hash and independently resolved video member length/hash. Record runtime configuration and language without exposing credentials. Start before movie lookup/loading, not from a post-load state captured under008/014. Do not touch original/live HDD or EEPROM. No baseline copy is authorized by this report itself.
2. **Menu entry:** Observe mainmenu.fes; choose IDS_MAIN_MENU_BUTTON_STORY / source “Ninja Challenge”, first/default option, A. Record any redirect, warning, unlock or save condition before proceeding. Confirm it is nc_intro, not video\intro or the paused title movie.
3. **Initial picture/audio:** Let the entrance fade complete without skip. Confirm moving picture, intelligible original speech and first Korean card. Source640×368 is displayed640×360; check clipping and legibility in that actual viewport. First card visible frames3..110, actual PTS0.100..3.670s; the fade may affect its first visible pixels.
4. **All nine cards:** Use the frozen timeline below. Check each onset, clearance/gap, two-line readability and audio alignment, particularly2→3a,3a→3b,3b clearance and4→5→6. Use media PTS as expected relative anchors, not a promise that UI-enter wall time equals PTS0.
5. **Late black background:** Source pictures end around18.184s; candidate appends black-background frames from18.218s through23.090s. Card6 continues over black, followed by7 and8. Do not mistake intended black for a crash. Hear the entire final spoken line, see final approved caption, then clear it. Audio ends23.079955s offline. Do not skip or classify EOF from nominal ASF23.405s or these offline ends alone.
6. **Natural completion:** Allow automatic transition. Record final audio drain, fade and actual destination; expected storycharacter.fes / IDS_CHAR_TITLE_SINGLE / source “Select a Character”. No hang, decoder error, early tail cutoff, repeated audio, frozen stale caption or unwanted return to root. An early transition is not a pass just because a destination screen appears.
7. **Reentry and skip:** Use ordinary B/Back from character selection and observe where it goes; do not assume root. If the normal menu permits it, select Ninja Challenge again and confirm first picture/audio/caption restart. Test A during a middle cue on a later run, expecting the declared character-selection destination, and verify immediate audio/caption cleanup. Test B separately if authorized; record destination as an unresolved behavior. A missing replay or unexpected redirect requires evidence, not a save/flag reset.
8. **Unaffected route:** Use main-menu IDS_MAIN_MENU_BUTTON_OPTIONS / source “Game Options” → gameoptions.fes, inspect ordinary menu rendering and Back response without changing settings. This is enough for a neighboring menu regression in this scope. No unrelated title/trailer playback is requested; the title movie remains paused/out of scope.

Approved media-PTS intervals (end exclusive), with decoded candidate frame ranges:

- 1:0.092993–3.700, frames3–110. 세계 최고의 감독이 오늘 너희를 왜 불렀는지 궁금하겠지?
- 2:3.806–8.046, frames115–241. 멍청한 연기자들아! 오늘은 쿵푸 카오스를 찍을 거다!
- 3a:8.080–11.000, frames243–329. 주인공은 수수께끼의 닌자 일족과 싸우고,
- 3b:11.000–13.900, frames330–416. 수많은 이들이 고통 속에 그림 같은 최후를 맞을 거다!
- 4:14.506009–17.000, frames435–509. 멍하니 서 있지 말고 연기를 시작해!
- 5:17.066122–17.767664, frames512–532. 라이트!
- 6:17.807664–19.300, frames534–578. 카메라!
- 7:19.463764–20.800, frames584–623. 아니, 아니, 아니, 아니!
- 8:20.846–22.846, frames625–684. 불을 켜라는 말이야, 멍청아!

3a/3b switch is frames329/330 (10.978/11.011s), and3b is removed by frame417. Evidence.json contains all exact actual first/last PTS. Observe captionless gaps and the final clear tail as well as the captions.

## Evidence and reproducibility

- work/nc_intro_runtime_route_002/evidence.json: frozen FES text, equality of extracted source and reader copies, hashes, exact source labels, ten bounded code ranges,014 expected-write nonintersection and authoritative approved cards.
- work/video_subtitle_path_001/REPORT.md and evidence.json: VIDEO construction, movie clock, completion, ownership and teardown; does not prove controller dispatch.
- work/nc_intro_insertion_preflight_001/loader/REPORT.md and evidence.json: filename/handle/current-size/read chain.
- work/remaining_text_population_001/readers/front_end_en.group__mainmenu.fes, storydemo.fes, storycharacter.fes, storydetails.fes and gameoptions.fes (each prefixed front_end_en.group__). Exact source copies under extracted/jam/front_end_en/ were compared equal.
- workspace/text/translation/nc_intro_user_approval_001.json: authoritative nine captions, timings and approved media identities; historical false-approval statements in earlier reports remain historical.
- work/nc_intro_complete_wmv_diagnostic_002/REPORT.md: audio preservation, held black, codec/container differences and offline-only scope.

From project root: python -B work/nc_intro_runtime_route_002/collect.py --check. This rereads only the enumerated source/evidence files, not any ISO/HDD or runtime, and checks evidence.json byte-for-byte. A preliminary range-end assertion was corrected before evidence creation; final checks pass. Only this new directory was written. No denied action, pending external action or uncertain external side effect occurred. Runtime remains NOT_RUN; this is not a release pass.
