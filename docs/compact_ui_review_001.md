# Compact UI independent review 001

## Outcome

Reviewed exactly **28 candidates** against immutable 1,115-record source, originals, full relevant screen definitions, adjacent rule/speed subtitles, the Korean manual p.24–25 image, and bounded static consumers. **No confirmed semantic mistranslation; no approval or build eligibility.** `IDS_BUTTON_PLAY` remains unresolved. Zero confirmed errors is not a finding that every context is settled.

- Mechanical checks: 403/403 pass.
- 25 token-free records; exactly three leading `<0.8>` prefixes preserved at offset zero.
- Seven distinct speed levels: 매우 느림 → 느림 → 조금 느림 → 보통 → 조금 빠름 → 빠름 → 매우 빠름.
- All five official-manual rule labels match the p.25 print.
- Existing drafts, source, canonical ledger, fonts, INF/JAM/ISO, and build selection remain unchanged.
- File-only work. No UI, emulator, focus/window/input, process inspection/change, game execution or aggregate build/test.

## Decisions and conditional consumer findings

### play_unresolved

- Scope: IDS_BUTTON_PLAY
- Finding: unresolved_consumer
No exact key in supplied FES references or full original-XBE ASCII/UTF16LE NUL-terminated search. French Jouer and German Spielen favor gameplay rather than media, but cannot identify the target call site.

**Action/options:** Keep 플레이 as a visibly unresolved placeholder only. If actual gameplay action is proven, compare 플레이 / 시작; if media playback is proven, compare 재생. Mixed use needs a shared-label decision. Do not mark unused or approve.

### start_replay_shared

- Scope: IDS_BUTTON_START, IDS_BUTTON_PLAY_FILM
- Finding: conditional_context_established
Start is the A positivebuttontext on eight exact SCREEN sources. finalcutintro.fes contains LOAD shellmode=SHELL_MODE_REPLAY replay=true and original IDS_INTRO_FINAL_CUT tells the player to look at their performance. Play Reel is a positivebuttontext on nine cast-profile screens.

**Action/options:** 시작 can cover both starting combat and starting replay. Do not silently expand it to 게임 시작. 영상 재생 correctly signals reel playback but smooths the film-reel metaphor; 릴 재생 is a more literal optional term requiring human choice.

### boolean_settings_values

- Scope: IDS_BOOL_TRUE, IDS_BOOL_FALSE
- Finding: static_value_consumer_proved
0x155F44 calls the property type virtual +0x10 serializer into a 32-byte buffer. Exact FALSE including NUL selects IDS_BOOL_FALSE at 0x155F7A; exact TRUE selects IDS_BOOL_TRUE at 0x155F9C; 0x155FB4 calls keyed text factory 0x137FD0. Other serialized text is passed as a key.

**Action/options:** 예/아니요 retain original Yes/No as property values. They are not evidence of accept/cancel behavior. 켜짐/꺼짐 may be clearer for individual toggles, but a shared global change needs every relevant value context and human approval.

### cpu_title

- Scope: IDS_CHAR_TITLE_CPU
- Finding: static_text_construction_proved
0x1521C8 loads exact IDS_CHAR_TITLE_CPU; 0x1521CD calls keyed text factory 0x137FD0 and stores the result at object+0x1C4. Original nearby source IDS_CHAR_ADD_CPU_SUB is Pick Opponents To Fight Against. The manual p.24 describes computer-controlled character and difficulty selection.

**Action/options:** CPU 선택 stays within the original label. CPU 캐릭터 선택 / 컴퓨터 상대 선택 are optional clearer variants only if the exact audience and screen role warrant that expansion; no evidence for CPU count/performance.

### rules_and_unlock_table

- Scope: COMBAT_RULE_SCORE, COMBAT_RULE_TAKES, COMBAT_RULE_MOJO, COMBAT_RULE_POINTS, COMBAT_RULE_WOODEN_MAN
- Finding: manual_names_supported_dynamic_usage_incomplete
All five names are directly paired with Korean labels on manual p.25, checked in its hashed render. Original rule subtitles independently preserve most kills, most lives, most mojo, best kung fu/points and most wooden men. Four key pointers are in data rows beside LOCK_COMBAT_*_S, ang_unlock_* and fe_level_rulesbook; no full row consumer is proved.

