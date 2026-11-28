"""Independent, read-only verification of the frozen 48-entry results draft.

No project preparation/build helper is imported. Default: print audit summary.
--json prints the full reproducible report. --write creates two NEW artifacts
exclusively and refuses an existing target. It never edits the source or draft.
Semantic notes are reviewer-authored observations, not automatic fitness rules.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DRAFT = 'workspace/text/translation/ui_results_menu_draft_001.json'
CONTEXT = 'workspace/text/reports/ui_results_menu_001/context.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
INF = 'extracted/jam/global_en/strings.inf'
LEDGER = 'workspace/text/translation/ko_strings.json'
PINNED = {
    DRAFT: 'e02e5c53552a1906a67d4cb56cd62d7052c942d5bfe0cecd86d2ccff5b76823f',
    CONTEXT: '3dc7af837ad3fb04d9396d7fa4e5c91fa6b27f8eaa07e48b6dcd5048ba33db71',
    SOURCE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    INF: '7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441',
    LEDGER: 'd6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24',
    'workspace/text/translation/ui_battle_flow_draft_001.json': '497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3',
    'workspace/text/translation/ui_finalcut_menu_draft_001.json': '2d5deff99e7266a1e5aeb887747d0b29deeda2f1a6d04f2f866182dd44868446',
    'workspace/text/translation/ui_title_menu_draft_001.json': '7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f',
    'workspace/text/translation/ui_pause_confirm_draft_001.json': '8d1e1c412c859157849812f26b59ea709b6af2dda647ee3c073406800186644f',
    'docs/inf_escape_policy_001.md': '56e848fbc2bfc0bea840bdfe813c4e7365f8898a3b77390dcf8b40deb0d9c46e',
    'extracted/jam/front_end_en/storydetails.fes': '46427f1a50a930197fc57b0dda130c46084832c3bd680578e87e56a6dc15ffd2',
    'extracted/jam/global_en/storyinitial.fes': '342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a',
    'extracted/jam/front_end_en/battlelevel.fes': 'f04cfb9564b307ca656b5607457d0a35c94991dafcd5db560482494bdb77c39e',
    'extracted/jam/global_en/battleinstructions.fes': 'f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613',
    'extracted/jam/global_en/battleslydeath.fes': 'a4693ed0da900c315ebd0fb9189ebd8583e036c672596e0b3bf16609244a0d4f',
    'extracted/jam/front_end_en/champcharacters.fes': '8ebb078bf8e8502f66d94ef2082be109b9f5d58c836cff742bc672e746b5c173',
    'extracted/jam/front_end_en/champcharactersteam.fes': '0d148919a766ba09993f18981ec8c6b8768ee35c61894ab4e6d0c1efd6273459',
    'extracted/jam/front_end_en/champlevel.fes': '85b6607c64c03cbe79761cd2fe4e36e12ba296b4f07bc6d0fb679376901b0a61',
    'extracted/jam/global_en/champinstructions.fes': '943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90',
    'extracted/jam/global_en/champslydeath.fes': '606839cb6ac7866a50b66ef1c76b56ec52dcbb1fde8dcc5c34c9da06db851542',
    'extracted/jam/global_en/gamequitconfirm.fes': '8d7e08576d1fdbef81290f888eebe2656947b3236e4ccb4481ce6a9a709707a9',
    'extracted/jam/front_end_en/finalcutoptions.fes': '12991901fb66e75d1acce1fced4b21100572560b6af293062e6529bd2d8ae22f',
    'extracted/jam/front_end_en/finalcutsmenudelete.fes': '751e5400ba1d7ad6213742511bf3cb01945f913ef51f8714b7b3c803df501d86',
    'extracted/jam/front_end_en/confirmdeletefc.fes': '497738984b72e5ea6b82631e60732777df6ae0b1098dd7d1c3349c48d133342b',
    'extracted/jam/front_end_en/traininggame.fes': '518994ac80ceffa95a32825750864c0f36029c295daa08d1b7cf40d5fac556c0',
    'extracted/jam/global_en/trainingintrocombat.fes': '763256441b033aabdfa48854f597a0b1a5ecb3bafaad1837cac5b51a6183fdcb',
    'extracted/jam/front_end_en/varietylevel.fes': '5c7b29d9ad52f8a71012dc5e0d7792ddef2aeb8f2167dd4c177118f39e97ba8a',
    'extracted/jam/global_en/varietyinitial.fes': 'b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e',
}

# One independently considered record for each of the 48 reviewed identities.
# These observations do not select alternatives or change the author's wording.
SEMANTICS = {
'IDS_STORY_RES_TITLE': ('supported_candidate', 'Results is a neutral result-screen heading, not a win claim. 결과 preserves that neutrality across ordinary, win and finish variants.', []),
'IDS_STORY_RES_BUTTON_AGAIN': ('supported_candidate', 'Try Again is another attempt. storyinitial.fes plus STORY_TRY_AGAIN supports 다시 도전, not next-round selection. The same retry exists on all three result variants, not only defeat.', []),
'IDS_STORY_RES_SUBTITLE_AGAIN': ('human_voice_decision', 'Have Another Go is idiomatic retry encouragement, not an instruction to move elsewhere. 한 번 더 해 봐 preserves it. Informal imperative and added exclamation remain voice choices without a named speaker.', []),
'IDS_STORY_RES_BUTTON_CONTINUE': ('supported_candidate', 'The protected key says CONTINUE but source says Choose Round. storydetails.fes contains LEVELSELECT/SELECT_TYPE_STORY. 라운드 선택 preserves selection rather than inventing automatic next-round progress.', []),
'IDS_STORY_RES_SUBTITLE_CONTINUE': ('human_voice_decision', 'Get On With It is an impatient prompt to proceed. 어서 계속해 keeps that pragmatic function. Paired 라운드 선택 supplies the action; subtitle alone is not a promise of resuming the exact same fight.', []),
'IDS_STORY_RES_BUTTON_QUIT': ('supported_candidate', 'Quit to Main Menu names the destination and not application/console shutdown. <0.7>메인 메뉴로 나가기 preserves both scale and destination. This pair goes directly to mainmenu.fes in the two referenced variants.', []),
'IDS_STORY_RES_SUBTITLE_QUIT': ('human_voice_decision', 'Get Out Of Here is a dismissal in this quit-menu context, not an expression of disbelief. 이제 나가 봐 keeps leaving but adds now/try and softens the brusque dismissal. Decide intended mocking force with all five identical subtitles.', ['여기서 나가!']),
'IDS_B_RESULTS_TITLE': ('supported_candidate', 'Results remains neutral for six Battle result variants, including final and deletion variants. 결과 does not claim victory or completion.', []),
'IDS_B_RESULTS_BUTTON_CONTINUE': ('supported_candidate', 'Next Round is distinct from Choose Round and generic Continue. 다음 라운드 preserves it. Ordinary variants first open battlelevel.fes; sudden-death-named variants open battleinstructions.fes. The label describes progression, not immediate gameplay or identical routes.', []),
'IDS_B_RESULTS_SUBTITLE_CONTINUE': ('human_voice_decision', 'Get On With It prompts forward progress on both next-round routes. 어서 계속해 does not add a new combat condition. The same source/subtitle candidate is reused consistently within this batch, still unapproved.', []),
'IDS_B_RESULTS_BUTTON_FINISH': ('supported_candidate', 'Finish leads to battleslydeath.fes with INITIALISE_PAYOFF. That destination has SCREEN_TYPE_TRANSITION and LOAD/SHELL_MODE_GAME/sly=true. 마치기 is supportable; 종료 or 메인 메뉴 could wrongly promise app termination or direct navigation.', []),
'IDS_B_RESULTS_SUBTITLE_FINISH': ('human_voice_decision', 'This Is The End announces the end; 이제 끝이다 retains that and adds temporal now plus emphasis. A payoff transition still follows. It must not be read as proof that the app or all subsequent presentation ends immediately.', []),
'IDS_B_RESULTS_BUTTON_VIEW_FC': ('term_choice_unapproved', 'View Final Cut opens finalcutoptions.fes with LEVEL_TO_LAST. 파이널 컷 보기 agrees with the earlier feature-name candidate and distinguishes watching from saving and deleting. The route begins at options, not necessarily immediate playback.', []),
'IDS_B_RESULTS_SUBTITLE_VIEW_FC': ('clarity_style_candidate', 'Last Battle is the most recent battle, not exclusively the final championship battle. 지난 대전 is appropriate. The draft preserves replay/glory/pleasure but 영광스러운 장면 adds a footage-like noun and 보며 만끽해라 has an implicit object and heavy phrasing. This is a naturalness candidate, not a demonstrated functional mistranslation.', ['지난 대전을 다시 보며 그 영광을 만끽해라!']),
'IDS_B_RESULTS_BUTTON_QUIT': ('supported_candidate', 'The final destination Main Menu is retained with exact <0.7>. Unlike Story/Training/Miniseries, the immediate destination is gamequitconfirm.fes. Its Yes option targets mainmenu.fes; No uses backbutton=true. Do not claim this click directly quits or deletes saves.', []),
'IDS_B_RESULTS_SUBTITLE_QUIT': ('human_voice_decision', 'Get Out Of Here is the quit dismissal. 이제 나가 봐 softens the source and adds now/try; its force needs joint review with the identical Story/Training/Championship/Miniseries wording. Here the next screen is confirmation, not completed departure.', ['여기서 나가!']),
'IDS_B_RESULTS_BUTTON_DEL_FC': ('term_choice_unapproved', 'Delete Final Cuts opens finalcutsmenudelete.fes, containing FINALCUTLOAD with deleteonly=true. Korean category 파이널 컷 need not mark the English plural. 삭제 is distinct from replay stop, save and delete-all. Preserve <0.8>; this label is not evidence that selection itself irreversibly deletes anything.', []),
'IDS_B_RESULTS_SUBTITLE_DEL_FC': ('human_voice_decision', 'Your Most Rubbish Film targets the player and uses a superlative insult. 네 영화 중 가장 형편없는 걸 retains all three, without changing the target into all films. 지워라 fits delete but is a voice choice. No automatic choice of the allegedly worst recording is implied.', []),
'IDS_A_RESULTS_TITLE': ('term_choice_unapproved', 'Training Result becomes 훈련 결과, whereas the related source mode name Rehearsal remains 리허설. Both source terms are real, so this is not an established inconsistency. Decide the title/mode terminology jointly rather than silently replacing one.', []),
'IDS_A_RESULTS_NEXT': ('term_choice_unapproved', 'Next Rehearsal opens trainingintrocombat.fes with NEXT_TRAINING. <0.8>다음 리허설 preserves the next-step instruction and earlier Rehearsal candidate. It is not the retry or rehearsal-menu button.', []),
'IDS_A_RESULTS_NEXT_SUB': ('human_voice_decision', 'Well Done praises success and Now Try This invites the next exercise. 잘했다, 이제 이것도 해 봐 preserves both; 도 lightly adds also but is reasonable in a sequence. Actual exercise contents are not asserted.', ['잘했다, 이제 이걸 해 봐!']),
'IDS_A_RESULTS_AGAIN': ('supported_candidate', 'Try Again on trainresultfail.fes returns to trainingintrocombat.fes without NEXT_TRAINING. 다시 도전 does not falsely promise the next exercise. Full retry callback semantics are not proven by absence of a command attribute.', []),
'IDS_A_RESULTS_AGAIN_SUB': ('supported_candidate', 'You Failed states failure and Stick At It urges perseverance. 실패했지만 포기하지 마 preserves both with a natural contrast. It does not replace failure with success or promise automatic improvement.', []),
'IDS_A_RESULTS_CHOOSE': ('term_choice_unapproved', 'Rehearsal Menu opens traininggame.fes, which has multiple training-mode options. <0.8>리허설 메뉴 correctly names the selection menu rather than starting the next exercise. Earlier 리허설 is a candidate, not approved terminology.', []),
'IDS_A_RESULTS_CHOOSE_SUB': ('clarity_style_candidate', 'Try More Moves refers to additional fighting moves. 다른 동작도 해 봐 is understandable with the training menu, but changes more to other and 동작 can sound like generic physical motion. 기술 is a possible game-mechanics term, not an approved replacement. No fixed move count is present.', ['다른 기술도 해 봐!', '더 많은 기술에 도전해 봐!']),
'IDS_A_RESULTS_BUTTON_QUIT': ('supported_candidate', 'Main Menu, unlike the longer Quit to Main Menu strings, is a destination-only label. 메인 메뉴 retains that. All three variants target mainmenu.fes; the final-win variant alone marks this option active=true.', []),
'IDS_A_RESULTS_SUBTITLE_QUIT': ('human_voice_decision', 'Get Out Of Here again means leaving training for the menu. 이제 나가 봐 is softer and adds now/try. Review dismissal intensity jointly, not as a training-specific approved voice.', ['여기서 나가!']),
'IDS_CHAMP_MODE_TITLE': ('term_choice_unapproved', 'Championship Game is the enclosing mode-choice heading. 챔피언십 경기 preserves both terms; 경기 versus 모드 is a presentation choice, not a proven error. Existing 챔피언십 main-menu wording is unapproved.', ['챔피언십 모드']),
'IDS_CHAMP_MODE_BUTTON_FREE': ('term_choice_unapproved', 'Free for All binds GAME_MODE_FREE_FOR_ALL and opens champcharacters.fes. 개인전 agrees with the Battle candidate and distinguishes no-team competition from Team Play. Do not confuse it with Freestyle or a single-player-only campaign.', []),
'IDS_CHAMP_MODE_SUBTITLE_FREE': ('cross_batch_voice_decision', 'Fight For Your Own Self expresses self-interest. 오직 자신을 위해 싸워라 avoids the earlier Battle draft first-person 나 but adds only, a plausible free-for-all emphasis. Identical English has a different Korean candidate: 나 자신을 위해 싸워라. Neither is approved; select scope/voice explicitly rather than merging by last writer.', ['자신을 위해 싸워라!']),
'IDS_CHAMP_MODE_BUTTON_TEAM': ('term_choice_unapproved', 'Team Play binds GAME_MODE_TEAM and opens champcharactersteam.fes, which has PLAYER_1_TEAM through PLAYER_4_TEAM toggles. 팀전 agrees with Battle and preserves the team distinction without asserting a fixed team size or cooperative campaign.', []),
'IDS_CHAMP_MODE_SUBTITLE_TEAM': ('human_voice_decision', 'A Little qualifies how much the people are liked. 조금은 마음에 드는 사람들 retains limited affection and the joke. This deliberately differs from Battle Maybe Like, which expresses uncertainty, not degree. Do not unify the two English meanings.', ['조금쯤 좋아하는 사람들을 위해 싸워라!']),
'IDS_CHAMP_TITLE': ('term_choice_unapproved', 'Championship Details is an editable setup screen with combat-rule, taunt and speed controls. 챔피언십 세부 설정 is functionally accurate rather than read-only 세부 정보. Earlier Battle Details uses 대전 설정; shorter parallel wording is an option, not a required correction.', ['챔피언십 설정']),
'IDS_C_RESULTS_TITLE': ('supported_candidate', 'Results is neutral across five championship result variants. 결과 does not add a win/loss or final-result claim.', []),
'IDS_C_RESULTS_BUTTON_CONTINUE': ('supported_candidate', 'Next Round becomes 다음 라운드. closing/main variants target champinstructions.fes; deleted targets champlevel.fes. All three carry INITIALISE_LEVEL. This remains distinct from the firstquit Continue key, which has no command here.', []),
'IDS_C_RESULTS_SUBTITLE_CONTINUE': ('human_voice_decision', 'Get On With It is shared by Next Round in three screens and Continue in firstquit. 어서 계속해 remains broad enough for both, rather than saying 다음 라운드로. It does not imply the firstquit path increments the round.', []),
'IDS_C_RESULTS_BUTTON_FINISH': ('supported_candidate', 'Finish opens champslydeath.fes with INITIALISE_PAYOFF. The destination is a transition/load screen, not the main menu or app exit. 마치기 preserves the general end-of-match meaning without inventing what the payoff depicts.', []),
'IDS_C_RESULTS_SUBTITLE_FINISH': ('human_voice_decision', 'This Is The End becomes 이제 끝이다. The ending declaration survives and is consistent with Battle; temporal 이제 and exclamation are unapproved tone choices. It does not prove there is no subsequent payoff presentation.', []),
'IDS_C_RESULTS_BUTTON_QUIT': ('supported_candidate', 'Quit to Main Menu preserves <0.7> and the ultimate destination. All four references go to gamequitconfirm.fes first. That static confirmation route supports the label while preventing a false direct-quit claim.', []),
'IDS_C_RESULTS_SUBTITLE_QUIT': ('human_voice_decision', 'Get Out Of Here is a departure/dismissal prompt paired with the quit confirmation route. 이제 나가 봐 weakens the brusque source and adds now/try, as in four other identical subtitles. No independent championship-specific speaker is established.', ['여기서 나가!']),
'IDS_C_RESULTS_BUTTON_CON_RES': ('supported_candidate', 'Continue in champresultsfirstquit.fes targets champlevel.fes without INITIALISE_LEVEL in this OPTION. 계속 preserves generic continuation. 다음 라운드 or 저장된 게임 이어하기 would add facts not established here. This is not the Next Round key even though both can eventually reach selection.', []),
'IDS_VARIETY_TITLE': ('term_choice_unapproved', 'Miniseries Results becomes 미니시리즈 결과, preserving the earlier mode-name candidate and neutral results across ordinary/final win/fail variants. Internal VARIETY does not authorize replacing it with a different game mode name.', []),
'IDS_VARIETY_BUTTON_CONT_WIN': ('supported_candidate', 'Source Choose Round overrides the internal WIN name. Both fail and win screens reference it and open varietylevel.fes, whose LEVELSELECT uses SELECT_TYPE_VARIETY. 라운드 선택 is therefore not a success-only automatic-advance instruction.', []),
'IDS_VARIETY_SUBTITLE_CONTI_WIN': ('human_voice_decision', 'Try Another Episode invites a different/additional episode. 다른 에피소드에도 도전해라 preserves episode and another; 도 adds also but does not invent a fixed order. Keep the protected CONTI spelling. Episode versus Round is the source television/game metaphor, not grounds to collapse both terms.', []),
'IDS_VARIETY_BUTTON_CONT_FAIL': ('supported_candidate', 'Try Again is used on both fail and win screens. varietyinitial.fes plus INITIALISE_LEVEL supports retry, and 다시 도전 does not incorrectly restrict it to failure. The active=true difference is static default intent only.', []),
'IDS_VARIETY_SUBTITLE_CONT_FAIL': ('human_voice_decision', 'Have Another Crack is another-attempt encouragement, not a literal crack or attack move. 한 번 더 도전해 봐 is idiomatic and preserves retry; exact informal force and exclamation remain human choices.', []),
'IDS_VARIETY_BUTTON_QUIT': ('supported_candidate', 'Quit to Main Menu is rendered with exact <0.7> and destination. Both references directly target mainmenu.fes, unlike Battle/Championship confirmation routes. No save-loss or deletion statement is added.', []),
'IDS_VARIETY_SUBTITLE_QUIT': ('human_voice_decision', 'Get Out Of Here means leave the results/mode. 이제 나가 봐 retains departure while softening the dismissal and adding now/try. Decide jointly with the other four identical Korean subtitles; no named character voice is proven.', ['여기서 나가!']),
}

TERMS = [
    {'decision': 'Final Cut -> 파이널 컷', 'prior': 'ui-finalcut-menu-draft-001:global_en:IDS_FINALCUT_OPTIONS_TITLE', 'scope': 'Feature name in view/delete/save and title', 'finding': 'Same candidate; approval absent.'},
    {'decision': 'Free for All -> 개인전; Team Play -> 팀전', 'prior': 'candidate.mode.free_for_all.001 / candidate.mode.team_play.001', 'scope': 'Earlier Battle candidates versus new Championship choices', 'finding': 'Labels agree; earlier candidate scope was Battle, so extension is not an approval.'},
    {'decision': 'Fight For Your Own Self', 'prior': 'ui-battle-flow-draft-001:global_en:IDS_BATTLE_MODE_SUBTITLE_FREE', 'scope': 'Identical English subtitle across modes', 'finding': 'Earlier 나 자신을 위해 싸워라!; new 오직 자신을 위해 싸워라!; explicit cross-batch voice selection still needed.'},
    {'decision': 'Fight For People You Maybe Like / Like A Little', 'prior': 'ui-battle-flow-draft-001:global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM', 'scope': 'Battle uncertainty versus Championship weak affection', 'finding': 'Different source meanings correctly remain different. No bulk unification.'},
    {'decision': 'Championship / Miniseries / Rehearsal', 'prior': 'ui-title-menu-draft-001:global_en:IDS_MAIN_MENU_BUTTON_CHAMP / VARIETY / TRAIN', 'scope': 'Mode names, result headings and rehearsal navigation', 'finding': '챔피언십 / 미니시리즈 / 리허설 agree as candidates. Training -> 훈련 is a separately sourced generic heading.'},
    {'decision': 'Quit to Main Menu -> <0.7>메인 메뉴로 나가기', 'prior': 'ui-pause-confirm-draft-001:global_en:IDS_PAUSE_BUTTON_QUIT', 'scope': 'Destination label only, not shared immediate route', 'finding': 'Exact expression agrees; result modes differ between direct menu and confirmation.'},
    {'decision': 'Continue -> 계속', 'prior': 'ui-battle-flow-draft-001:global_en:IDS_BUTTON_CONTINUE', 'scope': 'Generic navigation wording', 'finding': 'Candidate agrees. Does not imply saved-game resume, next round or identical callback.'},
    {'decision': 'Get On With It / Get Out Of Here / This Is The End', 'prior': 'candidate.results.tone.001 and current batch', 'scope': 'Result-screen subtitles, speaker unidentified', 'finding': 'Within-batch repeats agree. 해 / 해라 / 이다 variation and exclamation additions are human voice choices, not an approved global normalization rule.'},
]

SUPPLEMENTAL = [
 'extracted/jam/front_end_en/storydetails.fes',
 'extracted/jam/global_en/storyinitial.fes',
 'extracted/jam/front_end_en/battlelevel.fes',
 'extracted/jam/global_en/battleinstructions.fes',
 'extracted/jam/global_en/battleslydeath.fes',
 'extracted/jam/front_end_en/champcharacters.fes',
 'extracted/jam/front_end_en/champcharactersteam.fes',
 'extracted/jam/front_end_en/champlevel.fes',
 'extracted/jam/global_en/champinstructions.fes',
 'extracted/jam/global_en/champslydeath.fes',
 'extracted/jam/global_en/gamequitconfirm.fes',
 'extracted/jam/front_end_en/finalcutoptions.fes',
 'extracted/jam/front_end_en/finalcutsmenudelete.fes',
 'extracted/jam/front_end_en/confirmdeletefc.fes',
 'extracted/jam/front_end_en/traininggame.fes',
 'extracted/jam/global_en/trainingintrocombat.fes',
 'extracted/jam/front_end_en/varietylevel.fes',
 'extracted/jam/global_en/varietyinitial.fes',
]

def sha(data): return hashlib.sha256(data).hexdigest()
def readj(path): return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
TAG = re.compile(r'<([A-Za-z_][A-Za-z0-9_]*)\b[^>]*>')
ATTR = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"]*)"')
TOKEN = re.compile(r'<0\.[789]>|\\[a-z]')

def tags(path):
    raw = (ROOT/path).read_bytes()
    text = raw.decode('ascii')
    out = []
    for m in TAG.finditer(text):
        out.append({'path': path, 'tag': m.group(1), 'line': text.count('\n',0,m.start())+1,
                    'byte_offset': m.start(), 'attributes': dict(ATTR.findall(m.group())),
                    'raw_tag_ascii': m.group()})
    return out

def audit():
    checks = []
    def check(name, ok, detail=None):
        row = {'check':name, 'passed': bool(ok)}
        if detail is not None: row['detail'] = detail
        checks.append(row)
    hashes = {p:sha((ROOT/p).read_bytes()) for p in PINNED}
    for p,h in PINNED.items(): check('pinned_input:'+p, hashes[p] == h)
    if any(not x['passed'] for x in checks):
        raise SystemExit('Frozen input changed; semantic review requires reassessment: '+json.dumps([x for x in checks if not x['passed']]))
    d,c,s,l = [readj(p) for p in [DRAFT, CONTEXT, SOURCE, LEDGER]]
    source = {r['id']:r for r in s['records']}
    inf = (ROOT/INF).read_bytes()
    ids = [e['id'] for e in d['entries']]
    ci = [e['id'] for e in c['entries']]
    check('draft_exactly_48_unique_identities',len(ids)==len(set(ids))==48)
    check('context_exactly_same_48_in_same_order',ci==ids and len(set(ci))==48)
    check('individual_semantic_notes_exactly_48',set(SEMANTICS)=={source[i]['key'] for i in ids} and len(SEMANTICS)==48)
    check('baseline_hash_links',d['source_baseline_sha256']==c['source_baseline_sha256']==hashes[SOURCE])
    check('raw_INF_hash_links',s['source_sha256']==c['source_inf_sha256']==hashes[INF])
    check('draft_context_link',d['context_package']==CONTEXT and c['draft_path']==DRAFT and c['draft_sha256']==hashes[DRAFT])
    check('draft_remains_unapproved_and_unselected',d['selected_for_build'] is False and d['distribution_eligible'] is False and d['human_approval']=='not_received' and d['state']=='in_progress_unapproved')
    check('context_runtime_not_run_and_distribution_false',c['runtime']=='NOT_RUN' and c['distribution_eligible'] is False)
    check('candidate_decisions_remain_unapproved',all(x['state']=='unapproved_candidate' for x in d['candidate_decisions']))
    check('ledger_still_1115_blank_untranslated',len(l['entries'])==1115 and all(x['translation']=='' and x['review_state']=='untranslated' for x in l['entries']))
    check('raw_INF_BOM',inf[:2]==b'\xff\xfe')
    # Independently test the whole canonical extraction, not just copied context.
    bad = []
    for r in s['records']:
        part=inf[r['line_offset']:r['line_offset']+r['line_size']]
        if not (part==bytes.fromhex(r['raw_line_hex'])==(r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le')): bad.append(r['id'])
    check('all_1115_canonical_raw_lines_and_framing',len(s['records'])==1115 and not bad,bad)
    actual_refs=[]
    scanned=[]
    key_to_id={source[i]['key']:i for i in ids}
    # Search English and language-shared FES namespaces, not copied reference list.
    for folder in ['front_end_en','front_end_common','global_en','global_common','loader_en']:
        for f in sorted((ROOT/'extracted/jam'/folder).rglob('*.fes')):
            rel=f.relative_to(ROOT).as_posix(); scanned.append(rel)
            for t in tags(rel):
                for a,v in t['attributes'].items():
                    if v in key_to_id:
                        actual_refs.append({'id':key_to_id[v], 'attribute':a, **t})
    actual_paths=sorted({r['path'] for r in actual_refs})
    check('independently_found_23_FES_127_refs',len(actual_paths)==23 and len(actual_refs)==127,{'files':len(actual_paths),'references':len(actual_refs),'scanned_FES':len(scanned)})
    check('context_23_FES_file_set',set(c['files'])==set(actual_paths) and c['english_or_shared_fes']==23)
    check('context_reference_totals',c['authored']==48 and c['references']==127 and sum(len(e['references']) for e in c['entries'])==127)
    for p,h in c['files'].items():
        hashes[p]=sha((ROOT/p).read_bytes());check('FES_hash:'+p,hashes[p]==h)
    for screen in c['screens']:
        actual=tags(screen['path'])
        for t in screen['tags']:
            check('screen_tag:'+screen['path']+':'+str(t['byte_offset']),any({k:a[k] for k in t}==t for a in actual))
    def refsig(r):
        return (r['path'],r['line'],r['tag'],r['attribute'],json.dumps(r['attributes'],sort_keys=True),r['raw_tag_ascii'])
    units=[]
    for entry,context in zip(d['entries'],c['entries']):
        i=entry['id'];r=source[i];src=r['raw_value'];dst=entry['draft_text'];k=r['key']
        part=inf[r['line_offset']:r['line_offset']+r['line_size']]
        check(i+':protected_record_exact',context['source_record']==r)
        check(i+':raw_line_bytes_length_hash',part==bytes.fromhex(r['raw_line_hex']) and len(part)==r['line_size'] and sha(part)==context['source_line_sha256'])
        check(i+':identity_and_wording_link',i=='global_en:'+k and context['wording_id']==d['draft_id']+':'+i)
        st=TOKEN.findall(src);dt=TOKEN.findall(dst)
        check(i+':protected_token_sequence_arguments',st==dt==context['protected_controls'])
        sp=re.match(r'^<0\.[789]>',src);dp=re.match(r'^<0\.[789]>',dst)
        check(i+':scale_prefix_position', (sp.group() if sp else None)==(dp.group() if dp else None))
        residual=TOKEN.sub('',dst)
        check(i+':no_unknown_control_or_literal_break',not any(x in residual for x in ['\\','<','>']) and not any(ord(x)<32 or 0xD800<=ord(x)<=0xDFFF for x in dst))
        nums=lambda x:re.findall(r'\d+(?:\.\d+)?',TOKEN.sub('',x))
        check(i+':numeric_payload_unchanged',nums(src)==nums(dst),{'source':nums(src),'draft':nums(dst)})
        check(i+':edge_spaces_preserved', (len(src)-len(src.lstrip()),len(src)-len(src.rstrip()))==(len(dst)-len(dst.lstrip()),len(dst)-len(dst.rstrip())))
        own=[x for x in actual_refs if x['id']==i]
        check(i+':all_actual_refs_equal_context',Counter(refsig(x) for x in own)==Counter(refsig(x) for x in context['references']))
        check(i+':nonempty_and_strict_UTF16',bool(dst) and dst.encode('utf-16le').decode('utf-16le')==dst)
        finding,note,alts=SEMANTICS[k]
        units.append({'id':i,'wording_id':context['wording_id'],'source':src,'draft':dst,
          'source_line_sha256':sha(part),'source_offset':r['line_offset'],'source_line_size':r['line_size'],
          'protected_tokens':st,'source_stored_utf16_units':len(src.encode('utf-16le'))//2,
          'draft_stored_utf16_units':len(dst.encode('utf-16le'))//2,'finding':finding,'review':note,
          'alternatives':[{'proposal_id':'results.review.001:'+i+':alt'+str(j+1),'text':a,'selected':False,'human_approval':'not_received'} for j,a in enumerate(alts)],
          'references':own,'state':'needs_human_review','human_approval_count':0,'runtime':'NOT_RUN','distribution_eligible':False})
    supplementary=[]
    for p in SUPPLEMENTAL:
        hashes[p]=sha((ROOT/p).read_bytes())
        supplementary.append({'path':p,'sha256':hashes[p],'tags':tags(p)})
    # Prior drafts cannot silently supply approved terminology or overwrite IDs.
    current=set(ids); overlaps={}
    for name in ['ui_battle_flow_draft_001.json','ui_finalcut_menu_draft_001.json','ui_title_menu_draft_001.json','ui_pause_confirm_draft_001.json']:
        prior=readj('workspace/text/translation/'+name)
        overlaps[name]=sorted(current & {x['id'] for x in prior['entries']})
    check('48_new_ids_do_not_overlap_four_related_batches',not any(overlaps.values()),overlaps)
    check('read_inputs_unchanged_during_audit',all(sha((ROOT/p).read_bytes())==h for p,h in hashes.items()))
    passed=sum(x['passed'] for x in checks)
    return {'schema_version':1,'review_id':'ui-results-menu-review-001','review_method':'Independent file-only source/FES verification and per-entry semantic review; no preparation helper imported.',
      'review_baseline':hashes,'draft_path':DRAFT,'context_path':CONTEXT,
      'summary':{'entries':48,'independently_scanned_english_shared_FES':len(scanned),'referenced_FES':len(actual_paths),'references':len(actual_refs),
        'mechanical_checks':len(checks),'mechanical_passed':passed,'mechanical_failed':len(checks)-passed,
        'confirmed_high_impact_mistranslations':0,'human_approval_count':0,'runtime':'NOT_RUN','distribution_eligible':False,
        'finding_counts':dict(Counter(e['finding'] for e in units))},
      'checks':checks,'entries':units,'cross_batch_term_and_voice_candidates':TERMS,
      'supplemental_consumer_evidence':supplementary,
      'scope_limits':[
        'All wording, names, terminology, informal voice and alternatives remain unapproved. Semantic review is not approval.',
        'No source, canonical ledger, existing draft, existing report, font, build configuration or ISO was edited. Only two new reports may be created with --write.',
        'The executable reviewer script is new. No UI, emulator, screenshot, focus, window, keyboard or mouse operation occurred.',
        'FES destinations/commands/active flags are static configuration evidence, not executed callback or focus proof.',
        '23 files and 127 references cover these 48 identities, not all result text, all paths or the full localization corpus. Unresolved dynamic labels and absent source keys are not filled.',
        'FES width/height, source length and UTF-16 counts are not confirmed Korean capacity. Glyph coverage, line fit, subtitle timing and runtime presentation remain unverified.',
        'No numbers outside protected scaling prefixes occur in these 48 source/draft strings. Semantic quantifiers such as Most, Another, Own and A Little were reviewed separately.',
        'No rule-based prose normalization or alternative selection was performed. Repeated strings and prior terms require scoped human choices, not last-writer-wins merging.',
      ]}

def markdown(r):
    s=r['summary'];out=['# Results and Championship menu independent review 001','',
      '## Outcome','',
      f"Reviewed all {s['entries']} candidates. Mechanical checks: {s['mechanical_passed']}/{s['mechanical_checks']} passed; {s['mechanical_failed']} failed. Independent source scan: {s['referenced_FES']} referenced FES files and {s['references']} references.",'',
      'No confirmed high-impact mistranslation was found. The useful human-review candidates are the softened dismissal in 이제 나가 봐!, the heavy replay phrase 보며 만끽해라, generic 동작 for fighting moves, and the new 오직 자신 versus the earlier 나 자신 for the identical free-for-all subtitle. These are not automatically selected corrections.','',
      '**Human approvals: 0. Runtime: NOT_RUN. Distribution eligible: false.** Draft and canonical ledger remain unchanged.','',
      '## Consequential navigation distinctions','',
      '- Choose Round: Story -> storydetails.fes; Miniseries -> varietylevel.fes. Both destinations contain the corresponding LEVELSELECT, not an unconditional next-round jump.',
      '- Next Round: Battle ordinary -> battlelevel.fes, sudden-death-named variants -> battleinstructions.fes. Championship closing/main -> champinstructions.fes; deleted -> champlevel.fes, with INITIALISE_LEVEL.',
      '- Continue: championship firstquit -> champlevel.fes without that command on the OPTION. Do not replace the label with Next Round or saved-game resume.',
      '- Finish: Battle/Championship -> battleslydeath.fes/champslydeath.fes with INITIALISE_PAYOFF; these are transition/load screens, not direct main-menu or application exits.',
      '- Quit: Story/Training/Miniseries direct to mainmenu.fes; Battle/Championship first to gamequitconfirm.fes. That confirmation pairs Yes with mainmenu.fes and No with backbutton=true.',
      '- Delete Final Cuts: opens finalcutsmenudelete.fes containing FINALCUTLOAD with deleteonly=true. No all-recordings deletion or automatic worst-film choice is established. View is separately paired with LEVEL_TO_LAST and finalcutoptions.fes.',
      '- Internal WIN/FAIL/CONTINUE/CONTI names are protected identifiers, not substitute source meaning. Retry and Choose Round also occur on success/failure variants contrary to a literal reading of suffixes.','',
      '## Evidence and reproducibility','',
      'The independent script reads original INF slices, verifies all 1,115 canonical extraction records, then checks the selected 48 records, exact tokens/prefix positions, digit payloads, raw FES tags/attributes, and full reference equality. It searches English/shared FES namespaces rather than trusting the supplied reference list. It does not import the drafting/preparation script.','',
      'Run from the project root: `python workspace/scripts/review_ui_results_menu_001.py`. Add `--json` for full audit output. The frozen input hashes prevent reusing semantic conclusions after the draft, context, source, related drafts or ledger change. `--write` creates the two new artifacts exclusively and refuses existing targets.','',
      'Digit comparison has no prose numbers in this batch; seven exact scale-prefix occurrences are protected separately. Meaning-bearing quantifiers and idioms were considered per entry. Source framing includes keys, quote syntax and CRLF; no JSON re-escaping or source normalization is used.','',
      '## Cross-batch candidates, not approvals','']
    for x in TERMS:out += ['- '+x['decision']+': '+x['finding']+' Prior scope/link: `'+x['prior']+'`.']
    out += ['', '## Per-entry review','']
    for e in r['entries']:
        out += ['### '+e['id'],'','- Source: '+e['source'],'- Draft: '+e['draft'],'- Finding: **'+e['finding']+'**. '+e['review']]
        for a in e['alternatives']:out += ['- Unselected alternative `'+a['proposal_id']+'`: '+a['text']]
        out += ['- Actual evidence: '+', '.join('`'+x['path']+':'+str(x['line'])+'` '+x['tag']+'.'+x['attribute'] for x in e['references']), '']
    out += ['## Frozen input SHA-256','']
    for p,h in r['review_baseline'].items():out += ['- `'+p+'`: `'+h+'`']
    out += ['', '## Limits and remaining gates',''] + ['- '+x for x in r['scope_limits']]
    out += ['', 'Machine-readable report: `work/analysis/ui_results_menu_review_001.json`. Consumer supplementary raw tags and all independent checks are recorded there.','']
    return '\n'.join(out)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--json',action='store_true');ap.add_argument('--write',action='store_true');a=ap.parse_args()
    report=audit()
    if a.write:
        targets=[ROOT/'work/analysis/ui_results_menu_review_001.json',ROOT/'docs/ui_results_menu_review_001.md']
        if any(p.exists() for p in targets):raise SystemExit('Refusing to modify existing review artifacts.')
        payloads=[json.dumps(report,ensure_ascii=False,indent=2)+'\n',markdown(report)]
        for p,content in zip(targets,payloads):
            with p.open('x',encoding='utf-8',newline='\n') as f:f.write(content)
    print(json.dumps(report if a.json else report['summary'],ensure_ascii=False,indent=2))
    if report['summary']['mechanical_failed']:raise SystemExit(1)

if __name__=='__main__': main()
