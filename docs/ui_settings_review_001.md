# Settings UI independent review 001

Status: review only, no approvals; source and drafts unchanged.

## Result
28 authored candidates reviewed; 2 reused labels resolved; 5 deferred entries left unfilled. All 35 IDs accounted for. 125 mechanical checks passed. No approved terms or voice decisions exist.

## Highest-priority decisions
- Resolve first-person 내 versus player-directed imperatives in the two menu subtitles, especially 내 방식대로 즐겨라.
- Choose acceptable Control/Controller wordplay loss and teasing register; do not infer a named speaker from FES.
- Gameplay leads to Global Options. 게임 방식 and 공통 설정 need joint navigation review, not blind uniform replacement.
- Zoom is an allow toggle; Cool Cam function remains unproven. Transliteration does not settle behavior.
- Auto Block wording adds no unsupported mechanical promise; block terminology and taunting register remain human decisions.

## Evidence and integrity
- Draft SHA-256: 8fc43be0376999e912981dee9a8dcd95e9f0193ab1d0ff53be537b7af7868798
- Context SHA-256: 7e3457795c70d01feb84a917b38b511ac333f16b113248bfad7a804551cb0c9e
- Source baseline SHA-256: 96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149
- Original strings.inf SHA-256: 7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441
- All 28 source raw lines, offsets, sizes and SHA-256 values match the immutable extraction and original bytes. Every recorded FES reference matches its exact source line.
- Four FES file hashes match context. All 28 source/candidate strings are token-free under direct lexical inspection: printable ASCII source prose, no markers, escapes, markup, controls or numeric payloads. This is not a claim that control syntax elsewhere is understood.
- FES geometry and character counts do not establish Hangul rendering capacity. Screen definitions are not runtime screenshots.

## Per-entry independent review

### global_en:IDS_OPTIONS_TITLE
- Source: Game Options
- Candidate: 게임 설정
- Finding: no_specific_issue
Top-level Game Options is faithfully identified. This does not approve the shared Options terminology.

### global_en:IDS_OPTIONS_BUTTON_SOUND
- Source: Sound
- Candidate: 음향
- Finding: no_specific_issue
Sound is a category, distinct from numeric volume controls. 음향 is coherent with 음향 설정.

### global_en:IDS_OPTIONS_SUBTITLE_SOUND
- Source: Make Your Sound Better Sound For You
- Candidate: 내 귀에 더 잘 맞는 소리로!
- Finding: human_wordplay_decision
The source repeats Sound and addresses You. The candidate changes address to first-person 내 and smooths the conspicuous repetition. Better-suited listening is preserved, but comic awkwardness is lost. The speaker is not established by FES.
- Option / next evidence: Choose whether intentional awkwardness or natural Korean is the voice target.
- Option / next evidence: Consider 네 귀에 맞는 소리로! if direct second-person address is chosen.

### global_en:IDS_OPTIONS_BUTTON_CONTROL
- Source: Controller
- Candidate: 컨트롤러
- Finding: term_decision
Controller is hardware here, not a generic Controls menu. 컨트롤러 is an accurate candidate, not approved terminology.

### global_en:IDS_OPTIONS_SUBTITLE_CONTROL
- Source: Take Control Of Your Controller
- Candidate: 컨트롤러의 주도권을 잡아라!
- Finding: human_wordplay_decision
Take Control / Controller is a lexical joke about mastering or configuring hardware. 주도권 retains mastery but loses the repeated root. 컨트롤러의 주도권 can also sound like taking away the device’s own initiative. No functional error established.
- Option / next evidence: Compare current wording with 컨트롤러를 네 뜻대로!; neither reproduces the English root joke.
- Option / next evidence: Human choice must cover acceptable wordplay loss and address register.

