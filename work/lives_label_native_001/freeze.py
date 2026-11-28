import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1];Q=R/'work/life_hud_native_plan_001';F=R/'work/life_hud_font_001';T=R/'work/life_hud_native_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(p,v):
 with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
spec=json.loads((Q/'source_and_noop.json').read_text('utf8'));spec['scope']=['hud_lives'];spec['english']=[e for e in spec['english'] if e['name']=='hud_lives'];js(O/'adopted_spec.json',spec)
v=json.loads((F/'verification.json').read_text('utf8'));e=next(e for e in v['items'] if e['id']=='EXPERIMENTAL_lives_prefix');assert e['text']=='\ubaa9\uc228' and e['mask']==[24,0,112,32] and e['color']=='cream'
for path,h in v['inputs'].items():assert H((R/path).read_bytes())==h
for path,h in v['outputs'].items():assert H((F/path).read_bytes())==h
p=F/'Galmuri/EXPERIMENTAL_lives_prefix_glyph.png'
sel={'status':'Parent-selected DEVELOPMENT pixels only; human presentation and runtime approval pending','format':'%dl','no_code_changes':True,'alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','mask':'source_snapped','assets':{'hud_lives':{'path':str(p.relative_to(R)),'sha256':H(p.read_bytes()),'literal':e['text'],'literal_utf8_sha256':H(e['text'].encode()),'composite_rgba_sha256':e['variants']['Galmuri']['candidate_RGBA_sha256'],'consumer':e['consumer_descriptor'],'variant':'existing Galmuri cream pixels; numeric-first source order'}},'pins':dict(v['inputs']),'font':v['fonts']['Galmuri'],'source_literal_item':'work/life_hud_font_001/verification.json#EXPERIMENTAL_lives_prefix','limits':'Source signed-int32 domain and eight-sprite overflow remain unproven; finite specimens are diagnostics, not normal gameplay or universal safety.'}
for folder in [Q,F,R/'work/locked_label_native_codec_001']:
 for p in folder.rglob('*'):
  if p.is_file() and '__pycache__' not in str(p):sel['pins'][str(p.relative_to(R))]=H(p.read_bytes())
for p in [T/'pipeline.py',T/'verify_independent.py',R/'work/outcome_hud_native_plan_001/plan.json',R/'work/integrated_image_independent_verify_007/verify.py']:sel['pins'][str(p.relative_to(R))]=H(p.read_bytes())
js(O/'selection.json',sel)
s=(T/'pipeline.py').read_text('utf8').replace('life10 HUD','LIVES-only HUD')
a=s.index('SELECTION_SHA=');b=s.index('\ndef save(',a)
s=s[:a]+'''SELECTION_SHA='''+repr(H((O/'selection.json').read_bytes()))+'''
def check_selection(selection):
 require(H((O/'selection.json').read_bytes())==SELECTION_SHA,'Selection drift')
 require(selection==json.loads((O/'selection.json').read_text('utf8')),'Selection mismatch')
 for path,h in selection['pins'].items():require(H((R/path).read_bytes())==h,'Pinned input drift: '+path)
 f=selection['font'];require(H(Path(f['path']).read_bytes())==f['sha256'],'Font drift')
 from fontTools.ttLib import TTFont
 cm=TTFont(f['path']).getBestCmap()
 rec=selection['assets']['hud_lives'];e=next(e for e in json.loads((F/'verification.json').read_text('utf8'))['items'] if e['id']=='EXPERIMENTAL_lives_prefix')
 require(rec['literal']==e['text'] and H(rec['literal'].encode())==e['text_utf8_sha256'],'Exact literal mismatch')
 require(selection['format']=='%dl' and selection['no_code_changes'],'Source numeric-first format')
 for c in rec['literal']:require(cm.get(ord(c))==f['cmap'][c],'Missing glyph')
 return True
'''+s[b:]
# Fresh bounded source ISO extent + native retained-block identity, not whole image read.
a=s.index('def baseline():');s=s[:a]+'''def verify_original_extent():
 survey=json.loads((R/'work/analysis/text_population_survey_001.json').read_text('utf8'))
 c=next(c for c in survey['containers'] if c['container']=='global_en.group')
 iso=next((R/'original').glob('*.iso'))
 with iso.open('rb') as f:f.seek(c['iso_offset']);archive=f.read(c['size'])
 require(archive==(R/'extracted/disc/global_en.group').read_bytes(),'Actual source ISO extent drift')
 m,_=parse_jam(archive);old=archive[m['offset']:m['offset']+m['size']]
 for spec in SPEC['english']:
  a=spec['source_offsets']['native_txd'];n=92+spec['format']['payload_bytes'];native=old[a:a+n]
  require(H(native)==spec['native_sha256'],'Source native drift')
  rebuilt=native[:92]+b''.join(native[i:i+16] for i in range(92,len(native),16))
  t=old[:a]+rebuilt+old[a+n:];j=archive[:m['offset']]+t+archive[m['offset']+len(t):]
  require(rebuilt==native and t==old and j==archive,'Source retained-block no-op')
 return True

'''+s[a:];s=s.replace('verify_iso_extent();t=','verify_original_extent();verify_iso_extent();t=')
(O/'pipeline.py').write_text(s,'utf8');(O/'build_checked.py').write_text((T/'build_checked.py').read_text('utf8'),'utf8')
s=(T/'verify_independent.py').read_text('utf8').replace("len(siblings)==63 and 'hud_lives' in siblings and 'hud_lifeup' in siblings,'63 siblings'","len(siblings)==72 and 'hud_lives' not in siblings and 'hud_lifeup' in siblings,'72 siblings'").replace("'siblings63'","'siblings72'").replace("'unknown_consumers':['hud_bonus','hud_3_extra_lives','hud_4_extra_lives','hud_5_extra_lives']","'unknown_consumers':[]")
s=s.replace("else:size=(256,32) if mode=='consumer' else (128,16);label+=' banner base' if mode=='consumer' else ' half-base STRESS ONLY'","else:size=(96,24) if mode=='consumer' else (64,16);label+=' style0 numeric base' if mode=='consumer' else ' 16px unit STRESS ONLY'")
(O/'verify_independent.py').write_text(s,'utf8')
print('Frozen lives-only selection',H((O/'selection.json').read_bytes()))
