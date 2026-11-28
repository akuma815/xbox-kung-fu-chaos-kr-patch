import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
def js(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
spec=J('work/combo_score_native_plan_001/source_and_noop.json');spec['scope'].remove('hud_ko');spec['english']=[e for e in spec['english'] if e['name']!='hud_ko'];js(O/'adopted_spec.json',spec)
v=J('work/combo_score_font_001/verification.json');f=v['fonts']['Galmuri'];f['glyphs']={c:{'glyph_name':g} for c,g in f['cmap'].items()}
pins=dict(v['input_pins'])
for d in ['combo_score_native_plan_001','combo_score_font_001']:
 for p in (R/'work'/d).rglob('*'):
  if p.is_file() and '__pycache__' not in str(p):pins[str(p.relative_to(R))]=H(p.read_bytes())
sel={'development_only':True,'human_art_approval':False,'technical_selection':'Galmuri baseline six, source-snapped masks, frozen exact wording and two-line layouts; source KO wholly protected','alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','pins':pins,'font':f,'assets':{}}
for rec in v['records']:
 if rec['font']!='Galmuri':continue
 n=rec['name'];p=R/'work/combo_score_font_001/Galmuri'/f'{n}_new.png';c=p.with_name(n+'_composite.png');sel['assets'][n]={'literal':rec['raw_phrase'],'layout_text':rec['layout_text'],'path':str(p.relative_to(R)),'sha256':H(p.read_bytes()),'composite_rgba_sha256':H(Image.open(c).convert('RGBA').tobytes()),'recipe':rec,'events':[{'consumer_base':rec['views'].get('actual',next(v for k,v in rec['views'].items() if k not in ('native','diagnostic75')))}]}
js(O/'selection.json',sel)
s=(R/'work/outcome_hud_native_001/pipeline.py').read_text('utf8').replace("work/outcome_hud_font_001","work/combo_score_font_001").replace("SELECTION_SHA='0a29f2192495ea40e5c9629bcef4e51d2be367eb366d4563d69a51b5b0b8aaff'",f"SELECTION_SHA='{H((O/'selection.json').read_bytes())}'")
a=s.index(" fixed={e['texture_name']");b=s.index(' for n,rec in selection',a)
s=s[:a]+" fixed={}\n for fp in ['hud_combo_life_authored_001.json','hud_ko_kill_authored_001.json']:\n  fixed.update({e['texture_name']:e['draft_text'] for e in json.loads((R/'workspace/text/translation'/fp).read_text('utf8'))['entries']})\n"+s[b:]
s=s.replace("work/outcome_hud_native_plan_001/plan.json","work/combo_score_native_plan_001/plan.json").replace("['current_ISO']","['actual_ISOs']['009']").replace('outcome HUD','combo/score HUD')
(O/'pipeline.py').write_text(s,'utf8')
s=(R/'work/outcome_hud_native_001/verify.py').read_text('utf8').replace('candidate_003','candidate_001').replace('work/outcome_hud_font_001/render.py','work/combo_score_font_001/render.py').replace('==62','==67').replace('62','67').replace("O/'review_v3.json'","O/'review.json'").replace('comparison_v3_','comparison_')
(O/'verify.py').write_text(s,'utf8')
print('Frozen inputs',len(pins),'selected',len(sel['assets']))

