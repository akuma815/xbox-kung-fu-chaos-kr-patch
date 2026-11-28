import sys,ast,json,math
sys.dont_write_bytecode=True
import pipeline as p
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
selection=json.loads((p.O/'selection.json').read_text('utf8'));v=json.loads((p.R/'work/feedback_hud_font_001/verification.json').read_text('utf8'))
# Execute only the pinned pure raster function, never the input renderer's write operations.
source=(p.R/'work/feedback_hud_font_001/render.py').read_text('utf8');tree=ast.parse(source);fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='raster');env=dict(Image=Image,ImageDraw=ImageDraw,ImageFont=ImageFont,ImageFilter=ImageFilter,math=math,fonts=v['fonts']);exec(compile(ast.Module(body=[fn],type_ignores=[]),'<pinned-raster>','exec'),env)
checks={}
for n,r in selection['assets'].items():
 rec=r['recipe'];kind='gold' if n=='hud_good' else 'red' if n=='hud_so_boring' else 'green';glyph,g=env['raster'](r['literal'],'Galmuri',24,1,kind);rect=rec['mask'];xy=((rect[0]+rect[2]-glyph.width)//2,(rect[1]+rect[3]-glyph.height)//2);layer=Image.new('RGBA',(256,32));layer.paste(glyph,xy);frozen=Image.open(p.R/r['path']);assert layer.tobytes()==frozen.tobytes() and json.loads(json.dumps(g))==rec['geometry'];assert r['literal'].count('!')=={'hud_good':1,'hud_amazing':3,'hud_so_boring':1,'hud_you_cool':2}[n];checks[n]={'raster_reconstruction_exact':True,'punctuation_exact':True,'geometry':g}
t,j,m,ms,a=p.baseline();assert len(ms)==58 and len(p.natives(t))==73
noop=p.O/'noop_001';assert (noop/'global_en.txd').read_bytes()==t and (noop/'global_en.group').read_bytes()==j
first=p.O/'candidate_001';repeat=p.O/'repeat_001';assert {x.name:p.H(x.read_bytes()) for x in first.iterdir()}=={x.name:p.H(x.read_bytes()) for x in repeat.iterdir()}
result={'font_art_reconstruction':checks,'repeat_all_candidate_files_exact':True,'noop_full_containers_exact':True,'native_count':73,'jam_members':58,'runtime':'NOT_RUN','human_approval':False}
if '--record' in sys.argv:p.js(p.O/'supplemental_checks.json',result)
else:assert json.loads((p.O/'supplemental_checks.json').read_text('utf8'))==json.loads(json.dumps(result))
print(json.dumps(result))