### global_en:IDS_OPTIONS_BUTTON_GAMEPLAY
- Source: Gameplay
- Candidate: 게임 방식
- Finding: navigation_decision
Gameplay opens gameglobaloptions.fes, whose entries are camera, film effect and director controls. 게임 방식 may suggest rules or game modes more strongly than this screen supports. Do not replace it with a rule-setting claim.
- Option / next evidence: Evaluate 게임플레이 as the category, paired with 공통 설정 as the original unequal title.
- Option / next evidence: A harmonized label/title would be an explicit adaptation, not an automatic correction.

### global_en:IDS_OPTIONS_SUBTITLE_GAMEPLAY
- Source: Gameplay Your Own Ways
- Candidate: 내 방식대로 즐겨라!
- Finding: human_voice_decision
Own Ways is player-directed. 내 방식대로 즐겨라 combines first-person 내 with a second-person imperative, shifting whose way is meant. The source is playful and grammatically unusual, but does not establish a Korean first-person speaker.
- Option / next evidence: Consider 네 방식대로 즐겨라! or 나만의 방식으로! depending on the approved voice.

### global_en:IDS_SOUND_TITLE
- Source: Sound Options
- Candidate: 음향 설정
- Finding: no_specific_issue
Sound Options is coherently rendered as 음향 설정, distinct from 음량.

### global_en:IDS_BUTTON_SAVE
- Source: Save
- Candidate: 저장
- Finding: no_specific_issue
A-button label Save on sound/controller/global screens is preserved as 저장. FES alone does not establish when persistence reaches storage.

### global_en:IDS_BUTTON_CANCEL
- Source: Cancel
- Candidate: 취소
- Finding: no_specific_issue
B-button Cancel is preserved as 취소. Do not merge with reused Back: the source distinguishes them.

### global_en:IDS_SOUND_VOLUME_MUSIC
- Source: Music Volume
- Candidate: 음악 음량
- Finding: no_specific_issue
TYPE_VOLUME/MusicVolume confirms music loudness; 음악 음량 is precise. No value range is inferred.

### global_en:IDS_SOUND_VOLUME_EFFECTS
- Source: Sound Effects Volume
- Candidate: 효과음 음량
- Finding: no_specific_issue
TYPE_VOLUME/SoundEffectsVolume confirms effects loudness; 효과음 음량 preserves the distinction.

### global_en:IDS_SOUND_VOLUME_CHAR
- Source: Character Voice Volume
- Candidate: 캐릭터 목소리 음량
- Finding: style_option
TYPE_VOLUME/CharacterVolume confirms voice loudness. 캐릭터 목소리 음량 is accurate but somewhat lengthy; length alone is not a defect or capacity failure.
- Option / next evidence: 캐릭터 음성 음량 is an optional consistent UI register, not a required shortening.

### global_en:IDS_SOUND_SUBTITLE_CHAR
- Source: Power Voice Or Puny Voice
- Candidate: 우렁찬 목소리? 가냘픈 목소리?
- Finding: human_voice_decision
Power/Puny is a teasing strong/feeble contrast attached to voice volume. 우렁찬/가냘픈 is intelligible but shifts feebleness toward thin or delicate timbre, and weakens the jab. It must not imply a voice-type selector.
- Option / next evidence: Compare 우렁찬 목소리? 힘없는 목소리? for strength contrast; preserve volume-control context.

### global_en:IDS_SOUND_SUBTITLE_DIRECTOR
- Source: Director Whisper Or Scream
- Candidate: 감독의 속삭임? 아니면 고함?
- Finding: no_specific_issue
Whisper/Scream contrast survives as 속삭임/고함. 감독 is explicit in source and does not require guessing Shao Ting spelling. Grammatical noun contrast is suitable; character voice identity remains unapproved.

### global_en:IDS_SOUND_OPTION_SOUNDTRACK
- Source: Soundtrack
- Candidate: 사운드트랙
- Finding: term_decision
SOUNDTRACK widget with SOUND_AREA_GAME supports a game music selection label. 사운드트랙 is a recognizable candidate, but no supported track origin or custom-music feature is proven here.

