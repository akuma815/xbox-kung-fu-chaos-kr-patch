import json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def ref(p): return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}
FLAGS = dict.fromkeys(['source_verified','human_approval','human_approved','subtitle_eligible','game_selection','selected_for_build','translation_eligible','distribution_eligible','auditory_review'],False)
DIRS = ['global_5star_speech_transcription_001','adventure_remaining_speech_transcription_002','conditional_dialogue_review_001']
inputs = {str(p.relative_to(ROOT).as_posix()):sha(p) for d in DIRS for p in (ROOT/'work'/d).iterdir() if p.is_file()}
context_paths = ['docs/character_names_review_002.md','docs/bio_shao_draft_002.md','docs/level_scifi_tomb_forest_instructions_draft_001.md','work/remaining_source_units_context_001/terminology_context.json']
for name in context_paths: inputs[name]=sha(ROOT/name)

# Individually authored clauses. This script only serializes these fixed authored
# decisions and copies source evidence; it does not transform translated prose.
# Each tuple is source segment index, start/end word indices (exclusive), Korean,
# applicability condition, and hearing/review question.
AUTHORED = [
('GLOBAL-5STAR-01',DIRS[0],'5star_01',[
 (0,0,7,'내 영화는 걸작이 될 거야!','Only if the movie/masterpiece prediction is confirmed.','Is gonna the exact spoken form? Confirm my movie and masterpiece; do not turn a future claim into a finished achievement.'),
 (1,0,8,'내 작품이 무척 자랑스럽겠지!','Only if the director says the addressee must be proud of the director’s work.','Confirm very proud of my work and the must inference. This is self-credit, not praise of the player’s work.')]),
('GLOBAL-5STAR-02',DIRS[0],'5star_02',[
 (0,0,9,None,'Held: the opening question’s wording and intended relation remain unresolved.','Does the audio actually say Did you see what I told you to do? What is see referring to? Do not substitute did, do, or a guessed instruction-compliance sentence.'),
 (0,9,18,'여기서 더 잘하면 바로 내가 되겠군!','Only if If you were any better, you would be me is confirmed as the director’s self-aggrandizing comparison.','Confirm were any better and would be me. No reward, unlock or gameplay improvement is implied.')]),
('GLOBAL-5STAR-03',DIRS[0],'5star_03',[
 (0,0,4,'네 스타일이 마음에 드는군!','Meaning-conditioned only: the speaker likes the addressee’s style. This does not verify or repair I liking your styling.','What are the exact verb and styling words? Does styling mean general style here, rather than a specific action or costume? Hold this candidate if that meaning differs.'),
 (0,4,14,'이 위대한 감독을 아주 뿌듯하게 만드는구나!','Only if the director describes himself as this very great director and says the addressee makes him very proud.','Confirm this very great director and a very proud man. Korean keeps comic self-importance without adding a new achievement.')]),
('GLOBAL-5STAR-04',DIRS[0],'5star_04',[
 (0,0,8,'할리우드 개들이 네 문 앞에 와서 짖어 대면,','Only if the Hollywood dogs / barking at your door metaphor is confirmed. This is an incomplete conditional clause, not a display-ready line.','Confirm Hollywood dogs, come barking and at your door. Keep the dogs metaphor rather than replacing it with recruiters or an invented insult.'),
 (0,8,15,None,'Held: confirm the reported speech, proper name and sense of master before choosing Korean for this clause.','Does the audio say tell them Shao Ting is my master? Is my the addressee’s quoted first person? Does master mean teacher/mentor (스승) or owner/master (주인) in the dog joke? Canonical 샤오 팅 does not verify the hearing or English spelling.'),
 (1,0,1,'멍!','Only if the final interjection is a deliberate Woof bark.','Confirm Woof rather than another exclamation; its machine timing is not a mouth-timing interval.')]),
('GLOBAL-5STAR-05',DIRS[0],'5star_05',[
 (0,0,2,'아, 기뻐라!','Only if Oh joy is confirmed as a joyful exclamation.','Confirm Oh joy and delivery; no sarcastic intent is established.'),
 (0,2,13,'이러니 내 은행 지점장이, 아니 내가 정말 행복하잖아!','Only if the bank manager to me self-correction is confirmed.','Confirm my bank manager, I mean me, so happy. Keep the financial slip and correction; no actual payout, balance, payment or mechanic is established.')]),
('ADVENTURE-3STAR-01',DIRS[1],'3star_01',[
 (0,0,10,'제법 빠르긴 한데, 저 흡혈귀들한테 피를 몽땅 빨릴 뻔했군!','Only if the contrast and vampires almost sucked you dry are confirmed.','Confirm You’re, vampires and sucked you dry; Korean interprets the vampire image as near blood-draining, not an actual death or a numeric health effect.'),
 (1,0,1,'어이쿠!','Only if the final interjection is Whoops.','Confirm the separate Whoops and its comic reaction; no new action is implied.')]),
('ADVENTURE-3STAR-02',DIRS[1],'3star_02',[
 (0,0,3,'뛰어, 뛰어, 뛰어!','Only if all three Run repetitions are spoken commands.','Confirm repetition count. The second run has a zero-length machine word interval and cannot supply subtitle timing.'),
 (0,3,5,'아, 휴!','Only if Oh phew is the actual relieved interjection.','Confirm both sounds and relief rather than silently correcting the ASR.'),
 (0,5,11,None,'Held: out there alive does not settle the spatial/escape relation.','Does the audio say made it out there alive or a different wording? Is this getting out of danger alive, or reaching somewhere alive? Do not silently insert of or translate it as escape before hearing resolves the relation.'),
 (1,0,1,'와!','Only if Whoa is an exclamation of amazement/relief, not a stop command.','Confirm Whoa and its function. Hold the candidate if it is an instruction to stop.')]),
('ADVENTURE-5STAR-01',DIRS[1],'5star_01',[
 (0,0,3,'겁도 없이 무덤을 터는군!','Only if Fearless tomb robbing praises fearless tomb-robbing.','Confirm Fearless tomb robbing and whether it evaluates the just-completed action; no separate named reward is inferred.'),
 (0,3,13,'이제 저 멍청한 흡혈귀들한테 더는 돈을 안 줘도 되겠어!','Only if the director says he no longer has to pay those stupid vampires.','Confirm don’t have to pay and anymore. Retain selfish payment joke without asserting that vampires are killed or a gameplay wage mechanic exists.')]),
]

