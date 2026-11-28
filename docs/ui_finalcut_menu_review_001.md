# Final Cut menu independent review 001

Status: review complete, no human approval. Draft and source unchanged.

## Result
21 entries; 230 mechanical checks passed; 0 failed.

The separate playlist/song controls, delete polarity and permanence are preserved. Human decisions remain for Final Cut terminology, informal menu voice, editing-room imagery and mocking intensity. No entry is approved or distribution-eligible.

## Evidence scope
36 referenced FES files / 96 references across de/en/fr, including 12 English FES files / 32 English references. The language variants are structural corroboration, not 36 distinct gameplay paths.

Direct source bytes, source IDs/offsets/lengths/line hashes, every recorded raw FES tag and attribute, numeric payload absence, trailing-space absence and six shared settings expressions were checked. The canonical ledger is still entirely blank. No build-selection or ISO integrity audit is claimed beyond the draft flags and no-write scope.

Draft SHA-256: 2d5deff99e7266a1e5aeb887747d0b29deeda2f1a6d04f2f866182dd44868446
Context SHA-256: c405a360e1b29905d327cb6601a654b08032aff193f38dcc51142f2d305629f9

## High-impact details
- confirmdeletefc.fes line 4 pairs Yes with permanent deletion; line 6 pairs No with leave-alone and uniquely marks active="true". This is static default intent, not observed runtime focus or deletion behavior. Both use nextscreen="dummy"; FES alone does not prove the operation handler.
- finalcutoptions.fes lines 12/14 use SOUNDTRACK and SOUNDTRACKSONG with SOUND_AREA_REPLAY. Do not merge playlist and song.
- LOCK_FINALCUTS is a lock attribute on the results save OPTION, not its normal subtitle. Runtime display condition remains outside this review.
- No FES width/height or UTF-16 character count is treated as confirmed Hangul capacity.

## Per-entry review

### global_en:IDS_FINALCUT_VOLUME_MUSIC
- Source: Music Volume
- Candidate: 음악 음량
- Finding: no_specific_issue
Music loudness, not soundtrack selection. ReplayMusicVolume/TYPE_VOLUME matches the candidate.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:4 TOGGLE.text

### global_en:IDS_FINALCUT_VOLUME_EFFECTS
- Source: Sound Effects Volume
- Candidate: 효과음 음량
- Finding: no_specific_issue
Sound-effect loudness matches ReplaySoundEffectsVolume/TYPE_VOLUME.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:6 TOGGLE.text

### global_en:IDS_FINALCUT_VOLUME_CHAR
- Source: Character Voice Volume
- Candidate: 캐릭터 목소리 음량
- Finding: no_specific_issue
Character voice loudness matches ReplayCharacterVolume/TYPE_VOLUME.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:8 TOGGLE.text

### global_en:IDS_FINALCUT_SUBTITLE_CHAR
- Source: Power Voice Or Puny Voice
- Candidate: 우렁찬 목소리? 가냘픈 목소리?
- Finding: voice_decision
Power/Puny contrasts strong and weak voice. 우렁찬/가냘픈 conveys loud versus thin/delicate rather than an exact weakness insult; consistent with the existing settings candidate, not approved.
- Option, not an edit: Compare 가냘픈 목소리 with 힘없는 목소리 for Puny; decide the same scope jointly with sound settings.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:8 TOGGLE.subtitle

### global_en:IDS_FINALCUT_SUBTITLE_DIRECTOR
- Source: Director Whisper Or Scream
- Candidate: 감독의 속삭임? 아니면 고함?
- Finding: voice_decision
Whisper/Scream is retained. The FES property ReplayAngWuVolume is not evidence approving a character name or assigning all menu speech to that person.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:10 TOGGLE.subtitle

### global_en:IDS_FINALCUT_OPTION_STRACK
- Source: Soundtrack
- Candidate: 사운드트랙
- Finding: term_decision
SOUNDTRACK is the playlist-level control; shared 사운드트랙 wording matches sound settings. The subtitle carries the list distinction.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:12 SOUNDTRACK.text

