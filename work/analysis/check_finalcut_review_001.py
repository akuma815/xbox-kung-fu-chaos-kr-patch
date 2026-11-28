import json, hashlib, re
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def read(p): return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256((R/p).read_bytes()).hexdigest()
D='workspace/text/translation/ui_finalcut_menu_draft_001.json'
C='workspace/text/reports/ui_finalcut_menu_001/context.json'
d,c=read(D),read(C)
b=read(d['source_baseline']); records={x['id']:x for x in b['records']}
raw=(R/b['source_path']).read_bytes()
checks=[]
def check(name, ok):
 checks.append({'name':name,'pass':bool(ok)})
check('fixed draft hash',sha(D)=='2d5deff99e7266a1e5aeb887747d0b29deeda2f1a6d04f2f866182dd44868446')
check('fixed context hash',sha(C)=='c405a360e1b29905d327cb6601a654b08032aff193f38dcc51142f2d305629f9')
check('baseline hash',sha(d['source_baseline'])==c['baseline_sha256']==d['source_baseline_sha256'])
check('original hash',sha(b['source_path'])==c['source_inf_sha256'])
check('21 unique IDs',len(d['entries'])==len({x['id'] for x in d['entries']})==21)
check('context IDs match',set(x['id'] for x in d['entries'])==set(x['id'] for x in c['entries']))
check('unapproved excluded draft',d['selected_for_build'] is False and d['distribution_eligible'] is False and d['human_approval']=='not_received')
check('canonical blank',all(x['translation']=='' and x['review_state']=='untranslated' for x in read('workspace/text/translation/ko_strings.json')['entries']))
for p,h in c['files'].items(): check('FES hash '+p,sha(p)==h)
settings={x['id']:x for x in read('workspace/text/translation/ui_settings_draft_001.json')['entries']}
notes=[
('no_specific_issue','Music loudness, not soundtrack selection. ReplayMusicVolume/TYPE_VOLUME matches the candidate.',[]),
('no_specific_issue','Sound-effect loudness matches ReplaySoundEffectsVolume/TYPE_VOLUME.',[]),
('no_specific_issue','Character voice loudness matches ReplayCharacterVolume/TYPE_VOLUME.',[]),
('voice_decision','Power/Puny contrasts strong and weak voice. 우렁찬/가냘픈 conveys loud versus thin/delicate rather than an exact weakness insult; consistent with the existing settings candidate, not approved.', ['Compare 가냘픈 목소리 with 힘없는 목소리 for Puny; decide the same scope jointly with sound settings.']),
('voice_decision','Whisper/Scream is retained. The FES property ReplayAngWuVolume is not evidence approving a character name or assigning all menu speech to that person.',[]),
('term_decision','SOUNDTRACK is the playlist-level control; shared 사운드트랙 wording matches sound settings. The subtitle carries the list distinction.',[]),
('voice_decision','Explicit 재생 목록 preserves Playlist; imperative 골라라 is a tone choice. No custom soundtrack availability is promised.',[]),
('term_decision','SOUNDTRACKSONG makes this an individual song control, not a duplicate playlist selector. 곡 is faithful.',[]),
('voice_decision','한 곡 preserves singular song and separates it from the playlist. 깔 is colloquial background-music phrasing, not a shuffle or repeat promise.',[]),
('term_decision','Final Cut is a feature/title candidate only; the label does not need to add 설정 absent from this source title.',[]),
('no_specific_issue','Saved expresses completed state. 저장 완료 preserves it; this title and the SAVE tag do not verify disk-write success.',[]),
('term_decision','Plural Final Cuts is represented as a Korean category label. Original SPECAIL/FIANL spelling remains protected.',[]),
('human_semantic_voice_decision','Lousy performances is directed at the player. 형편없는 활약 preserves the mockery. Editing Room Footage is film-editing imagery; 편집실 영상 may sound like a recording of the room rather than footage in the editing room. The source does not prove deleted scenes or outtakes.', ['Consider 네 형편없는 활약이 담긴 영상을 편집실에서 감상해라! only as an adaptation that relocates the viewing to the room, not as an established correction.', 'Alternatively retain 편집실 영상 and ask a human to judge whether the film-making metaphor is clear in context. Do not substitute 삭제 장면 or NG 영상 without evidence.']),
('term_decision','Plural collection title can use the same Korean category term. Listing and delete-list screens share the ID; this does not establish all their runtime paths.',[]),
('human_high_impact_decision','Question remains a delete prompt, not a save/overwrite prompt. 삭제할까 is informal and must match the chosen menu voice.', ['Compare 파이널 컷을 삭제할까요? only if a polite confirmation register is chosen; do not change silently.']),
('no_specific_issue','Yes is connected to the permanent-delete subtitle, no polarity reversal.',[]),
('no_specific_issue','No is connected to leave-alone subtitle and is the only OPTION with active=true in the FES.',[]),
('human_high_impact_decision','This target and permanence are explicit. 완전히, 영원히 retains the emphatic redundancy. It does not add a claim that all Final Cuts are deleted.', ['Compare 이 파이널 컷을 영구히 삭제한다! as a less repetitive option, with explicit human judgment about losing Forever emphasis.']),
('no_specific_issue','Leave this Final Cut alone is accurately a no-change choice, not a different deletion scope.',[]),
('no_specific_issue','Save action stays distinct from the saved-state title. Six English results FES files link the same label; runtime success is unverified.',[]),
('human_voice_decision','Already and Dummy are retained. 바보야 is direct mockery; acceptable insult strength needs human approval. No named speaker is established. This is a lock attribute on the save OPTION, not the ordinary subtitle.', ['Compare 이미 저장했잖아, 이 바보야! only as a stronger option; current wording is the less intensified candidate. Do not soften or intensify automatically.'])]
review=[]
for e,n in zip(d['entries'],notes):
 x=next(x for x in c['entries'] if x['id']==e['id']); s=records[e['id']]
 check(e['id']+' protected source',x['source_key']==s['key'] and x['source_text']==s['raw_value'] and x['source_line_offset']==s['line_offset'] and x['source_line_size']==s['line_size'] and x['source_raw_line_hex']==s['raw_line_hex'] and raw[s['line_offset']:s['line_offset']+s['line_size']]==bytes.fromhex(s['raw_line_hex']) and hashlib.sha256(bytes.fromhex(s['raw_line_hex'])).hexdigest()==x['source_line_sha256'])
 check(e['id']+' token-free lexical',bool(re.fullmatch(r"[A-Za-z ,?]+",s['raw_value'])) and not re.search(r'[\\<>%{}\[\]\x00-\x1f]',e['draft_text']))
 check(e['id']+' numeric payloads',re.findall(r'\d+',s['raw_value'])==re.findall(r'\d+',e['draft_text'])==[])
 check(e['id']+' trailing spaces',len(s['raw_value'])-len(s['raw_value'].rstrip(' '))==len(e['draft_text'])-len(e['draft_text'].rstrip(' '))==0)
 for ref in x['references']:
  line=(R/ref['path']).read_text(encoding='ascii').splitlines()[ref['line']-1]
  tag=re.search(r'<'+ref['tag']+r'\b[^>]*>',line).group()
  check(e['id']+' reference '+ref['path'],tag==ref['raw_tag_ascii'] and dict(re.findall(r'(\w+)="([^"]*)"',tag))==ref['attributes'] and ref['attributes'][ref['attribute']]==s['key'])
 if 'same_expression_as' in e:
  sid=e['same_expression_as'].split(':',1)[1]
  check(e['id']+' shared wording',e['draft_text']==settings[sid]['draft_text'] and s['raw_value']==records[sid]['raw_value'])
 review.append({'id':e['id'],'source':s['raw_value'],'candidate':e['draft_text'],'finding':n[0],'reason':n[1],'options':n[2],'english_references':[r for r in x['references'] if '/front_end_en/' in r['path']]})
