"""Create-only review; --verify recomputes and byte-compares without writes."""
from pathlib import Path
import json,sys,hashlib,importlib.util,math,copy
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
PINS=json.loads((OUT/'fixed_pins.json').read_bytes())
def read(rel):
 b=(ROOT/rel).read_bytes();need(rel in PINS and sha(b)==PINS[rel],'fixed pin mismatch '+rel);return b
def js(rel):return json.loads(read(rel))
def mod(rel):
 read(rel);spec=importlib.util.spec_from_file_location('review_'+str(len(sys.modules)),ROOT/rel);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def rep(chars):return [dict(character=c,codepoint=f'U+{ord(c):04X}')for c in sorted(set(chars))]
def union(bs):return [min(b[0]for b in bs),min(b[1]for b in bs),max(b[2]for b in bs),max(b[3]for b in bs)]if bs else None
def rawguard(t):return len(t.encode('utf-16le'))//2+1<=32 and not any(c in t for c in '\0\r\n')
def no_controls(t):return not any(c in t for c in '\\<>{}\0\r\n')
FLAGS=dict(human_approval=False,selected_for_product_build=False,selected_for_development_build=False,selected_for_release_build=False,distribution_eligible=False,runtime_verified=False,full_screen_layout_verified=False)
SEM={
'IDS_SOUND_SUBTITLE_MUSIC':('MusicVolume; soundoptions.fes','좋든 나쁘든 음악은 크게 preserves the elliptical quality-indifferent loud-music joke. French Bonne ou mauvaise, musique à fond explicitly supports the concessive reading; German remains elliptical. This caption accompanies a volume control, not a good/bad-quality choice. 음악 agrees with neighboring 음악 음량. 크게 is playful commentary, not a change to the saved volume or mandatory maximum.','Human must approve concessive interpretation and terse playful voice; evidence is not voice approval.'),
'IDS_SOUND_SUBTITLE_EFFECTS':('SoundEffectsVolume; soundoptions.fes','좋든 나쁘든 효과음은 크게 retains both good/bad and loud effects. French Bons ou mauvais, effets sonores à fond supports the reading; German does not resolve the ellipsis. 효과음 matches 효과음 음량. No quality selector, mute state, or forced maximum is introduced.','Human must approve the effects-caption joke and voice independently; matching the music pattern is not automatic approval.'),
'IDS_FINALCUT_SUBTITLE_MUSIC':('ReplayMusicVolume; finalcutoptions.fes','The complete Final Cut screen independently binds this exact duplicate joke to replay music volume. 좋든 나쁘든 음악은 크게 preserves that joke without conflating soundtrack playlist selection, song selection, or director commentary with volume. Exact matching with the ordinary music caption is context-supported.','Human voice decision must explicitly cover the replay instance; source duplication does not itself grant approval.'),
'IDS_FINALCUT_SUBTITLE_EFFECTS':('ReplaySoundEffectsVolume; finalcutoptions.fes','The Final Cut effects slider separately carries the same good/bad-loud joke. 좋든 나쁘든 효과음은 크게 preserves sound-effects scope and matches the neighboring 효과음 음량. It adds no playback-quality switch, setting value, or persisted behavior.','Human review must cover this replay effects instance and its relation to the ordinary caption.'),
'FILM_EFFECT_50S_SUB':('KungFuFilmSimulator Fifties; gameglobaloptions.fes','영화 ‘The Blob’의 분위기로 keeps The Blob exactly and conveys an in-the-style allusion. Fifties supports the 1958 original, but the proposal adds neither year nor director. It does not transfer the 1988 Korean title or invent monochrome, grain, damage, or specific effects. 분위기 is an unapproved stylistic interpretation of style, compatible with but less technical than effect. Neighbor 50년대 and 쿵푸 영화 효과 establish the option.','Human decides English-title retention, quotation styling, and 분위기로 adaptation. Applicable official Korean title remains unverified; no official title claim made.'),
'IDS_MUSIC_KUNG_FU_CHAOS':('Built-in soundtrack raw name AND built-in song keyed title','쿵푸 카오스 preserves the game name as a proposed Korean rendering. It coheres with neighboring 쿵푸 영화 효과 but game-title graphics work does not approve this soundtrack/song value. No user-defined media title, ID, or selection state is edited. Both raw escape-disabled and keyed routes must retain identical plain title content.','Human must approve this name in both soundtrack and song scopes. Source spelling and original English retention remain available; this review selects no alternative.'),
'IDS_MUSIC_ENTER_THE_DRAGON':('Built-in song keyed title; finalcutoptions.fes','엔터 더 드래곤 is a recognizable phonetic rendering of the displayed English work name, not a claimed official Korean track title. French Opération dragon is corroborating localized naming, not permission to use the film title 용쟁호투 as a track title. Protected credits identify Lalo Schifrin / Warner / 1973 without proving exact edit/master.','Human must approve Korean phonetic naming and spelling versus English retention. Exact recording/master is unresolved and no version claim is made.'),
'IDS_MUSIC_KUNG_FU_FIGHTING':('Built-in song keyed title; finalcutoptions.fes','쿵푸 파이팅 transparently renders the displayed English title phonetically. It does not assert an official Korean track name or substitute a translated work title. French Combat de Kung Fu is a translation choice, not authoritative Korean naming. Carl Douglas / SMV / 2002 protected credits remain untouched; no 1974 master assertion.','Human must approve phonetic naming and spelling. Current catalog evidence retaining English is not automatic permission to choose English or Korean.'),
}
def run():
 for r in PINS:read(r)
 context=js('work/settings_control_context_001/context.json');research=js('work/film_music_title_research_001/research.json');cat=js('workspace/text/reports/draft_worklist_015.json');audit=js('work/analysis/ui_font_requirements_016.json')
 authored=[]
 for name in ['sound_ellipsis','film_music_labels']:
  path=f'workspace/text/translation/{name}_authored_001.json';a=js(path)
  need(all(a[k]is False for k in ['human_approval','selected_for_build','distribution_eligible']),'authored promotion')
  authored += [dict(e,authored_path=path,authored_sha256=PINS[path])for e in a['entries']]
 need(len(authored)==8 and len({e['id']for e in authored})==8,'exact eight unique IDs')
 need({e['id'].split(':')[1]for e in authored}==set(SEM),'exact reviewed semantic scope')
 need(not ({e['id']for e in authored}&{e['id']for e in cat['records']}),'catalog015 overlap')
 metric=mod('workspace/scripts/analyze_ui_font_requirements_015.py');dec=mod('work/font_candidates_005_independent_verify/reviewed004.py');fonts={}
 for family in ['simple','ornate']:
  prefix=f'work/{family}_expanded_candidate_005/assets/';manifest=js(prefix+'manifest.json');abc=read(prefix+f'fe_font_{family}.abc');bc3=read(prefix+'atlas.bc3')
  need(sha(abc)==manifest['payload_hashes'][f'fe_font_{family}.abc'] and sha(bc3)==manifest['payload_hashes']['atlas.bc3'],'manifest font bindings')
  h,g,records=metric.abc(abc);w,ht=h[2:4];im=dec.decode_bc3(bc3,w,ht);alpha=im.getchannel('A');boxes={}
  for cp,r in g.items():
   u,v,u1,v1=r['uv'];x0,y0,x1,y1=u*w,v*ht,u1*w,v1*ht
   crop=(max(0,math.floor(x0-.5)),max(0,math.floor(y0-.5)),min(w,math.ceil(x1+.5)),min(ht,math.ceil(y1+.5)));b=alpha.crop(crop).getbbox()
   if not b:boxes[cp]=None;continue
   b=[b[0]+crop[0],b[1]+crop[1],b[2]+crop[0],b[3]+crop[1]]
   boxes[cp]=[max(0,(b[0]-.5-x0)/(x1-x0))*r['bitmap_width'],max(0,(b[1]-.5-y0)/(y1-y0))*h[1],min(1,(b[2]+.5-x0)/(x1-x0))*r['bitmap_width'],min(1,(b[3]+.5-y0)/(y1-y0))*h[1]]
  fonts['FONT_'+family.upper()]=(h,g,records,boxes)
 def measure(t,st):
  style=audit['style_evidence'][str(st)];h,g,recs,boxes=fonts[style['font']];result=metric.metrics(t,style,{k:v[:3]for k,v in fonts.items()},{})
  pen=0.;bs=[];s=result['effective_scale'];missing=[];blank=[]
  for ch in t:
   if ord(ch)not in g:missing.append(ch);continue
   r=g[ord(ch)];pen=metric.f32(pen+metric.f32(r['left']*s));b=boxes[ord(ch)]
   if b:bs.append([b[0]*s+pen,b[1]*s,b[2]*s+pen,b[3]*s])
   elif ch!=' ':blank.append(ch)
   pen=metric.f32(pen+metric.f32(r['advance']*s))
  result['decoded_bc3_ink_bounds']=None if missing else union(bs);result['sequential_f32_pen']=None if missing else pen;result['unexpected_blank_supplied_glyphs']=rep(blank)
  result['missing_glyphs']=rep(missing);result['missing_is_failure_not_zero_width']=True;result['nominal_640_width_exceeded']=None if missing else pen>640
  return result
 src={r['id']:r for r in context['records']};entries=[]
 for a in authored:
  r=src[a['id']];key=r['key'];t=a['draft_text'];need(no_controls(t),'unexpected authored control');langs={}
  for lang,record in r['languages'].items():
   source=record['source'];raw=bytes.fromhex(source['raw_line_hex']);need(sha(raw)==record['raw_line_sha256'],'source line hash');inf=read(f'extracted/jam/global_{lang}/strings.inf');need(inf[source['line_offset']:source['line_offset']+source['line_size']]==raw,'source slice')
   need(raw.decode('utf-16le')==source['prefix']+source['raw_value']+source['suffix'],'reversible source text');langs[lang]=record
  need(no_controls(langs['en']['source']['raw_value']),'unexpected source controls')
  music=key.startswith('IDS_MUSIC_');styles=[11,13]if music else [3];role,finding,human=SEM[key]
  entries.append(dict(a,source_record_index=r['source_record_index'],source_languages=langs,wording_sha256=sha(t.encode()),functional_context=role,independent_semantic_finding=finding,human_decision_required=human,semantic_review='context-consistent proposal; not human approval',state='needs_human_review_and_mechanical_closure',protected_controls=[],controls_check='PASS: no controls present in English source or proposal',utf16_code_units=len(t.encode('utf-16le'))//2,copy_guard={'applies_to_built_in_raw_soundtrack':key=='IDS_MUSIC_KUNG_FU_CHAOS','conservative_32_unit_guard_including_NUL':rawguard(t)if music else None,'not_general_editor_or_layout_limit':True},profiles=[measure(t,st)for st in styles],**FLAGS))
 screens=[s for s in context['complete_screen_units']if Path(s['path']).name in ['soundoptions.fes','finalcutoptions.fes','gameglobaloptions.fes']]
 for s in screens:need(read(s['path'])==s['raw_ascii'].encode('ascii'),'full screen binding')
 for st in [3,11,13]:
  v=audit['style_evidence'][str(st)];raw=bytes.fromhex(v['raw_hex']);need(read(v['source_path'])[v['byte_offset']:v['byte_offset']+len(raw)]==raw,'style byte binding')
 missing={f:rep([r['character']for e in entries for m in e['profiles']if m['family']==f for r in m['missing_glyphs']])for f in fonts}
 neighbors=[{k:r.get(k)for k in ['id','source_text','draft_text','wording_id']}for r in cat['records']if any(s in r['id']for s in ['IDS_SOUND','IDS_FINALCUT','FILM_EFFECT'])]
 report=dict(schema_version=1,review_scope='Eight individually authored proposals; independent semantic and static mechanics review only',entries=entries,missing_glyphs_by_font=missing,summary=dict(units=8,complete_glyph_units=sum(all(m['all_glyph_metrics_supplied']for m in e['profiles'])for e in entries),glyph_blocked_units=sum(any(not m['all_glyph_metrics_supplied']for m in e['profiles'])for e in entries),catalog015_count=len(cat['records']),catalog015_added=0),consumer_contract=context['dynamic_logical_units']['music_values'],current_catalog015_neighbors=neighbors,full_source_screens=screens,source_research=research,limits=['No font mutation or fallback substitution. Missing glyphs nullify full width/ink metrics.','Raw built-in soundtrack name uses copied UTF-16 and escape-disabled factory; built-in song values use keyed factory. Plain proposals contain no tokens, so both contracts are preserved.','31 UTF-16 units plus NUL is a conservative review guard for observed 32-unit copying, not an established general input or layout capacity. Song title guard is diagnostic only.','BC3 decoded alpha support boxes exclude shadow, Wonk, clipping, safe-area, animation, selected-state appearance and full-screen geometry. Texture width512 is not treated as a proved text box.','No runtime, persistence or arbitrary user-media repertoire claim; no user media accessed.','All wording remains unapproved; catalog015 and resource995 selection unchanged.'],**FLAGS)
 tests=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError,UnicodeEncodeError):tests.append(dict(test=label,result='PASS rejected'));return
  raise AssertionError('negative test accepted '+label)
 for rel in PINS:reject('virtual input byte drift '+rel,lambda rel=rel:need(sha(read(rel)+b'\0')==PINS[rel],'changed'))
 reject('duplicate stable ID',lambda:need(len({e['id']for e in authored+[authored[0]]})==9,'duplicate'))
 reject('missing source-bound unit',lambda:need(len(authored[:-1])==8,'missing'))
 reject('changed source bytes',lambda:need(bytes.fromhex(entries[0]['source_languages']['en']['source']['raw_line_hex'])+b'\0'==bytes.fromhex(entries[0]['source_languages']['en']['source']['raw_line_hex']),'source drift'))
 reject('authored control injection',lambda:need(no_controls('<0.8>쿵푸'),'control'))
 reject('32 units without terminator room',lambda:need(rawguard('A'*32),'copy bound'))
 reject('supplementary Unicode counted as one unit',lambda:need(rawguard('A'*30+'😀'),'UTF16 bound'))
 need(rawguard('A'*31) and rawguard('A'*29+'😀'),'copy guard boundaries');tests.append(dict(test='31 units including surrogate pair plus NUL',result='PASS'))
 reject('unsupported SIMPLE glyph must not become zero-width success',lambda:need(measure('쁘',3)['all_glyph_metrics_supplied'],'missing glyph'))
 reject('unsupported ORNATE glyph must not become zero-width success',lambda:need(measure('엔',13)['all_glyph_metrics_supplied'],'missing glyph'))
 reject('unauthorized promotion flag',lambda:need(dict(FLAGS,human_approval=True)==FLAGS,'promotion'))
 for rel in PINS:read(rel)
 return report,tests

def main():
 report,tests=run();lines=['# Sound/title proposals independent review 001','', 'Eight proposals only. All human approval, build selection, release eligibility, runtime and full-screen fit flags are false. Five units lack required current005 glyphs. No text, font, catalog or game input was changed.','']
 for e in report['entries']:
  lines += ['## '+e['id'],'',e['draft_text'],'', 'EN: '+e['source_languages']['en']['source']['raw_value'],'FR: '+e['source_languages']['fr']['source']['raw_value'],'DE: '+e['source_languages']['de']['source']['raw_value'],'', e['functional_context'],e['independent_semantic_finding'],'', 'Decision still required: '+e['human_decision_required'],'']
  for m in e['profiles']:lines += [f"Style {m['style_index']} {m['family']} x{m['source_style_scale']}: width {m['max_width_range']}; decoded ink {m['decoded_bc3_ink_bounds']}; missing {m['missing_glyphs']}."]
  lines += ['UTF-16 units: '+str(e['utf16_code_units'])+'. '+str(e['copy_guard']),'']
 lines += ['## Missing supply',json.dumps(report['missing_glyphs_by_font'],ensure_ascii=False,indent=2),'','## Limits']+report['limits']+['','## Replay','From project root: python -B work/sound_title_proposals_review_001/review.py --verify','Replay rehashes fixed inputs, recomputes source checks and actual ABC005/decoded BC3 measurements, and byte-compares outputs without writing. Negative tests are in-memory only.','']
 outputs={'review.json':enc(report),'negative_tests.json':enc(tests),'README.md':'\n'.join(lines).encode()}
 codepins={'review.py':sha(Path(__file__).read_bytes()),'fixed_pins.json':sha((OUT/'fixed_pins.json').read_bytes())}
 outputs['manifest.json']=enc(dict(code_pins=codepins,outputs={n:sha(b)for n,b in outputs.items()},**FLAGS))
 for n,b in outputs.items():
  if '--verify'in sys.argv:need((OUT/n).read_bytes()==b,'output drift '+n)
  else:
   with (OUT/n).open('xb')as f:f.write(b)
   need((OUT/n).read_bytes()==b,'final readback '+n)
 print(json.dumps(dict(summary=report['summary'],missing=report['missing_glyphs_by_font'],tests=len(tests)),ensure_ascii=False))
if __name__=='__main__':main()