records=[]
for ident,d,suffix,clauses in AUTHORED:
    base=ROOT/'work'/d
    rawpath=base/(suffix+'_asr_raw.json'); raw=read(rawpath)
    identity=read(base/'source_identity.json')
    member=next(m for m in identity['members'] if m['suffix']==suffix)
    model=read(base/'model_pins.json')
    rec={'id':ident,'state':'conditional_review_only','authorship':'Individually authored conditional sample; not human-evaluated or approved production wording.',**FLAGS,
      'source':{'raw_asr':ref(rawpath),'source_identity':ref(base/'source_identity.json'),'original_iso_path':identity['iso'],'recorded_original_iso_sha256':identity['recorded_original_iso_sha256'],'whole_iso_hash_recomputed_here':False,'archive':identity['archive'],'archive_sha256':identity['archive_sha256'],'member':member,'source_riff':ref(base/(suffix+'_source.wav')),'asr_pcm_file':ref(base/(suffix+'_16k_mono.wav')),'pcm_payload_sha256_from_asr':raw['pcm_sha256'],'decode_map':ref(base/(suffix+'_decode_map.json')),'model_pins':ref(base/'model_pins.json'),'model_identity_and_file_hashes':model,'report':ref(base/'REPORT.md')},
      'raw_asr_verbatim_object':raw,'clauses':[]}
    assert sha(base/(suffix+'_source.wav'))==member['source']['sha256']
    assert raw['model_revision']==model['revision']
    for n,(seg,a,b,ko,condition,question) in enumerate(clauses,1):
        s=raw['segments'][seg]; assert 0 <= a < b <= len(s['words']); words=s['words'][a:b]
        rec['clauses'].append({'id':ident+'-C'+str(n),'segment_json_pointer':'/segments/'+str(seg),'word_indices_zero_based_half_open':[a,b],'exact_machine_clause':''.join(w['word'] for w in words),'asr_word_start_seconds':words[0]['start'],'asr_word_end_seconds':words[-1]['end'],'segment_start_seconds':s['start'],'segment_end_seconds':s['end'],'timing_status':'PCM-relative ASR provenance only; not audible onset, silence, subtitle or mouth timing','korean_conditional_draft':ko,'condition':condition,'review_question':question,'state':'held_for_source_review' if ko is None else 'conditional_review_only',**FLAGS})
    records.append(rec)

prior=ROOT/'work/conditional_dialogue_review_001/hypotheses.json'
old=read(prior); oldgold=next(x for x in old['hypotheses'] if x['hypothesis_id']=='ENDING-02-GOLD')
data={'schema':'conditional_outro_translation_002.v1','scope':'Eight new per-clip records: five GLOBAL five-star and three adventure grade-three/five alternatives. No continuous monologue. Not full ending coverage.',**FLAGS,
 'authoring_scope':'Bounded conditional review samples only, not approved production assignment or translation selection.',
 'voice':'Proposed original B-movie director voice: self-important comic banmal. No caricatured Korean accent. Prior quick banmal and canonical 샤오 팅 are consistency inputs, not new hearing evidence.',
 'context_sources':[ref(ROOT/n) for n in context_paths],
 'timing_policy':'All selected segment/word times are copied from frozen ASR for locating review. No subtitle/display/phoneme timings or rendering are authored.',
 'alternatives_policy':'Every clip is a separate selectable alternative. File ordering is not runtime sequencing or actual selected-variant evidence.',
 'inherited_4star02':{'source':ref(prior),'json_pointer':'/hypotheses/'+str(old['hypotheses'].index(oldgold)),'hypothesis_id':'ENDING-02-GOLD','policy':'Reference only: existing conditional Korean is not rewritten or duplicated; not counted among eight new records.',**FLAGS},
 'excluded_4star01':{'source':ref(prior),'hypothesis_id':'ENDING-01-JOKE-HOLD','korean_conditional_draft':None,'policy':'Unresolved pun unchanged and not newly translated.',**FLAGS},
 'records':records}

