import sys,json,hashlib,importlib.util
from pathlib import Path
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()
import pipeline as p
plan=json.loads((O/'candidate_002/write_plan.json').read_text('utf8'));out,jam=p.apply(plan);assert out==(O/'candidate_002/global_en.txd').read_bytes() and jam==(O/'candidate_002/global_en.group').read_bytes()
p2,_=p.prepare(plan['selection']);assert p2==plan
for fn in ['global_en.txd','global_en.group','hud_lives.bc3','hud_lives_native.png']:assert (O/'candidate_001'/fn).read_bytes()==(O/'candidate_002'/fn).read_bytes()
# Actual current009 XBE extent and all source pins. No executable is written.
sp=importlib.util.spec_from_file_location('iso',R/'work/integrated_image_independent_verify_007/verify.py');mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
ip=json.loads((R/'work/outcome_hud_native_plan_001/plan.json').read_text('utf8'))['current_ISO'];iso=R/ip['path'];fs,_=mod.filesystem(iso);e=fs['default.xbe']
with iso.open('rb') as f:f.seek(e['sector']*2048);xbe=f.read(e['size'])
q=json.loads((R/'work/life_hud_native_plan_001/plan.json').read_text('utf8'));assert H(xbe)==q['current_direct_read']['009']['xbe_sha256']
source=(R/'extracted/disc/default.xbe').read_bytes();assert H(source)==q['source_xbe_sha256']
for pin in q['code_pins']:
 a=pin['source_file_offset'];z=a+pin['size'];assert H(xbe[a:z])==pin['current009_sha256'] and source[a:z].hex()==pin['source_raw_hex']
assert b'%dl\0' in xbe
ctx=json.loads((R/'work/hud_graphics_consumer_context_001/context.json').read_text('utf8'));tab={}
for e in ctx['alphabet47']:tab.setdefault(e['token'],e)
assert tab['l']['width_units']==4 and all(tab[t]['width_units']==1 for t in '0123456789-')
tokens={};pins={};orig=json.loads((R/'work/life_hud_font_001/composition.json').read_text('utf8'))
for t in '0123456789-':
 fn='053_110_minus.png' if t=='-' else f'053_{136+int(t):03d}_{t}.png';path=R/'work/graphics_text_population_002/decoded'/fn;rel=str(path.relative_to(R));assert H(path.read_bytes())==orig['source_pins'][rel];tokens[t]=Image.open(path).convert('RGBA');pins[rel]=H(path.read_bytes())
label=Image.open(O/'candidate_002/hud_lives_native.png').convert('RGBA');cases=[];rows=[]
for unit in [24,32,16]:
 for value in [2,9,10,99,100,-1,-10,9999999,-999999]:
  text=str(value)+'l';assert len(text)<=8
  width=round(sum(tab[t]['width_units'] for t in text)*unit*.8+unit)+32;layers=[];x=16
  for t in text:
   dims=(round(unit*tab[t]['width_units']),unit);im=(label if t=='l' else tokens[t]).resize(dims,Image.Resampling.BILINEAR);layer=Image.new('RGBA',(width,unit+12));layer.paste(im,(round(x),6));layers.append(layer);x+=dims[0]*.8
  col={};lc={}
  for threshold in [1,32]:
   n=0;ln=0
   for i,a in enumerate(layers):
    for j,b in enumerate(layers[i+1:],i+1):
     count=sum(1 for x,y in zip(a.getchannel('A').getdata(),b.getchannel('A').getdata()) if x>=threshold and y>=threshold);n+=count
     if text[i]=='l' or text[j]=='l':ln+=count
   col[str(threshold)]=n;lc[str(threshold)]=ln
  assert lc=={'1':0,'32':0}
  if unit==24:assert col=={'1':0,'32':0}
  im=Image.new('RGBA',layers[0].size)
  for layer in reversed(layers):im.alpha_composite(layer)
  cases.append({'unit_px':unit,'value':value,'token_count':len(text),'format':'%dl','all_collision_pixels':col,'label_collision_pixels':lc});rows.append((f'unit {unit}, value {value}',im))
# Static alpha samples, not a simulation of packed tint, animation or GPU blending.
sheet=Image.new('RGB',(1300,len(rows)*60+40),(40,43,48));d=ImageDraw.Draw(sheet);d.text((5,5),'ENCODED LIVES | numeric first | source advance .8, reverse submission | alpha 1 / .5 / .25 | diagnostic only',fill='white')
for i,(title,im) in enumerate(rows):
 y=35+i*60;d.text((4,y),title,fill='white')
 for k,alpha in enumerate([1,.5,.25]):
  tile=Image.new('RGBA',(370,52),(24 if k!=1 else 112,)*3+(255,));fg=im.copy();fg.putalpha(fg.getchannel('A').point(lambda a:round(a*alpha)));tile.alpha_composite(fg,(0,0));sheet.paste(tile.convert('RGB'),(185+k*370,y))
sheet.save(O/'encoded_suffix_composition_fade.png')
report={'candidate':'candidate_002','candidate_001_bytes_identical':True,'repeat_plan_encoding_and_persisted_bytes_exact':True,'source_current_code_pins':len(q['code_pins']),'source_current_XBE_sha256':[H(source),H(xbe)],'digits_pins':pins,'cases':cases,'no_code_or_template_change':True,'limitations':'Bounded static values, not normal-gameplay claims. int32 domain / source eight-sprite overflow unproven and unchanged. 24 is established numeric unit; 16/32 stress only. Full-alpha and fading diagnostics are not GPU, source tint or gameplay simulation.'}
(O/'composition_repeat_verification.json').write_text(json.dumps(report,indent=2),'utf8');print('PASS: persisted/repeat, source/current XBE pins, 27 actual encoded suffix cases, 81 alpha samples')
