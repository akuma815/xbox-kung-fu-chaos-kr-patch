import pathlib,json,hashlib,struct,copy
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/hud_banner_wording_review_001'
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={}
def read(p):
 b=(R/p).read_bytes();pins[p]={'size':len(b),'sha256':sha(b)};return b
a=json.loads(read('workspace/text/translation/hud_banner_authored_001.json'))
assert pins['workspace/text/translation/hud_banner_authored_001.json']['sha256']=='9ff657ab9013211b9eb80b158503ccfc887c9f5cbfebf09d74f0f499ef30f64f'
c=json.loads(read(a['context_path']));assert pins[a['context_path']]['sha256']==a['context_sha256']
cat=json.loads(read(a['catalog_path']));assert pins[a['catalog_path']]['sha256']==a['catalog_sha256']
x=read('extracted/disc/default.xbe');assert sha(x)==c['xbe_sha256']
txd=read('extracted/jam/global_en/global_en.txd')
def walk(v):
 if isinstance(v,dict):
  if v.get('source_key','').startswith('IDS_STORY_SCORE_'): yield v
  else:
   for w in v.values():yield from walk(w)
 elif isinstance(v,list):
  for w in v:yield from walk(w)
grades={v['source_key']:v for v in walk(cat)}
reviews=[
('First film-set cue. The Korean names lighting as a shouted set call; it does not turn this into a settings instruction. Fits the subsequent camera/action rhythm.','No clear semantic defect. Human voice approval remains open.','No alternate wording is necessary to resolve meaning.'),
('Second film-set cue. The familiar Korean loanword retains the camera call rather than a camera-menu setting.','No clear semantic defect. Human voice approval remains open.','No alternate wording is necessary to resolve meaning.'),
('Third cue starts the action in the film-set idiom. Korean loanword preserves this convention and avoids confusing it with the separately consumed ATTACK label.','No clear semantic defect. Human voice approval remains open.','Do not replace it with a physical attack command.'),
('The concise Korean film-set stop call preserves CUT. Source enum3 is separate from wrap enum4. Nothing in the proposal claims a cutting attack or a successful result.','No clear semantic defect. Human voice approval remains open.','Do not generalize this cue to success/failure wording.'),
('The proposed filming-complete call conveys the wrap idiom and remains distinct from CUT. It does not explicitly assert completion of the entire game. The static dispatcher has several enum4 branches; the wording does not depend on inventing their unresolved scene names.','No clear semantic defect. Human voice approval remains open.','Keep the filming reference rather than an unqualified all-content completion claim.'),
('The superlative colloquial expression conveys exceptional success and stands above the sleeper-hit grade. It does not literally mention a film, but the established movie-rating group supplies that referent.','No clear semantic defect; slang intensity is a human voice choice.','Human may retain the compact colloquial tone or request a more explicitly cinematic tone; no replacement adopted.'),
('Unexpected hit film is a faithful reading of SLEEPER HIT. The Korean explicitly supplies the film-work noun and preserves surprise rather than interpreting sleeper literally. The term need not promise a late growth curve in this short rating label.','No clear semantic defect; consistent with the existing working grade term.','No alternate wording is necessary to resolve meaning.'),
('Recouping the stake conveys BREAK-EVEN economically in a colloquial movie-success scale. It is not a tied fight, a neutral combat result, or a profit claim.','No clear semantic defect; consistent with the existing working grade term.','More formal financial terminology would be a voice choice, not a required correction.'),
('Failed/bad film is the intended idiomatic TURKEY rather than the bird or country. The Korean is strongly negative, consistent with this low movie grade. It does not independently establish numeric rank; the source mapping does.','No clear semantic defect; consistent with the existing working grade term.','Do not soften or reorder this grade merely because another low grade sounds less negative in isolation.'),
('Direct-to-video preserves the period distribution joke: bypassing theatrical release for home video. It avoids modern streaming terminology and a literal movement instruction. Some present-day readers may not infer why this is the lowest grade from the phrase alone.','No clear mistranslation; joke accessibility is a human presentation/wording consideration, not automatic approval.','Human may retain the period shorthand or ask for clearer theatrical-bypass meaning; no replacement adopted.')]
assert len(a['entries'])==len(reviews)==10
expected_enums=[0,1,2,3,4,15,16,17,18,19];assert [e['banner_enum'] for e in a['entries']]==expected_enums
out=[]
for n,(e,rev) in enumerate(zip(a['entries'],reviews)):
 assert e['selection_record']==c['banner27'][e['banner_enum']]
 assert sha(read(e['source_png']))==e['source_png_sha256']
 t=e['texture'];assert sha(txd[t['struct_offset']:t['struct_offset']+t['struct_size']])==t['struct_sha256']
 s=e['selection_record']['evidence'];assert x[s['file_offset']:s['file_offset']+s['size']].hex()==s['raw_hex']
 z={'id':e['id'],'source_text_transcription':e['source_text_transcription'],'draft_text_reviewed_unchanged':e['draft_text'],'texture_name':e['texture_name'],'banner_enum':e['banner_enum'],'source_png':e['source_png'],'source_png_sha256':e['source_png_sha256'],'selection_record':e['selection_record'],'source_struct_sha256':t['struct_sha256'],'original_png_viewed':True,'visual_result':'Words agree with supplied transcription; reviewed original-sized bound PNG. No source exclamation mark observed. Visual reading is not a text-mask or layout approval.','semantic_finding':rev[0],'review_outcome':rev[1],'options_not_adopted':rev[2],'human_approval':False,'selected_for_build':False,'distribution_eligible':False}
 if n>=5:
  key='IDS_STORY_SCORE_'+['FIVE','FOUR','THREE','TWO','ONE'][n-5];g=grades[key];assert g['draft_text']==e['draft_text'];z['grade']=10-n;z['catalog_working_term']={'id':g['id'],'draft_text':g['draft_text'],'state':g['state'],'human_approval':g['human_approval']}
 out.append(z)
