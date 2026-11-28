# Final Cut consumers 001

## Scope and identities

Read-only static inspection of the original revision. No UI, emulator, input, window, save, delete, build, source-asset or translation operation occurred. Only this report, its JSON and its new generator were created. Reproduce with `python workspace/scripts/analyze_finalcut_consumers.py`.

- Source JSON SHA-256: 96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149.
- Original default.xbe SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- JSON: `work/analysis/finalcut_consumers_001.json`. Contains 40 unchanged source records with original bytes and per-line hashes, all exact selected-ID FES references, full surrounding screen tags, binary pointer-search results, and 17 instruction ranges with bytes and offsets. Every contributing FES/TXT hash was checked against the JAM manifest. Scan domain: front_end_en, global_en, global_common FES/TXT. No selected-key TXT occurrence was found in this domain. Other languages and packed/unextracted populations are not covered.

## Saved names are not the success message

`IDS_FC_SAVE_NAME` is exactly `Final Cut ` with ONE trailing U+0020. No exact ASCII/UTF16 key occurrence exists in the XBE search, and there is no selected-domain FES/TXT reference. This is a bounded negative search, not proof that the entry is globally unused. Preserve the trailing space in the unapproved draft unless a separate consumer decision changes that policy.

The inspected active name construction at 0x13a638..0x13a6f4 instead:
1. Converts the selected slot number with radix 10 via 0x208a37, then copies it to a UTF16 buffer (0x13a660..0x13a672).
2. Looks up `IDS_FINAL_CUT_SEPERATOR` (original spelling; source value `.`) at 0x13a68d and appends it with 0x208882.
3. Appends a hardcoded UTF16 U+0020 at VA 0x2eed00.
4. Looks up the name indexed through table 0x35de88 and appends it at 0x13a6f4. The indexing comes from the current game-state fields +0x3c/+0x40; joining every table entry to a stage and every saved-record redisplay remains open.

Thus the verified format is decimal number + separator + space + looked-up name, not `IDS_FC_SAVE_NAME` + number. 0x208882 is proven wide-string concatenation: scans destination to NUL, copies source words including NUL. 0x2088ac is word-for-word copy. No formatting placeholders occur in these localized labels.

`IDS_FC_SAVED_AS` is exactly `Your Final Cut\nhas been saved.` (one literal backslash followed by n). It is a separate keyed text object constructed at 0x13a783..0x13a792, style index 21, after 0x19ed30 returned zero. It does not receive the saved name as a formatting argument. `finalcutsave.fes` declares title `IDS_FC_SAVE_TITLE`, a SAVE widget, and a hidden active backbutton OPTION. Do not infer that the success prose must end in a colon or include a variable.

## Remaining blocks

`IDS_FC_SPACE_REMAINING` is exactly `Blocks Remaining:` with no trailing space. It creates a separate object using style 22 at 0x13a847..0x13a850. The number is another object, constructed from a decimal conversion at 0x13a923..0x13a947; do not append a placeholder to the label.

The count calculation shifts by 14 bits (16 KiB blocks) and compares the computed result to 0xC350 (50000) at 0x13aac1. At or above 50000, the displayed object instead looks up `IDS_FC_BLOCKS_TOP_OUT`, exact source `50000+`, at 0x13aad6..0x13aadb. Below that threshold it goes to decimal conversion. The failed disk-query branch uses -1 before conversion; do not reinterpret that as an intended localized error sentence. No disk API was called by this analysis.

## Empty list, list subtitles and controls

`specialfinalcutsmenu.fes` uses FINALCUTLOAD and source nextscreen `finalcutoptions.fes`. `finalcutsmenudelete.fes` uses FINALCUTLOAD with `deleteonly=true` and no play nextscreen. Both use `IDS_FINALCUT_TITLE`.

`IDS_FINALCUT_NONE` is created through keyed text factory 0x137fd0 at 0x15b508 with style index 14. Its exact source begins `<0.9>\n` and contains three literal newline tokens total. The leading blank line is intentional source structure, not whitespace to trim. The keyed factory passes zero for the constructor's escape-disable argument as already proved in `storage_warning_consumers_001.md`; shared constructor/prefix/newline consumers in `inf_escape_policy_001.md` therefore apply to this initial object. Preserve the leading `<0.9>` and all newline tokens/segment positions under that conservative contract. This is not permission to use arbitrary scale syntax or replace tokens with real LF.

`IDS_FC_SAVED_AS` uses the same keyed factory, so its one newline token is enabled at initial construction too. No later exhaustive alias/writer audit or runtime flag stability is claimed.

At 0x15c670, subtitle selection scans records (stride 0x2c, state byte +0x1c). If any record has that byte zero it returns `IDS_FINALCUT_SUB_PICK`; otherwise it returns `IDS_FINALCUT_SUB_NONE`. This includes zero record count. The live/deleted interpretation is supported by the delete callback setting that byte to one. The strings are alternate list-state guidance, not descriptions of separate modes.

`IDS_BUTTON_DELETE` is dynamically constructed at 0x15b724 (style 12). Its absence as a FES key on the list is not evidence of non-use. The ordinary playback selection path 0x15c6a0 also filters selection field +0x10 == 0 and state byte +0x1c == 0, then calls 0x19ec90 with record+0x140. On zero return it calls 0x185720 and 0x15d370; otherwise it opens a warning via 0x148aa0. Full file loading and shell transition remain unverified.

## Delete confirmation and consequence