### global_en:IDS_FINALCUT_SUBTITLE_STRACK
- Source: Choose Music Playlist For Backgrounds
- Candidate: 배경 음악 재생 목록을 골라라!
- Finding: voice_decision
Explicit 재생 목록 preserves Playlist; imperative 골라라 is a tone choice. No custom soundtrack availability is promised.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:12 SOUNDTRACK.subtitle

### global_en:IDS_FINALCUT_OPTION_TUNE
- Source: Soundtrack Tune
- Candidate: 사운드트랙 곡
- Finding: term_decision
SOUNDTRACKSONG makes this an individual song control, not a duplicate playlist selector. 곡 is faithful.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:14 SOUNDTRACKSONG.text

### global_en:IDS_FINALCUT_SUBTITLE_TUNE
- Source: Choose Music Song For Backgrounds
- Candidate: 배경에 깔 음악 한 곡을 골라라!
- Finding: voice_decision
한 곡 preserves singular song and separates it from the playlist. 깔 is colloquial background-music phrasing, not a shuffle or repeat promise.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:14 SOUNDTRACKSONG.subtitle

### global_en:IDS_FINALCUT_OPTIONS_TITLE
- Source: Final Cut
- Candidate: 파이널 컷
- Finding: term_decision
Final Cut is a feature/title candidate only; the label does not need to add 설정 absent from this source title.
- English source: extracted/jam/front_end_en/finalcutoptions.fes:2 SCREEN.title

### global_en:IDS_FC_SAVE_TITLE
- Source: Final Cut Saved
- Candidate: 파이널 컷 저장 완료
- Finding: no_specific_issue
Saved expresses completed state. 저장 완료 preserves it; this title and the SAVE tag do not verify disk-write success.
- English source: extracted/jam/front_end_en/finalcutsave.fes:2 SCREEN.title

### global_en:IDS_SPECAIL_BUTTON_FIANL_CUT
- Source: Final Cuts
- Candidate: 파이널 컷
- Finding: term_decision
Plural Final Cuts is represented as a Korean category label. Original SPECAIL/FIANL spelling remains protected.
- English source: extracted/jam/front_end_en/specialfeatures.fes:6 OPTION.text

### global_en:IDS_SPECIAL_SUBTITLE_FINAL_CUT
- Source: Watch Editing Room Footage Of Your Lousy Performances
- Candidate: 네 형편없는 활약을 담은 편집실 영상을 감상해라!
- Finding: human_semantic_voice_decision
Lousy performances is directed at the player. 형편없는 활약 preserves the mockery. Editing Room Footage is film-editing imagery; 편집실 영상 may sound like a recording of the room rather than footage in the editing room. The source does not prove deleted scenes or outtakes.
- Option, not an edit: Consider 네 형편없는 활약이 담긴 영상을 편집실에서 감상해라! only as an adaptation that relocates the viewing to the room, not as an established correction.
- Option, not an edit: Alternatively retain 편집실 영상 and ask a human to judge whether the film-making metaphor is clear in context. Do not substitute 삭제 장면 or NG 영상 without evidence.
- English source: extracted/jam/front_end_en/specialfeatures.fes:6 OPTION.subtitle

### global_en:IDS_FINALCUT_TITLE
- Source: Final Cuts
- Candidate: 파이널 컷
- Finding: term_decision
Plural collection title can use the same Korean category term. Listing and delete-list screens share the ID; this does not establish all their runtime paths.
- English source: extracted/jam/front_end_en/finalcutsmenudelete.fes:3 SCREEN.title, extracted/jam/front_end_en/specialfinalcutsmenu.fes:3 SCREEN.title

### global_en:IDS_CONFIRM_FC_DELETE_TITLE
- Source: Delete Final Cut?
- Candidate: 파이널 컷을 삭제할까?
- Finding: human_high_impact_decision
Question remains a delete prompt, not a save/overwrite prompt. 삭제할까 is informal and must match the chosen menu voice.
- Option, not an edit: Compare 파이널 컷을 삭제할까요? only if a polite confirmation register is chosen; do not change silently.
- English source: extracted/jam/front_end_en/confirmdeletefc.fes:2 SCREEN.title

