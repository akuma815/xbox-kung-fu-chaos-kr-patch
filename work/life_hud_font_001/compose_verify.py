from pathlib import Path
import json,hashlib,io
from PIL import Image,ImageDraw,ImageChops
O=Path(__file__).resolve().parent;R=O.parent.parent;H=lambda b:hashlib.sha256(b).hexdigest()
v=json.loads((O/'verification.json').read_text('utf8'))
for p,h in v['inputs'].items():assert H((R/p).read_bytes())==h
for p,h in v['outputs'].items():assert H((O/p).read_bytes())==h
for f in v['fonts'].values():assert H(Path(f['path']).read_bytes())==f['sha256']
for e in v['items']:
 src=Image.open(R/e['source_png']).convert('RGBA');b=e['mask'];m=Image.new('L',src.size,255);ImageDraw.Draw(m).rectangle((b[0],b[1],b[2]-1,b[3]-1),fill=0)
 for s,a in e['variants'].items():
  im=Image.open(O/s/(e['id']+'_candidate.png')).convert('RGBA');g=Image.open(O/s/(e['id']+'_glyph.png')).convert('RGBA');assert H(im.tobytes())==a['candidate_RGBA_sha256'];assert not ImageChops.multiply(g.getchannel('A'),m).getbbox();assert not any(ImageChops.multiply(c,m).getbbox() for c in ImageChops.difference(src,im).split())
tokens={};pins={}
for t in '0123456789-':
 fn='053_110_minus.png' if t=='-' else f'053_{136+int(t):03d}_{t}.png';p=R/'work/graphics_text_population_002/decoded'/fn;tokens[t]=Image.open(p).convert('RGBA');pins[str(p.relative_to(R))]=H(p.read_bytes())
ctxp=R/'work/hud_graphics_consumer_context_001/context.json';ctx=json.loads(ctxp.read_text('utf8'));pins[str(ctxp.relative_to(R))]=H(ctxp.read_bytes());tab={}
for e in ctx['alphabet47']:tab.setdefault(e['token'],e)
assert tab['l']['width_units']==4 and all(tab[t]['width_units']==1 for t in '0123456789-')
cases=[];specimens=[2,9,10,99,100,-1,-10,9999999,-999999]
for style in ['Galmuri','Gamja']:
 label=Image.open(O/style/'EXPERIMENTAL_lives_prefix_candidate.png').convert('RGBA');images=[]
 for unit in [24,32,16]:
  for value in specimens:
   for prefix in [True,False]:
    text=('l'+str(value)) if prefix else (str(value)+'l');assert len(text)<=8
    width=round(sum(tab[t]['width_units'] for t in text)*unit*.8+unit)+32;layers=[];x=16
    for t in text:
     dims=(round(unit*tab[t]['width_units']),unit);im=(label if t=='l' else tokens[t]).resize(dims,Image.Resampling.BILINEAR);layer=Image.new('RGBA',(width,unit+12));layer.paste(im,(round(x),6));layers.append(layer);x+=dims[0]*.8
    col={};label_col={}
    for threshold in [1,32]:
     n=0;ln=0
     for i,a in enumerate(layers):
      for j,b in enumerate(layers[i+1:],i+1):
       count=sum(1 for x,y in zip(a.getchannel('A').getdata(),b.getchannel('A').getdata()) if x>=threshold and y>=threshold);n+=count
       if text[i]=='l' or text[j]=='l':ln+=count
     col[str(threshold)]=n;label_col[str(threshold)]=ln
    out=Image.new('RGBA',layers[0].size)
    for layer in reversed(layers):out.alpha_composite(layer)
    cases.append({'font':style,'unit_px':unit,'value':value,'format':'l%d' if prefix else '%dl','colliding_alpha_pixels':col,'label_neighbor_collision_pixels':label_col,'scope':'style0 numeric line2 scale; full alpha diagnostic' if unit==24 else 'stress scale only; not actual popup minimum','token_count':len(text),'capacity_model_only':True})
    images.append((str(unit)+'px unit '+('prefix ' if prefix else 'suffix ')+str(value),out))
 sheet=Image.new('RGB',(520,len(images)*62+30),(42,42,46));d=ImageDraw.Draw(sheet);d.text((6,6),style+' EXPERIMENTAL composition; no code/order selection',fill='white')
 for i,(title,im) in enumerate(images):d.text((6,32+i*62),title,fill='white');sheet.paste(im,(160,32+i*62),im)
 sheet.save(O/(style+'_EXPERIMENTAL_composition.png'))
(O/'composition.json').write_text(json.dumps({'status':'UNSELECTED PROPOSAL ONLY','rules':'0.8 width advance; reverse submission; no automatic space; line2, no line1 reduction','source_pins':pins,'cases':cases,'limits':'Pixel integer-rounding model only. Caller domains and actual dynamic scale unresolved. Overflow examples are excluded, not declared safe. Reorder may change pre-existing overflow effects. No executable or native patch.'},indent=2),encoding='utf8')
sheet=Image.new('RGB',(1560,26+len(v['items'])*100),(30,30,34));d=ImageDraw.Draw(sheet);d.text((5,5),'Native candidates ONLY | source / Galmuri / Gamja',fill='white')
for i,e in enumerate(v['items']):
 y=26+i*100;d.text((5,y),e['id'],fill='white')
 for j,style in enumerate(['Source','Galmuri','Gamja']):
  im=Image.open(R/e['source_png'] if style=='Source' else O/style/(e['id']+'_candidate.png')).convert('RGBA');sheet.paste(im,(j*520+(520-im.width)//2,y+22),im)
sheet.save(O/'comparison_native.png')
print('PASS: all pins, 26 RGBA/no-spill checks,',len(cases),'composition specimens; collisions',sum(c['colliding_alpha_pixels']['1'] for c in cases))