### global_en:IDS_SOUND_SUBTITLE_SOUNDTRACK
- Source: Find Tunes You Like For Backgrounds
- Candidate: 배경에 깔고 싶은 음악을 골라라!
- Finding: no_specific_issue
Find tunes you like for backgrounds reasonably becomes choosing background music. 골라라 adds no unsupported import or playback promise.

### global_en:IDS_CONTROLLER_TITLE
- Source: Controller Setup
- Candidate: 컨트롤러 설정
- Finding: term_decision
Controller Setup matches per-pad configuration, vibration and auto-block. 컨트롤러 설정 is coherent with hardware menu wording.

### global_en:CONTROLLER_CONFIG_TITLE
- Source: Configuration
- Candidate: 버튼 배치
- Finding: no_specific_issue
Configuration could be vague in isolation, but SPECIAL_CONTROL_CONFIG and adjacent Button Settings subtitle establish button layouts. 버튼 배치 is justified by local context.

### global_en:CONTROLLER_SUB_CONFIG
- Source: You Like One Set Of Button Settings Over Another?
- Candidate: 다른 버튼 배치가 더 마음에 드나?
- Finding: no_specific_issue
Preference for one layout over another is preserved. 다른 points to an alternative without asserting that any particular layout is superior.

### global_en:CONTROLLER_VIBRATION_TITLE
- Source: Vibration
- Candidate: 진동
- Finding: no_specific_issue
Pad*VibrationOn and SPECIAL_RUMBLE directly support 진동. No intensity slider is asserted.

### global_en:CONTROLLER_SUB_VIB
- Source: You Want Controller To Vibrate! Admit It!
- Candidate: 컨트롤러가 진동하길 바라잖아! 인정해!
- Finding: human_voice_decision
Admit It teasing is preserved. 바라잖아/인정해 is informal, while neighboring 드나/셈인가/잡아라 uses a different mock-authoritative cadence. This is a human voice consistency choice, not an automatic grammar defect.

### global_en:CONTROLLER_AUTOBLOCK_TITLE
- Source: Auto Block
- Candidate: 자동 방어
- Finding: term_decision
Pad*AutoBlockOn supports an automatic block toggle. 자동 방어 is plausible but broader than block; compare corpus usage of block/guard before approval.
- Option / next evidence: 자동 막기 is another terminology option if blocking must be distinguished from other defense actions.

### global_en:CONTROLLER_SUB_BLOCK
- Source: You Want To Be Lazy, Let Controller Do Your Blocking?
- Candidate: 귀찮다고 컨트롤러에 방어를 맡길 셈인가?
- Finding: human_voice_decision
Lazy and letting the controller block are retained as a mocking question. 귀찮다고 shifts laziness toward annoyance and 셈인가 adds a stern edge. The candidate adds no button, timing, damage, success-rate or movement instruction. Controller agency is already in the source, not evidence that hardware itself implements defense.
- Option / next evidence: Retain as a voice candidate; do not expand into guaranteed automatic defense or an input instruction without consumer/gameplay evidence.

### global_en:IDS_GLOBAL_TITLE
- Source: Global Options
- Candidate: 공통 설정
- Finding: navigation_decision
Global Options plausibly means common settings rather than per-pad settings. 공통 설정 avoids claiming that every option applies in every mode, especially because one source label names Ninja Challenge. The preceding Gameplay label remains an intentional source distinction.
- Option / next evidence: Compare 공통 설정 and 전체 설정 only after defining scope; do not infer all-mode effect from Global.

### global_en:IDS_ZOOM_CAMERA_TITLE
- Source: Zoom Camera
- Candidate: 카메라 확대
- Finding: meaning_open
AllowCameraZoom establishes an enable/disable toggle, not a zoom command or magnification slider. 카메라 확대 can be read as a command or zoom-in only; the amount, trigger and zoom-out behavior remain unknown.
- Option / next evidence: 카메라 줌 better retains zoom as a feature label.
- Option / next evidence: 카메라 확대 허용 clarifies enabling but still narrows zoom to enlargement; verify behavior before selecting.