refs=[r for e in c['entries'] for r in e['references']]
out={'review_id':'ui-finalcut-menu-review-001','status':'independent_review_complete_not_approval','human_approval':'not_received','distribution_eligible':False,'selected_for_build':False,'draft_sha256':sha(D),'context_sha256':sha(C),'checks':checks,'checks_passed':sum(x['pass'] for x in checks),'checks_failed':[x for x in checks if not x['pass']],'scope':{'authored_entries':21,'referenced_fes_files':len(c['files']),'all_language_references':len(refs),'english_fes_files':len([p for p in c['files'] if '/front_end_en/' in p]),'english_references':len([r for r in refs if '/front_end_en/' in r['path']]),'note':'Language variants are structural cross-checks, not distinct gameplay paths. No claim of exhaustive runtime routes.'},'entries':review,'limits':['No draft, original, canonical ledger, ISO or UI was modified.','FES active=true indicates declarative initial-active intent, not tested runtime focus.','No glyph, layout, storage, playback, deletion or runtime validation.','No approved terminology or voice. All semantic options require human judgment.','Token-free applies to these lexical strings only, not a resolved grammar for the entire corpus.']}
(R/'work/analysis/ui_finalcut_menu_review_001.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md=['# Final Cut menu independent review 001','','Status: review complete, no human approval. Draft and source unchanged.','','## Result',f"21 entries; {out['checks_passed']} mechanical checks passed; {len(out['checks_failed'])} failed.",'','The separate playlist/song controls, delete polarity and permanence are preserved. Human decisions remain for Final Cut terminology, informal menu voice, editing-room imagery and mocking intensity. No entry is approved or distribution-eligible.','','## Evidence scope',f"36 referenced FES files / {len(refs)} references across de/en/fr, including 12 English FES files / {out['scope']['english_references']} English references. The language variants are structural corroboration, not 36 distinct gameplay paths.",'','Direct source bytes, source IDs/offsets/lengths/line hashes, every recorded raw FES tag and attribute, numeric payload absence, trailing-space absence and six shared settings expressions were checked. The canonical ledger is still entirely blank. No build-selection or ISO integrity audit is claimed beyond the draft flags and no-write scope.','',f'Draft SHA-256: {sha(D)}',f'Context SHA-256: {sha(C)}','','## High-impact details','- confirmdeletefc.fes line 4 pairs Yes with permanent deletion; line 6 pairs No with leave-alone and uniquely marks active="true". This is static default intent, not observed runtime focus or deletion behavior. Both use nextscreen="dummy"; FES alone does not prove the operation handler.','- finalcutoptions.fes lines 12/14 use SOUNDTRACK and SOUNDTRACKSONG with SOUND_AREA_REPLAY. Do not merge playlist and song.','- LOCK_FINALCUTS is a lock attribute on the results save OPTION, not its normal subtitle. Runtime display condition remains outside this review.','- No FES width/height or UTF-16 character count is treated as confirmed Hangul capacity.','','## Per-entry review']
for e in review:
 md += ['', '### '+e['id'],'- Source: '+e['source'],'- Candidate: '+e['candidate'],'- Finding: '+e['finding'],e['reason']]
 md += ['- Option, not an edit: '+v for v in e['options']]
 md += ['- English source: '+', '.join(r['path']+':'+str(r['line'])+' '+r['tag']+'.'+r['attribute'] for r in e['english_references'])]
md += ['','## Boundaries']+['- '+x for x in out['limits']]
(R/'docs/ui_finalcut_menu_review_001.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps({'passed':out['checks_passed'],'failed':out['checks_failed'],'scope':out['scope']},ensure_ascii=False))