**Action/options:** The five current names are well-supported candidates for their named rules and do not translate internal SCORE/POINTS as displayed score. Do not assert the data rows are the rule picker. Manual 생명 뺏기 is the rule name, not a factual claim that each kill transfers lives.

### speed_order

- Scope: GAME_SPEED_VV_SLOW, GAME_SPEED_V_SLOW, GAME_SPEED_SLOW, GAME_SPEED_NORMAL, GAME_SPEED_FAST, GAME_SPEED_V_FAST, GAME_SPEED_VV_FAST
- Finding: semantic_order_preserved_consumer_join_open
English labels and adjacent subtitles establish seven distinct graded meanings; French/German corroborate the gradation. FES binds Game Speed toggles to BatGameSpeed / ChaGameSpeed. global_common/types.txt defines CIntType GameSpeed (1 0 6), but this alone does not join the seven display keys to numeric values or exact screen order.

**Action/options:** Retain the seven distinct candidates in source semantic order. Do not turn internal VV/V suffixes into literal wording or invent speed multipliers. Trace type-to-key mapping if runtime behavior is later claimed.

### difficulty_prefix

- Scope: PLAYER_DIFFICULTY_EASY, PLAYER_DIFFICULTY_MEDIUM, PLAYER_DIFFICULTY_HARD
- Finding: tokens_and_three_level_meaning_preserved
Each English source begins literal <0.8>; each candidate does too, once at offset zero. Character FES defines PLAYER_n_DIFFICULTY toggles with SPECIAL_DIFFICULTY and AVAILABILITY_PAD_AI; five inspected screens use 120x20 geometry. Existing inf_escape_policy_001 proves the shared five-unit leading scale grammar, not all per-key display paths.

**Action/options:** Preserve <0.8> exactly; do not remove it or import <0.7>/<0.9> found in other language strings. 쉬움/보통/어려움 is an ordered difficulty triad separate from speed 보통. Geometry is observed source configuration, not verified Hangul capacity.

### load_state_selector

- Scope: IDS_LOADING, IDS_LOADING_READY, IDS_LOADING_READY_REPLAY, IDS_LOADING_UNLOAD
- Finding: conditional_static_selector_proved
0x13B770 returns null when byte +0xD1 is nonzero. Otherwise +0xCC values 2/3 select READY_REPLAY when +0xD0 != 0 and READY when zero; 4/5 select UNLOAD; all other values select LOADING. 0x13B430 parser matches replay and sets +0xD0, matches sly and sets +0xD1. Initializer zeroes these fields. This proves the selector and attribute relation, not every caller or final visible subtitle.

**Action/options:** Keep loading/ready/replay/unloading distinct. Ready is used for two states and is not proof combat has already begun. Replay must remain watch/view wording. Never translate Unload as file deletion, saving complete or exit guaranteed.

### loading_voice

- Scope: IDS_LOADING, IDS_LOADING_READY, IDS_LOADING_READY_REPLAY, IDS_LOADING_UNLOAD, IDS_LOADING_TITLE
- Finding: human_voice_and_wordplay_decision
Source deliberately repeats Make Ready / Make Fighting / Make Unready and contrasts Watch Fighting. The candidate keeps states and imperatives but normalizes the broken-English Make pattern. 준비 풀어라 is an unusual Korean collocation; the code provides no named speaker or approved Korean voice.

**Action/options:** Human should choose between terse rough command style and natural UI status language. Compare current series with 불러오는 중, 준비! / 준비 끝, 싸워라! / 준비 끝, 싸움을 지켜봐라! / 정리 중, 준비는 그만! / 준비!. These are options only, not approved replacements. 긴장 풀어라 is smoother but adds an emotional instruction not explicit in Unready.

### sudden_death_scope

- Scope: COMBAT_RULE_SUDDEN_DEATH
- Finding: unresolved_rule_role
Source says Sudden Death; German Stichkampf supports a deciding-contest reading. Manual p.25 lists five other named modes, not this sixth label. No direct FES or exact XBE key reference was established.

