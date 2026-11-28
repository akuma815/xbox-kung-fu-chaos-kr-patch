import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1];Q=R/'work/life_hud_native_plan_001';F=R/'work/life_hud_font_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(p,v):
 with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
spec=json.loads((Q/'source_and_noop.json').read_text('utf8'));spec['scope']=[n for n in spec['scope'] if n not in ['hud_lives','hud_lifeup']];spec['english']=[e for e in spec['english'] if e['name'] in spec['scope']];js(O/'adopted_spec.json',spec)
v=json.loads((F/'verification.json').read_text('utf8'));plan=json.loads((Q/'plan.json').read_text('utf8'))
sel={'status':'Root technical development selection; human approval pending','alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','mask':'source_snapped','assets':{},'pins':{},'font':v['fonts']['Galmuri']}
for folder in [Q,F,R/'workspace/text/translation',R/'work/outcome_hud_native_001',R/'work/locked_label_native_codec_001']:
 for p in folder.rglob('*'):
  if p.is_file() and '__pycache__' not in str(p):sel['pins'][str(p.relative_to(R))]=H(p.read_bytes())
sel['pins'].update(v['inputs'])
for n in spec['scope']:
 e=next(e for e in v['items'] if e['id']==n);p=F/'Galmuri'/(n+'_glyph.png');row=next(e for e in plan['rows'] if e['identity']['name']==n)
 sel['assets'][n]={'path':str(p.relative_to(R)),'sha256':H(p.read_bytes()),'literal':e['text'],'composite_rgba_sha256':e['variants']['Galmuri']['candidate_RGBA_sha256'],'consumer':row['consumer_descriptors'],'variant':'baseline'}
js(O/'selection.json',sel)
s=(R/'work/outcome_hud_native_001/pipeline.py').read_text('utf8').replace('outcome HUD','life10 HUD').replace('work/outcome_hud_font_001','work/life_hud_font_001')
a=s.index('SELECTION_SHA=');b=s.index('\ndef save(',a)
s=s[:a]+'''SELECTION_SHA='''+repr(H((O/'selection.json').read_bytes()))+'''
def check_selection(selection):
 require(H((O/'selection.json').read_bytes())==SELECTION_SHA,'Selection drift')
 require(selection==json.loads((O/'selection.json').read_text('utf8')),'Selection mismatch')
 for path,h in selection['pins'].items():require(H((R/path).read_bytes())==h,'Pinned input drift: '+path)
 f=selection['font'];require(H(Path(f['path']).read_bytes())==f['sha256'],'Font drift')
 from fontTools.ttLib import TTFont
 cm=TTFont(f['path']).getBestCmap();fixed={}
 for fn in ['hud_combo_life_authored_001.json','hud_locked_bonus_authored_001.json']:
  fixed.update({e['texture_name']:e['draft_text'] for e in json.loads((R/'workspace/text/translation'/fn).read_text('utf8'))['entries']})
 for n,rec in selection['assets'].items():
  require(rec['literal']==fixed[n],'Exact literal mismatch')
  for c in rec['literal']:require(cm.get(ord(c))==f['cmap'][c],'Missing glyph')
 return True
'''+s[b:]
# Existing source parser is reused as implementation, not independent proof.
(O/'pipeline.py').write_text(s,'utf8')
(O/'build_checked.py').write_text((R/'work/outcome_hud_native_001/build_checked.py').read_text('utf8'),'utf8')
print('Selection pinned before native writes',H((O/'selection.json').read_bytes()))