### global_en:FILM_EFFECT_TITLE
- Source: Kung Fu Film Effect
- Candidate: 쿵푸 영화 효과
- Finding: no_specific_issue
KungFuFilmSimulator and original Film Effect support 쿵푸 영화 효과. No grain, monochrome, damage or filter specifics are added. The locked prerequisite remains deferred separately.

### global_en:COOL_CAMERA_TITLE
- Source: Ninja Challenge Cool Cam
- Candidate: 닌자 챌린지 쿨 캠
- Finding: meaning_open
Ninja Challenge Cool Cam is a named feature and mode scope. 닌자 챌린지 쿨 캠 conservatively preserves an opaque name but explains no function. CoolCamera alone cannot establish dramatic cuts, slow motion, replay or cinematic behavior. Mode spelling also needs the related decision.
- Option / next evidence: Keep as an unapproved identifying candidate pending target behavior or primary-source evidence.
- Option / next evidence: Do not promote a descriptive replacement such as 연출 카메라 until that meaning is established.

## Reused labels

- global_en:IDS_BUTTON_SELECT: Select → 선택; resolves to ui-title-menu-draft-001:global_en:IDS_BUTTON_SELECT.
  Source draft: workspace/text/translation/ui_title_menu_draft_001.json; SHA-256 7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f. Unapproved.

- global_en:IDS_BUTTON_BACK: Back → 뒤로; resolves to ui-battle-flow-draft-001:global_en:IDS_BUTTON_BACK.
  Source draft: workspace/text/translation/ui_battle_flow_draft_001.json; SHA-256 497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3. Unapproved.

Select/선택 is the positive navigation label on gameoptions.fes; Back/뒤로 is the negative navigation label. Save/저장 and Cancel/취소 on child screens are distinct actions and must not be collapsed into these reused terms.

## Deferred: do not fill

- global_en:IDS_SOUND_SUBTITLE_MUSIC — Music Loudly Good Or Bad
  Unusual Good Or Bad wording has unresolved semantics; TYPE_VOLUME does not decide intended joke.

- global_en:IDS_SOUND_SUBTITLE_EFFECTS — Sound Effects Loudly Good Or Bad
  Same unresolved Good Or Bad wording as music; leave as a paired meaning question.

- global_en:IDS_SOUND_VOLUME_DIRECTOR — Shao Ting Volume
  Proper-name spelling Shao Ting unresolved; AngWuVolume is an internal identifier, not spelling authority.

- global_en:IDS_ANG_WU_DIRECT_TITLE — Shao Ting Direction
  Direction may mean direction/commentary/instruction; AngWooDirection and SPECIAL_DIRECTOR_ON_OFF do not resolve presentation or meaning.

- global_en:LOCK_OPTION_FILM_FILTERS — Get 4 Stars On Enter The Dino To Unlock
  Four stars and Enter The Dino are protected prerequisite facts; level-name decision and unlock interpretation must be retained.

## Scope limits
- No draft, source, context, asset, term decision or ledger changed.
- No human approval, build eligibility, layout fit or runtime verification claimed.
- FES static screen definitions are evidence of intended consumers, not actual rendered-screen observation.
- No UI, emulator, focus, window or input action performed.
- No approved terms or voice supplied. All options are review proposals only.

## Additional parallel source evidence
The parent reports same-disc French music/effects subtitles as “Bonne ou mauvaise, musique à fond” and “Bons ou mauvais, effets sonores à fond”, with German “Laut Musik gut oder schlecht” and “Laut Klangeffekte gut oder schlecht”. This was not independently re-read for this review. French supports a good-or-bad concessive reading, but does not settle English comic voice or approve Korean wording. The five deferrals remain unfilled. Reused and deferred source bytes and hashes were additionally verified against strings.inf (35 total source entries).