**Action/options:** 서든 데스 avoids choosing unsupported one-hit death, tie-break or overtime mechanics. Keep dynamic role and human terminology choice open; do not advertise a sixth selectable battle rule.

## Per-entry coverage

The JSON carries every immutable source record, raw bytes, offset, line hash, source EN/FR/DE context, exact FES references, candidate, token result and review classification. No candidate has been rewritten.

- global_en:IDS_BUTTON_START: `Start` → **시작**. supported_candidate_no_approval. 
- global_en:IDS_BUTTON_PLAY: `Play` → **플레이**. consumer_role_unresolved. 
- global_en:IDS_BUTTON_PLAY_FILM: `Play Reel` → **영상 재생**. supported_candidate_no_approval. 
- global_en:IDS_CHAR_TITLE_SINGLE: `Select a Character` → **캐릭터 선택**. supported_candidate_no_approval. 캐릭터 선택 matches Select a Character on storycharacter and payoffcharacter. Payoff context does not authorize rewording as a combat-only selection.
- global_en:IDS_CHAR_TITLE_CPU: `CPU Selection` → **CPU 선택**. supported_candidate_no_approval. 
- global_en:IDS_BOOL_TRUE: `Yes` → **예**. supported_candidate_no_approval. 
- global_en:IDS_BOOL_FALSE: `No` → **아니요**. supported_candidate_no_approval. 
- global_en:COMBAT_RULE_SCORE: `Kills` → **죽인 수**. manual_backed_rule_name_candidate. 
- global_en:COMBAT_RULE_TAKES: `Lives` → **생명 뺏기**. manual_backed_rule_name_candidate. 
- global_en:COMBAT_RULE_MOJO: `Mojo` → **모조**. manual_backed_rule_name_candidate. 
- global_en:COMBAT_RULE_POINTS: `Style` → **멋진 장면**. manual_backed_rule_name_candidate. 
- global_en:COMBAT_RULE_WOODEN_MAN: `Wooden Man` → **목각 인형**. manual_backed_rule_name_candidate. 
- global_en:COMBAT_RULE_SUDDEN_DEATH: `Sudden Death` → **서든 데스**. consumer_role_unresolved. 
- global_en:GAME_SPEED_VV_SLOW: `Dead Slow` → **매우 느림**. ordered_semantics_supported_consumer_join_open. 
- global_en:GAME_SPEED_V_SLOW: `Slow` → **느림**. ordered_semantics_supported_consumer_join_open. 
- global_en:GAME_SPEED_SLOW: `Bit Slow` → **조금 느림**. ordered_semantics_supported_consumer_join_open. 
- global_en:GAME_SPEED_NORMAL: `Normal` → **보통**. ordered_semantics_supported_consumer_join_open. 
- global_en:GAME_SPEED_FAST: `Bit Fast` → **조금 빠름**. ordered_semantics_supported_consumer_join_open. 
- global_en:GAME_SPEED_V_FAST: `Fast` → **빠름**. ordered_semantics_supported_consumer_join_open. 
- global_en:GAME_SPEED_VV_FAST: `Super Fast` → **매우 빠름**. ordered_semantics_supported_consumer_join_open. 
- global_en:PLAYER_DIFFICULTY_EASY: `<0.8>Easy` → **<0.8>쉬움**. prefix_preserved_consumer_join_open. 
- global_en:PLAYER_DIFFICULTY_MEDIUM: `<0.8>Medium` → **<0.8>보통**. prefix_preserved_consumer_join_open. 
- global_en:PLAYER_DIFFICULTY_HARD: `<0.8>Hard` → **<0.8>어려움**. prefix_preserved_consumer_join_open. 
- global_en:IDS_LOADING: `Loading, Make Ready` → **불러오는 중, 준비해라**. human_voice_review_required. 
- global_en:IDS_LOADING_READY: `Ready, Make Fighting` → **준비 끝, 싸워라**. human_voice_review_required. 
- global_en:IDS_LOADING_READY_REPLAY: `Ready, Watch Fighting` → **준비 끝, 싸움을 감상해라**. human_voice_review_required. 
- global_en:IDS_LOADING_UNLOAD: `Unloading, Make Unready` → **정리하는 중, 준비 풀어라**. human_voice_review_required. 
- global_en:IDS_LOADING_TITLE: `Get Ready` → **준비해라**. human_voice_review_required. 준비해라 is player-directed Get Ready. It is the title of six instructions/introduction screens, not an assertion that a load has completed.