### global_en:IDS_CONFIRM_FC_DELETE_YES
- Source: Yes
- Candidate: 예
- Finding: no_specific_issue
Yes is connected to the permanent-delete subtitle, no polarity reversal.
- English source: extracted/jam/front_end_en/confirmdeletefc.fes:4 OPTION.text

### global_en:IDS_CONFIRM_FC_DELETE_NO
- Source: No
- Candidate: 아니요
- Finding: no_specific_issue
No is connected to leave-alone subtitle and is the only OPTION with active=true in the FES.
- English source: extracted/jam/front_end_en/confirmdeletefc.fes:6 OPTION.text

### global_en:IDS_CONFIRM_FC_DELETE_SUB_YES
- Source: Permanently Delete This Final Cut Forever
- Candidate: 이 파이널 컷을 완전히, 영원히 삭제한다!
- Finding: human_high_impact_decision
This target and permanence are explicit. 완전히, 영원히 retains the emphatic redundancy. It does not add a claim that all Final Cuts are deleted.
- Option, not an edit: Compare 이 파이널 컷을 영구히 삭제한다! as a less repetitive option, with explicit human judgment about losing Forever emphasis.
- English source: extracted/jam/front_end_en/confirmdeletefc.fes:4 OPTION.subtitle

### global_en:IDS_CONFIRM_FC_DELETE_SUB_NO
- Source: Leave This Final Cut Alone
- Candidate: 이 파이널 컷은 그대로 둔다
- Finding: no_specific_issue
Leave this Final Cut alone is accurately a no-change choice, not a different deletion scope.
- English source: extracted/jam/front_end_en/confirmdeletefc.fes:6 OPTION.subtitle

### global_en:IDS_B_RESULTS_BUTTON_SAVE_FC
- Source: Save Final Cut
- Candidate: 파이널 컷 저장
- Finding: no_specific_issue
Save action stays distinct from the saved-state title. Six English results FES files link the same label; runtime success is unverified.
- English source: extracted/jam/front_end_en/battlefinalresults.fes:11 OPTION.text, extracted/jam/front_end_en/battlefinalresultsdel.fes:11 OPTION.text, extracted/jam/front_end_en/battleresults.fes:11 OPTION.text, extracted/jam/front_end_en/battleresultsdel.fes:11 OPTION.text, extracted/jam/front_end_en/battleresultsdelsd.fes:11 OPTION.text, extracted/jam/front_end_en/battleresultssd.fes:11 OPTION.text

### global_en:LOCK_FINALCUTS
- Source: You Already Save It, Dummy
- Candidate: 이미 저장했잖아, 바보야!
- Finding: human_voice_decision
Already and Dummy are retained. 바보야 is direct mockery; acceptable insult strength needs human approval. No named speaker is established. This is a lock attribute on the save OPTION, not the ordinary subtitle.
- Option, not an edit: Compare 이미 저장했잖아, 이 바보야! only as a stronger option; current wording is the less intensified candidate. Do not soften or intensify automatically.
- English source: extracted/jam/front_end_en/battlefinalresults.fes:11 OPTION.lock, extracted/jam/front_end_en/battlefinalresultsdel.fes:11 OPTION.lock, extracted/jam/front_end_en/battleresults.fes:11 OPTION.lock, extracted/jam/front_end_en/battleresultsdel.fes:11 OPTION.lock, extracted/jam/front_end_en/battleresultsdelsd.fes:11 OPTION.lock, extracted/jam/front_end_en/battleresultssd.fes:11 OPTION.lock

## Boundaries
- No draft, original, canonical ledger, ISO or UI was modified.
- FES active=true indicates declarative initial-active intent, not tested runtime focus.
- No glyph, layout, storage, playback, deletion or runtime validation.
- No approved terminology or voice. All semantic options require human judgment.
- Token-free applies to these lexical strings only, not a resolved grammar for the entire corpus.