def write(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
write('drafts.json',data)
write('input_pins.json',inputs)
lines=['# 조건부 결과·마무리 대사 검토표','', '신규 8개 클립의 의미 조건부 초안이다. 실제 청취·사람 승인·자막 채택·게임 선택은 모두 하지 않았다. 영어는 단일 ASR 가설이며 교정하지 않았다. 각 클립은 별도 대체 대사이고 이어지는 독백이 아니다.','', '원본·모델·PCM·원시 ASR SHA-256, 원시 토큰과 확률, 구간 위치는 drafts.json에 보존했다. 시간은 검토 위치용이며 자막·입 모양·실행 시각이 아니다. 모든 승인/채택 플래그는 false다.','']
for rec in records:
    lines += ['## '+rec['id'],'', '원본 멤버: '+rec['source']['member']['source']['name'], '원본 멤버 SHA-256: '+rec['source']['member']['source']['sha256'], 'ASR: '+rec['source']['raw_asr']['path'], 'ASR SHA-256: '+rec['source']['raw_asr']['sha256'], '모델: '+rec['source']['model_identity_and_file_hashes']['repo']+' @ '+rec['source']['model_identity_and_file_hashes']['revision'],'', '원시 영어 구간 (JSON 인용, 앞 공백 보존):']
    for s in rec['raw_asr_verbatim_object']['segments']: lines += [f'- {s["start"]}..{s["end"]}: '+json.dumps(s['text'],ensure_ascii=False)]
    for c in rec['clauses']:
        lines += ['', '### '+c['id'], f'검토 위치: {c["asr_word_start_seconds"]}..{c["asr_word_end_seconds"]}초, '+c['segment_json_pointer']+', 단어 범위 '+str(c['word_indices_zero_based_half_open']), '원시 절: '+json.dumps(c['exact_machine_clause'],ensure_ascii=False), '한국어 조건부 후보: '+(c['korean_conditional_draft'] if c['korean_conditional_draft'] is not None else '보류 (null)'), '적용 조건: '+c['condition'], '청취·의미 검토 질문: '+c['review_question']]
    lines += ['']
lines += ['## 기존 대사와 경계','', '4star02: work/conditional_dialogue_review_001/hypotheses.json의 ENDING-02-GOLD를 그대로 참조한다. 재작성하거나 신규 8개에 합산하지 않았다.', '4star01: ENDING-01-JOKE-HOLD의 미해결 말장난은 그대로 보류한다. 새 한국어 말장난을 만들지 않았다.', '', '샤오 팅은 기존 표기를 유지할 대상이다. GLOBAL 04의 실제 고유명 청취·영문 철자, master의 스승/주인 의미는 별도 검토 대상이며 후보 채택으로 해결하지 않는다.', '', '글자 배치·길이·폰트·제어 토큰·표시 종료·실제 선택 분기는 검사하지 않았다. 원문 청취 확인 후에도 의미·말투·사람 승인과 별도 자막/게임 검증이 필요하다. 원본, 기존 증거, 모델, 게임 파일은 변경하지 않았다.']
(OUT/'WORKSHEET.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
assert len(records)==8 and len(set(r['id'] for r in records))==8
assert all(sha(ROOT/name)==h for name,h in inputs.items())
assert read(prior)==old
assert all(r['raw_asr_verbatim_object']==read(ROOT/r['source']['raw_asr']['path']) for r in records)
write('verification.json',{'input_count':len(inputs),'all_inputs_unchanged':True,'new_clip_records':8,'null_clauses':[c['id'] for r in records for c in r['clauses'] if c['korean_conditional_draft'] is None],'raw_asr_objects_equal':True,'source_riff_hashes_match_frozen_member_hashes':True,'original_iso_rehashed':False,'model_files_rehashed_here':False,'model_pins_preserved':True,'all_flags_false':True,'inherited_4star02_unchanged':True,'4star01_unchanged_and_untranslated':True,'audio_playback_or_asr':False,'srt_or_rendering':False,'original_or_game_changes':False,'outputs':[ref(OUT/n) for n in ['build_worksheet.py','drafts.json','input_pins.json','WORKSHEET.md']]})
print('Wrote eight records; input hashes unchanged; all flags false.')