## Loading state boundary

The exact selector maps nonzero +0xD1 to no key; +0xCC=2/3 to a ready key, with +0xD0 choosing replay; 4/5 to unloading; otherwise loading. Attribute parsing binds `replay` to +0xD0 and `sly` to +0xD1. The record includes initialization, update and state-2 transition branches. It does not assign guessed enum names to every state or claim a final drawing/caller proof. Both ready states share the source instruction, so wording must not assert that combat has already started.

## Source and reproducibility

The JSON records eight bounded, gap-free Capstone x86 ranges with exact bytes and offsets; NUL-terminated exact-key searches over the whole original XBE; the four rule-key pointer rows; every used FES/TXT hash and complete text; and original adjacent subtitles. It preserves the distinction between a key pointer, a property enum, a text-factory call and a demonstrated visible label. The shared `<0.8>` grammar comes from the separately hashed INF audit; it does not prove every difficulty label call path.

- `workspace/text/translation/compact_ui_draft_001.json`: `8443abc72f09ccaf51c75343818adc3632bfb6671d3cedc1f6e2a572443979a6`
- `workspace/text/reports/compact_ui_001/context.json`: `89100f7792a774644f848d050d112971c943f847950a400e13d8bcc579b61c8e`
- `workspace/text/source/global_en_strings.json`: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`
- `extracted/jam/global_en/strings.inf`: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`
- `extracted/disc/default.xbe`: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`
- `work/analysis/remaining_name_context_001.json`: `375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291`
- `work/analysis/deferred_character_names_001.json`: `b1ee04202100608ba825e75db098d6a5e3f68c62a1ec29bc9b3c60997a7cfd2b`
- `work/analysis/inf_escape_policy_001.json`: `6be3569cd547fc030ca3a3fa560e4ca6b954bd79ccd06a206067a629aefc1efa`
- `docs/inf_escape_policy_001.md`: `56e848fbc2bfc0bea840bdfe813c4e7365f8898a3b77390dcf8b40deb0d9c46e`
- `docs/ui_battle_flow_review_001.md`: `cf5035d12873b6b514b8b6365f3bb8578bbf1c4448c53978e37fe34f8f33aee9`
- `docs/ui_settings_review_001.md`: `a1daad04448132e97cb5c76b4fd2dcb6cd83c93d64f67119d20b1e54b0a3674e`
- `extracted/jam/global_en/battleinstructions.fes`: `f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613`
- `extracted/jam/global_en/champinstructions.fes`: `943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90`
- `extracted/jam/global_en/finalcutintro.fes`: `7d68ca0c72f88987f18f03eb025f719778267f27542217c1ff805dc66a2db54a`
- `extracted/jam/global_en/storyinitial.fes`: `342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a`
- `extracted/jam/global_en/testload.fes`: `17b943e70f0cc8006d18d6e8bce53a2d96fc615081acc9e9ff3b0d7ee1c17573`
- `extracted/jam/global_en/trainingintrocombat.fes`: `763256441b033aabdfa48854f597a0b1a5ecb3bafaad1837cac5b51a6183fdcb`
- `extracted/jam/global_en/trainingintrofree.fes`: `2ba226a79826f1aec9729bd5d13b44c7afd4a1059e4d55d013ac78a46f86baec`
- `extracted/jam/global_en/varietyinitial.fes`: `b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e`
- `extracted/jam/front_end_en/specialcasttextcaptain.fes`: `314a88eb284b2960923a03c4f70e7ce61643d7fa35a68cb66e32e3f11ee4312c`
- `extracted/jam/front_end_en/specialcasttextchiki.fes`: `5481c678e3db03d53ec605387d0ae2005a650f8329556957b8806542697be91e`
- `extracted/jam/front_end_en/specialcasttextchop.fes`: `322ff27f63b3aeba9ba1c3b52881eacfc1e762749d4660e715c40f124f3aeb1a`
- `extracted/jam/front_end_en/specialcasttextlam.fes`: `f9500022398307ee13da7e0ceb306ed51746717907b0ff144a5f60d4eba7c0e8`
- `extracted/jam/front_end_en/specialcasttextlucy.fes`: `772d0e68a280c1ea289ebf92643166e48f0dc6c3758a1ac5a664c96190cead13`
- `extracted/jam/front_end_en/specialcasttextninja.fes`: `ed7eefd5ae1ad475470a965d167336e68bbcc589ae7156e3b928ca524ccfae3a`
- `extracted/jam/front_end_en/specialcasttextspanky.fes`: `4356c24183bbd36fbeb97839c6e128b67c510525c55e6a706c57031199dad2c2`
- `extracted/jam/front_end_en/specialcasttextwu.fes`: `dd5b2893ed15c007dad9df9c88e304a5b70ed35477b2416db12307200d7727e8`
- `extracted/jam/front_end_en/specialcasttextxui.fes`: `fa65d0694087ec82f20720db19c328c3b240952b43e4cba3ff93630ac54546bf`
- `extracted/jam/front_end_en/payoffcharacter.fes`: `a6154364d202db325d72ca98d224aedb994ab3d5af51ac9528c19cfa396f340c`
- `extracted/jam/front_end_en/storycharacter.fes`: `5dca974439eee4b48a70cf1861080603e91817325e5c5643e581fc7a958931f3`
- `extracted/jam/front_end_en/battledetails.fes`: `f8ff3dd2f89b8c114f16a5da0367595b6e224a9beed98ae4b87069f5758ca011`
- `extracted/jam/front_end_en/battledetailsinitial.fes`: `bc96e5c94dd537ff10174010dec4bdf228294d182536fc0c93901925285943de`
- `extracted/jam/front_end_en/champdetails.fes`: `e34298c2d0aaaf1bfcd8e975b61aab427b97c4c7e5e51b55af09d22540ebea15`
- `extracted/jam/front_end_en/battlecharacters.fes`: `eabc0a17870b115511c9825357849c0db95844421fc847aff40fec54ea1d256f`
- `extracted/jam/front_end_en/battlecharactersteam.fes`: `7862a696d9d22a6e440e16d96ef08a324674d24fe6af85011a6ea38e7bac1b17`
- `extracted/jam/front_end_en/champcharacters.fes`: `8ebb078bf8e8502f66d94ef2082be109b9f5d58c836cff742bc672e746b5c173`
- `extracted/jam/front_end_en/champcharactersteam.fes`: `0d148919a766ba09993f18981ec8c6b8768ee35c61894ab4e6d0c1efd6273459`
- `extracted/jam/front_end_en/trainingcharacterfree.fes`: `e74bf19cee24f85e29393bee1a1e3109edeb8ac55c3647ea7c86034ce387bc7b`
- `extracted/jam/global_common/types.txt`: `69b63c48406d24969922f21a6e1802c724024c80ef07da567a27d60007e723df`

Manual image SHA-256: `1c903c02fba787a373f21c9ee53d8705a3c53759f010e1787133e1c65a0b6956`. PDF SHA-256: `828a0cacca6eccb1fb07a803481f11ebd86516d102b70ddac52165821825307a`. [Archived Korean manual](https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR). No manual artwork is copied into the project.

## Remaining gates

Human wording/voice decisions, the generic Play consumer, the precise Sudden Death role, any claims about enum-to-display mappings, glyph supply, actual consumer capacities and runtime verification remain open. Ready/unload directives are options for human review, not changed source or a mandate to shorten for layout. Full exhaustive font/call-path proof is outside this review.

French and German comparison slices were independently checked against their immutable INF originals for all 28 records. Their file hashes are included in the JSON.