`confirmdeletefc.fes` source order:
- First OPTION: IDS_CONFIRM_FC_DELETE_YES / IDS_CONFIRM_FC_DELETE_SUB_YES, nextscreen dummy.
- Second OPTION: IDS_CONFIRM_FC_DELETE_NO / IDS_CONFIRM_FC_DELETE_SUB_NO, nextscreen dummy, active=true.

The title is `Delete Final Cut?`. The Yes subtitle explicitly states `Permanently Delete This Final Cut Forever`; No states `Leave This Final Cut Alone`. No is the source default. The text describes a destructive action on the selected saved Final Cut, not quitting playback or deleting all recordings. Retain this distinction in semantic review.

Dynamic list action at 0x15c7b1 registers callback 0x15c820 and the list object via 0x14bb00, then opens `confirmdeletefc.fes`. Registration stores callback +0x1e8 and context +0x1ec and sets screen type 0x14. Positive handler 0x1510fa..0x151128 checks that type, invokes the first option's virtual slot +0x14, and only when it returns true calls the registered callback. First/last source OPTION list ordering is already proven in `storage_warning_consumers_001.md`.

Callback 0x15c820 jumps to 0x15c830. It filters selected live records, calls 0x1d7929 with `U:\` and record+0x244, and on zero return decrements saved-count +0x1f8 and marks the record +0x1c = 1, followed by list selection/layout updates. This strongly connects the confirmation to saved-record removal. The first-option virtual predicate's exact implementation and the lower file-delete routine are not fully traced here; therefore the Yes/No-to-callback decision is source-supported and partially code-joined, not claimed as exhaustive runtime proof. Physical A/B/X mapping and cancel-button behavior also remain unverified.

## Results, lock and replay pause

All six included battle-results screen variants link `IDS_B_RESULTS_BUTTON_SAVE_FC` and its subtitle to `finalcutsave.fes`, with lock `LOCK_FINALCUTS`. The source lock message `You Already Save It, Dummy` denotes already saved, not insufficient storage. XBE 0x103ae6..0x103b08 binds this lock name to a byte at object+0x8e; successful save at 0x13a76c..0x13a77d sets a +0x8e byte to one. Full object-identity lifetime and lock evaluator are not independently proven here, so do not claim a complete state-machine audit.

Results variants also have view -> finalcutoptions.fes / LEVEL_TO_LAST; deletion-enabled variants have delete -> finalcutsmenudelete.fes. Exact tags and geometries are in JSON, including observed option widths. They are not proven maximum translation capacities.

`global_en/replaypause.fes` has active Resume (`IDS_REPLAY_PAUSE_BUTTON_GO`, matching subtitle) with SHELL_MODE_REPLAY; Quit (`IDS_REPLAY_PAUSE_BUTTON_QUIT`, matching subtitle) has SHELL_MODE_FRONT_END. These are resume current playback and leave playback, not resume combat or delete a saved recording. Full shellmode dispatcher and runtime return destination were not traced.

## Remaining gates

No translated prose was authored or approved. Source geometry and lengths do not establish Korean capacities. Glyph coverage, dynamic-name width, persistence/redisplay, actual asset residency, full button mapping, clipping and runtime branch behavior remain open. This report grants no build or distribution eligibility.

## Source files
- `extracted/jam/front_end_en/battlefinalresults.fes` SHA-256 `1394e8806bfe70a49d797e37a3febe9cbb2ea28b84f148df5385d69d6f2e0b71`.
- `extracted/jam/front_end_en/battlefinalresultsdel.fes` SHA-256 `425dbbd07b7da9e1d9eab1f024f92af8508481a1cb3098207367544b5202980b`.
- `extracted/jam/front_end_en/battleresults.fes` SHA-256 `10c0fd491ffdddd66433c189d189078c2d663539aac0be9a9d951a9b2842f582`.
- `extracted/jam/front_end_en/battleresultsdel.fes` SHA-256 `0a63c46d7a6ed1e51b1b7916ba1732942c16ff690dd1ef72b8c71a844b8d19ba`.
- `extracted/jam/front_end_en/battleresultsdelsd.fes` SHA-256 `88e4dd466e0b24895a8fbc7416eb50549849518c929e36f62694eaad634fb432`.
- `extracted/jam/front_end_en/battleresultssd.fes` SHA-256 `6923c8f071482c51ef398e476b868fc0d5d84b054068c8b8b6f0f5f7f3fd5b33`.
- `extracted/jam/front_end_en/confirmdeletefc.fes` SHA-256 `497738984b72e5ea6b82631e60732777df6ae0b1098dd7d1c3349c48d133342b`.
- `extracted/jam/front_end_en/finalcutoptions.fes` SHA-256 `12991901fb66e75d1acce1fced4b21100572560b6af293062e6529bd2d8ae22f`.
- `extracted/jam/front_end_en/finalcutsave.fes` SHA-256 `ad1c815dd3af3c6995ddd4d326d4d68c8ff222ad11258e34715d5134d0ab9d81`.
- `extracted/jam/front_end_en/finalcutsmenudelete.fes` SHA-256 `751e5400ba1d7ad6213742511bf3cb01945f913ef51f8714b7b3c803df501d86`.
- `extracted/jam/front_end_en/specialfinalcutsmenu.fes` SHA-256 `f39f294f7cbec35d4d9ec090f6263e2013d6580e3b705e147a06c32c3f013c8a`.
- `extracted/jam/global_en/replaypause.fes` SHA-256 `2bd01e6796580c58e3c44fad72fdb789c3dafe6455755b340a5b8a74d67f84cf`.
