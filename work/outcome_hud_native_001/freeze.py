import sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1];F=R/'work/outcome_hud_font_001';Q=R/'work/outcome_hud_native_plan_001';H=lambda b:hashlib.sha256(b).hexdigest()
spec=json.loads((Q/'source_and_noop.json').read_text('utf8'));plan=json.loads((Q/'plan.json').read_text('utf8'));v=json.loads((F/'verification.json').read_text('utf8'))
def js(p,v):
 with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
js(O/'adopted_spec.json',spec)
sys.path.insert(0,str(R/'work/locked_label_native_codec_001'));from bc3_reference import decode_bc3
sel={'status':'root technical development selection; human art approval pending','alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','mask':'source_snapped','assets':{},'pins':{}}
for p in list(Q.glob('*'))+list(F.rglob('*')):
 if p.is_file():sel['pins'][str(p.relative_to(R))]=H(p.read_bytes())
sel['pins'].update(plan['pins']);sel['font']=v['fonts']['Galmuri']
t=(R/spec['current_baseline']['txd']).read_bytes()
alt={'hud_fail_must_kill_the_boss','hud_fail_must_smash_door','hud_defeat_boss_to_pass'}
for s in spec['english']:
 n=s['name'];p=F/('per_line_gradient_alternative/Galmuri' if n in alt else 'Galmuri')/(n+'_glyph.png');im=Image.open(p);a=np.array(im);w,h=im.size;off=s['current']['native_txd_offset'];old=np.frombuffer(decode_bc3(t[off+92:off+92+w*h],w,h),np.uint8).reshape(h,w,4).copy();l,u,r,d=s['proposed_edit']['rectangle_half_open'];old[u:d,l:r]=a[u:d,l:r]
 item=next(x for x in plan['items'] if x['name']==n)
 sel['assets'][n]={'path':str(p.relative_to(R)),'sha256':H(p.read_bytes()),'literal':item['wording'],'events':item['events'],'composite_rgba_sha256':H(old.tobytes()),'variant':'per_line_gradient' if n in alt else 'baseline'}
js(O/'selection.json',sel)
src=(R/'work/action_hud_native_001/pipeline.py').read_text('utf8').replace('action HUD','outcome HUD').replace('work/action_hud_font_001','work/outcome_hud_font_001')
a=src.index("SELECTION_SHA=");b=src.index('\ndef save(',a)
src=src[:a]+'''SELECTION_SHA='''+repr(H((O/'selection.json').read_bytes()))+'''
def check_selection(selection):
 require(H((O/'selection.json').read_bytes())==SELECTION_SHA,'Selection drift')
 require(selection==json.loads((O/'selection.json').read_text('utf8')),'Selection mismatch')
 for path,h in selection['pins'].items():require(H((R/path).read_bytes())==h,'Pinned input drift: '+path)
 f=selection['font'];require(H(Path(f['path']).read_bytes())==f['sha256'],'Font drift')
 from fontTools.ttLib import TTFont
 cm=TTFont(f['path']).getBestCmap()
 fixed={e['texture_name']:e['draft_text'] for e in json.loads((R/'workspace/text/translation/hud_outcome_wording_authored_001.json').read_text('utf8'))['entries']}
 for n,rec in selection['assets'].items():
  require(rec['literal']==fixed[n],'Exact literal mismatch')
  for c in rec['literal']:require(cm.get(ord(c))==f['glyphs'][c]['glyph_name'],'Missing glyph')
 return True
'''+src[b:]
src=src.replace('from alpha_bc3 import encode_block,require','from alpha_bc3 import encode_block as raw_encode_block,require\nfrom functools import lru_cache\n@lru_cache(maxsize=None)\ndef cached_block(b):return raw_encode_block(np.frombuffer(b,np.uint8).reshape(16,4))\ndef encode_block(p):return cached_block(np.asarray(p,dtype=np.uint8).tobytes())')
# Resolve the actual named ISO009 extent at every baseline check, not an earlier candidate.
src=src.replace("t=(R/BASE['txd']).read_bytes();j=", "verify_iso_extent();t=(R/BASE['txd']).read_bytes();j=")
pos=src.index('\ndef baseline():')
src=src[:pos]+'''
def verify_iso_extent():
 import importlib.util
 p=R/'work/integrated_image_independent_verify_007/verify.py';sp=importlib.util.spec_from_file_location('iso_reader',p);mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
 pp=json.loads((R/'work/outcome_hud_native_plan_001/plan.json').read_text('utf8'))['current_ISO'];iso=R/pp['path'];require(iso.stat().st_size==pp['size'],'ISO size')
 fs,_=mod.filesystem(iso);e=fs['global_en.group']
 with iso.open('rb') as f:f.seek(e['sector']*2048);j=f.read(e['size'])
 require(j==(R/BASE['jam']).read_bytes(),'Actual named ISO009 extent drift')
 for name in ['global_de.group','global_fr.group']:
  e=fs[name]
  with iso.open('rb') as f:f.seek(e['sector']*2048);b=f.read(e['size'])
  require(b==(R/'extracted/disc'/name).read_bytes(),'Locale sibling drift')
 return True
'''+src[pos:]
(O/'pipeline.py').write_text(src,'utf8')
print('Selection frozen before native writes',H((O/'selection.json').read_bytes()))