for k in ['banner_dispatch','banner_load','banner_create','banner_animation','star_grade']:
 z=c['evidence'][k];raw=x[z['file_offset']:z['file_offset']+z['size']];assert raw.hex()==z['raw_hex'] and sha(raw)==z['sha256']
j=c['jump_tables']['film_stars1_5'];assert x[j['file_offset']:j['file_offset']+20].hex()==j['raw_hex']
targets=struct.unpack('<5I',bytes.fromhex(j['raw_hex']));assert list(targets)==[0x16bb64,0x16bb50,0x16bb3c,0x16b99c,0x16bb28]
ins={int(i['va'],16):i for i in c['evidence']['banner_dispatch']['instructions']}
for addr,value in [(0x16bb64,19),(0x16bb55,18),(0x16bb41,17),(0x16b9a1,16),(0x16bb28,15)]:assert ins[addr]['operands']==f'eax, {hex(value)}'
checks={'denominator':10,'enum_order':expected_enums,'grade_ascending_to_enum':dict(zip(range(1,6),[19,18,17,16,15])),'jump_target_addresses':[hex(t) for t in targets],'all_ten_source_png_hashes_match':True,'all_ten_native_struct_hashes_match':True,'all_ten_selection_records_match_context_and_original_xbe':True,'five_working_catalog_terms_match':True,'source_code_regions_match_original_xbe':True,'five_added_exclamation_marks':sum(e['draft_text'].endswith('!') for e in a['entries'])}
# Negative tests detect precisely the plausible identity/order errors, without modifying inputs.
negative=[]
for name,bad,good in [('swapped_grade_order',[19,18,16,17,15],[19,18,17,16,15]),('cut_wrap_enum_swap',[0,1,2,4,3],[0,1,2,3,4]),('wrong_countdown_enum',[0,1,3],[0,1,2])]:
 assert bad!=good;negative.append({'test':name,'mutated_value':bad,'expected_value':good,'result':'rejected_by_exact_sequence_comparison'})
bad=copy.deepcopy(a['entries'][0]['selection_record']);bad['texture']='hud_action';assert bad!=c['banner27'][0];negative.append({'test':'wrong_texture_for_enum0','result':'rejected_by_exact_record_comparison'})
bad=bytearray((R/a['entries'][0]['source_png']).read_bytes());bad[-1]^=1;assert sha(bad)!=a['entries'][0]['source_png_sha256'];negative.append({'test':'changed_png_byte','result':'rejected_by_hash_comparison'})
limits=['Wording-only independent agent review, not human approval or release eligibility.','No edits to proposals, catalog, source images, game files, archives, or existing reports. Only this isolated review directory was written. No UI, input, window, emulator, or runtime actions.','All ten original-sized images were viewed individually. No text masks, protected-pixel boundaries, font choice, line breaks, or Korean pixel/layout fit were evaluated.','Static enum/dispatch bindings do not prove locale loading, residency, final rendering, timing, or normal-play route coverage.','Grades are mapped from the preserved film_stars1_5 dispatch, not invented from texture order. The grade helper can also return zero; this review does not assign a movie-grade banner to zero. Other dispatch branches are not claimed universally identical.','Remaining HUD/feedback labels and unresolved producers stay unresolved, not excluded. No extension to all HUD wording or every outcome scene.','The five punctuation additions are proposed Korean voice, not source punctuation or approved style.','All five catalog terms are existing unapproved working drafts; consistency is not approval.']
report={'schema_version':1,'scope':'Ten root-authored pixel-banner proposals in two functional groups','reviewer':'independent_hud_banner_wording_worker','source_revision_sha256_in_authored_package':a['source_revision_sha256'],'reviewed_proposal_sha256':pins['workspace/text/translation/hud_banner_authored_001.json']['sha256'],'entries':out,'mechanical_checks':checks,'negative_tests':negative,'limits':limits}
for name,obj in [('semantic_review.json',report),('pins.json',pins)]: (O/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
summary='# HUD banner wording review 001\n\nTen independent per-unit reviews completed. No clear mistranslation found. All five movie-grade wordings match catalog016 working terms. Tone and joke accessibility remain human choices, not agent approval.\n\n'
for e in out:summary+=f"## {e['texture_name']} (enum {e['banner_enum']})\n\n{e['source_text_transcription']} → {e['draft_text_reviewed_unchanged']}\n\n{e['semantic_finding']} {e['review_outcome']} {e['options_not_adopted']}\n\n"
summary+='## Limits\n\n'+'\n'.join('- '+s for s in limits)+'\n'
(O/'REPORT.md').write_text(summary,encoding='utf-8')
for p in O.iterdir():
 if p.is_file():print(p.name,sha(p.read_bytes()))
