# Final Cut dynamic draft independent review 001

## Result
11/11 selected records pass independent identity, original INF byte-slice, token, numeric and trailing-space checks. All 1,115 immutable source records also reproduce their original slices. This is not wording approval or build/distribution eligibility.

**One segment-policy decision remains:** IDS_FINALCUT_NONE preserves complete-message meaning and all controls, but distributes the first source prose segment’s negation into the next Korean segment. This must not be certified as strict semantic-segment equality solely because the control tests pass. Natural Korean syntax is not itself a mistranslation; a reviewed segment/layout policy or revised candidate is needed.

No UI, preview, runtime, game/source/ISO write, draft edit or ledger merge occurred.

## Baselines
- workspace/text/translation/ui_finalcut_dynamic_draft_001.json: `d66d479efb84eecfa673571cd2a150b972a4897411127dc23326a31a398bb599`.
- workspace/text/reports/ui_finalcut_dynamic_001/context.json: `d8a8c3a9e2b617da7e2f43d4189938120b051f31a47177e80e9c7a76485b0713`.
- workspace/text/source/global_en_strings.json: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`.
- work/analysis/finalcut_consumers_001.json: `6bd155aecc63c0e601dfe897499a0d24aadcfaf0c1587b5b9750e8093b4b5ee3`.
- work/analysis/inf_escape_policy_001.json: `6be3569cd547fc030ca3a3fa560e4ca6b954bd79ccd06a206067a629aefc1efa`.

## Per-entry review

### global_en:IDS_FC_SPACE_REMAINING
- Source: "Blocks Remaining:"
- Candidate: "남은 블록:"
- Separate remaining-block label; colon retained; no number or formatter invented. 블록 preserves the storage unit rather than converting it to MB.
- Evidence: XBE 0x13a847..0x13a850 style 22; separate count 0x13a923..0x13a947; threshold 0x13aac1.
- State: needs_human_review; not approved.

### global_en:IDS_FC_SAVED_AS
- Source: "Your Final Cut\\nhas been saved."
- Candidate: "파이널 컷이\\n저장되었습니다."
- Subject segment 파이널 컷이 corresponds to Your Final Cut; completion segment 저장되었습니다. corresponds to has been saved. Omitted explicit Your is ordinary Korean possessive omission, not a change of saved object. No name placeholder or colon.
- Evidence: XBE 0x13a783..0x13a792 style 21; keyed factory 0x137fd0.
- State: needs_human_review; not approved.

### global_en:IDS_FINALCUT_NONE
- Source: "<0.9>\\nYou do not have any Final Cuts\\nsaved. Play a Battle Game, then\\nselect Save Final Cut when done."
- Candidate: "<0.9>\\n파이널 컷이 하나도\\n저장되어 있지 않습니다. 대전을 플레이하고\\n끝나면 파이널 컷 저장을 선택하세요."
- Whole-message meaning is preserved: no saved replay, play Battle Game, then choose Save Final Cut. Strict segment correspondence is not fully resolved: source content segment 1 explicitly negates possession (You do not have any); target segment 1 파이널 컷이 하나도 waits for target segment 2 저장되어 있지 않습니다 to supply negation. This is natural Korean cross-line syntax, not a wrong overall meaning, but token equality cannot approve it under the conservative no-semantic-migration contract. Human judgment must decide a separately reviewed layout/segment policy or a revised wording; do not force unnatural literal prose to satisfy a mechanical checker.
- Evidence: XBE 0x15b508 style 14; prefix 0x136E50; newline 0x1373C2..0x1373CD.
- State: needs_human_judgment; not approved.

### global_en:IDS_FINALCUT_SUB_PICK
- Source: "Watch Or Wipe A Final Cut"
- Candidate: "파이널 컷을 보거나 지워라"
- Viewing and deletion are both retained. Watch/Wipe initial-sound play is lost, and the imperative 지워라 adopts a brusque voice. Both are human quality judgments, not mechanical defects. Alternate list-state subtitle is not proof of two distinct modes.
- Evidence: XBE 0x15c670 record-state selection; list screens specialfinalcutsmenu.fes and finalcutsmenudelete.fes.
- State: needs_human_judgment; not approved.

### global_en:IDS_FINALCUT_SUB_NONE
- Source: "Make Fight Films In The Battle Game"
- Candidate: "대전에서 싸움 영화를 찍어라"
- Battle Game location and filmmaking metaphor are preserved. 싸움 영화 is understandable but colloquially awkward; Fight Films alliteration is not reproduced. 대전 remains provisional nomenclature and 찍어라 a provisional voice, not approved terminology.
- Evidence: XBE 0x15c670 fallback including zero record count.
- State: needs_human_judgment; not approved.

### global_en:IDS_BUTTON_DELETE
- Source: "Delete"
- Candidate: "삭제"
- 삭제 clearly labels deletion of a selected saved Final Cut in the established dynamic-list context. This review does not approve all other consumers of the shared ID or bypass the separate confirmation.
- Evidence: XBE 0x15b724 style 12; callback registration 0x15c7b1 and removal path 0x15c830.
- State: needs_human_review; not approved.

### global_en:IDS_REPLAY_PAUSE_BUTTON_GO
- Source: "Resume Final Cut"
- Candidate: "파이널 컷 계속 보기"
- 계속 보기 conveys resume viewing, not fighting again or restarting the recording. Feature term matches the provisional 파이널 컷 candidate.
- Evidence: extracted/jam/global_en/replaypause.fes: Resume option SHELL_MODE_REPLAY.
- State: needs_human_review; not approved.

### global_en:IDS_REPLAY_PAUSE_SUBTITLE_GO
- Source: "Return To Basking In Glorious Playback Of Last Battle"
- Candidate: "지난 대전의 영광스러운 재생 화면을 다시 만끽해라!"
- Return, enjoyment, exaggerated glory and the last battle replay are present. 영광스러운 재생 화면 is stiff Korean and makes the technical playback noun conspicuous; 지난 대전 denotes the prior battle acceptably in this context. Praise versus irony and imperative intensity remain human decisions.
- Evidence: extracted/jam/global_en/replaypause.fes: Resume subtitle with SHELL_MODE_REPLAY.
- State: needs_human_judgment; not approved.

### global_en:IDS_REPLAY_PAUSE_BUTTON_QUIT
- Source: "Quit Final Cut"
- Candidate: "파이널 컷 끝내기"
- 끝내기 conveys leaving current playback; no deletion or combat loss is claimed. 재생 끝내기 could make the object even clearer, but no functional mistranslation requires an automatic replacement.
- Evidence: extracted/jam/global_en/replaypause.fes: Quit option SHELL_MODE_FRONT_END.
- State: needs_human_review; not approved.

### global_en:IDS_REPLAY_PAUSE_SUBTITLE_QUIT
- Source: "Enough Of Wallowing In The Past"
- Candidate: "지난 일에 빠져 지내는 건 이제 그만!"
- 지난 일에 빠져 지내는 건 이제 그만 preserves the teasing rebuke about dwelling on the past. It does not imply deleting files or undoing progress. Degree of ridicule is a human voice judgment.
- Evidence: extracted/jam/global_en/replaypause.fes: Quit subtitle with SHELL_MODE_FRONT_END.
- State: needs_human_judgment; not approved.

### global_en:IDS_B_RESULTS_SUBTITLE_SAVE_FC
- Source: "This Magnificent Scene Is For Keeping"
- Candidate: "이 멋진 장면은 두고두고 간직해야지!"
- 멋진 장면 and 간직해야지 retain admiration and keeping the scene. 두고두고 adds natural duration emphasis rather than a technical permanence guarantee; the shift to a conversational ending should be reviewed with the subtitle voice. It is not a save-success message.
- Evidence: Six battle-results FES variants: Save option -> finalcutsave.fes with LOCK_FINALCUTS.
- State: needs_human_judgment; not approved.

## Segment details
Saved message: Your Final Cut -> 파이널 컷이; has been saved. -> 저장되었습니다. Subject and saved-result roles stay in their corresponding segments. Explicit possessive omission is a Korean wording judgment. This is not a formatting template.

Empty list: leading <0.9> retained exactly; after removing the prefix, segment 0 is empty in both versions. All three newline tokens are literal U+005C/U+006E pairs, each UTF-16LE 5c006e00. Segment 1 introduces no Final Cuts; segment 2 completes saved status and requests Battle Game; segment 3 requests Save Final Cut when done. Target segment 1 contains 하나도 but puts the negative predicate in segment 2. Overall content and action order remain correct; strict in-segment semantic preservation is unresolved.

The remaining-block label is a separate object from the numeric count. Saved success is a separate object from the stored name. No placeholder or extra colon was added. Stored-name construction at 0x13a638..0x13a6f4 is decimal slot + source dot + hardcoded U+0020 + looked-up name. IDS_FC_SAVE_NAME remains untranslated with one trailing U+0020. 50000+ and the original SEPERATOR key/value remain exact.

## Unselected options and human judgments
- review.finalcut.empty.segment_scope.001: Review and explicitly adopt cross-line syntactic distribution of negation for this wording and consumer, retaining exact controls and blank line. / Request another wording plus independent per-segment and naturalness review. No automatic rearrangement or forced literal rewrite. 
- review.finalcut.resume.voice.001: 지난 대전의 영광스러운 모습을 다시 만끽해라! Less technical Korean noun; playback meaning rests more on the Resume context. Human must judge that tradeoff; not selected.
- review.finalcut.fightfilms.voice.001: 대전에서 액션 영화를 찍어라 More idiomatic film genre, but broader than Fight and does not reproduce alliteration. Human must judge; not selected.

Watch/Wipe sound play, Fight Films alliteration, exaggerated praise/teasing, subtitle endings and candidate system terms require human judgment. No candidate is promoted by reviewer agreement. The original draft remains the single wording source; alternatives above have stable IDs and are not selected.

## Limits
- 파이널 컷 and 블록 are candidates, not approved terms. Prior 21+6 entries do not confer approval.
- Existing eight control tests establish mechanical behavior only; this review did not rerun their original suite.
- No Korean width, glyph coverage, style capacity, persistence, rendering or runtime result is established.
- No draft, source, translation ledger, ISO, UI or preview was changed.
- Saved name remains slot + dot + space + looked-up name, not IDS_FC_SAVE_NAME; source trailing blank and numeric/separator exclusions remain exact.
