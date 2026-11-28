import verify as q
import math,struct,json
import numpy as np
from PIL import Image,ImageDraw
R=q.R;W=q.W;ck=q.ck;H=q.H
fs,_=q.v.filesystem(q.F);g=q.v.asset(q.F,fs['global_en.group']);a,z,_=q.jam(g)['global_en.txd'];tx=g[a:z];ns=q.parse(tx)
common=q.v.asset(q.F,fs['global_common.group']);members={}
for i in range(struct.unpack_from('<I',common,544)[0]):
 p=556+28*i;v=struct.unpack_from('<7I',common,p);a=v[2]*2048;z=a+v[3];np_=p+v[1];n=common[np_:common.index(b'\0',np_)].decode('ascii');members[n]=common[a:z]
cb=members['global_common.txd'];ck(H(cb)=='fd1c91d4f4918776d8e8a305eec1d4a4b4f65fe57cfb21940f50fce8f8abcff7','actual common dictionary pin')
chunks=q.q.scope['chunks'];root=chunks(cb,0,len(cb))[0];cn={}
for typ,whole,a,z,ver in chunks(cb,root[2],root[3]):
 if typ!=21:continue
 _,_,s,e,_=chunks(cb,a,z)[0];name=cb[s+8:s+40].split(b'\0')[0].decode('ascii');cn[name]=(s,e)
alphabet={}
for entry in q.J('work/hud_graphics_consumer_context_001/context.json')['alphabet47']:alphabet.setdefault(entry['token'],entry)
imgs={};bindings=[]
for name in {x['texture'] for x in alphabet.values()}-{None}:
 data=tx if name in ns else cb;s,e=ns[name][:2] if name in ns else cn[name];width,height=struct.unpack_from('<HH',data,s+80);ck(data[s+87]==15,'BC3 token');imgs[name]=Image.fromarray(q.decode(data[s+92:s+92+width*height],width,height));bindings.append(dict(name=name,native_sha256=H(data[s:e])))
plan=q.J('work/combo_score_native_plan_001/plan.json');samples=plan['composition_geometry'][:]
for text in plan['score_line_fixtures']:
 for label,sx,sy in [('style4second',22,22),('style0second',24,24),('style3secondbase',32,32),('style3second95',40,24),('style3second99',78.656,17.6)]:
  x=0;ts=[]
  for char in text:
   en=alphabet[char];ts.append(dict(token=char,texture=en['texture'],x=x,width=en['width_units']*sx,height=en['height_units']*sy));x+=en['width_units']*sx*.8
  samples.append(dict(recipe=text,diagnostic_sample=label,tokens=ts))
rows=[];boards=[]
for sample in samples:
 width=math.ceil(max(t['x']+t['width'] for t in sample['tokens']))+1;height=math.ceil(max(t['height'] for t in sample['tokens']))+1;previous=[];hits=[];canvas=Image.new('RGBA',(width,height))
 for token in sample['tokens']:
  if token['texture'] is None:continue
  im=imgs[token['texture']].resize((round(token['width']),round(token['height'])),Image.Resampling.BILINEAR);mask=np.zeros((height,width),bool);x=round(token['x']);mask[:im.height,x:x+im.width]=np.asarray(im)[:,:,3]>=32
  for char,prior in previous:
   count=int(np.count_nonzero(mask&prior))
   if count:hits.append(dict(left=char,right=token['token'],overlap_pixels_alpha_ge32=count))
  previous.append((token['token'],mask));canvas.alpha_composite(im,(x,0))
 rows.append(dict(recipe=sample['recipe'],sample=sample['diagnostic_sample'],descriptor_extent=[width,height],overlaps=hits));boards.append((sample,canvas))
expected=q.J('work/combo_score_native_001/compositions.json')['results']['BC3'];ck(rows==expected and len(rows)==276 and not any(r['overlaps'] for r in rows),'all276 final integrated composition records')
for page in range(0,len(boards),46):
 chosen=boards[page:page+46];sheet=Image.new('RGB',(2700,len(chosen)*72+35),(40,40,40));dr=ImageDraw.Draw(sheet);dr.text((8,8),'ISO010 actual final bytes / frozen token geometry / NO gameplay or GPU claim',fill='white')
 for row,(sample,im) in enumerate(chosen):
  y=35+row*72;dr.text((8,y),sample['recipe']+' / '+sample['diagnostic_sample'],fill='white')
  for col,bg in enumerate([24,112,235]):
   c=Image.new('RGBA',im.size,(bg,bg,bg,255));c.alpha_composite(im);sheet.paste(c.convert('RGB'),(8+col*900,y+16))
 sheet.save(W/f'integrated_compositions_{page//46+1}.png')
# Correct contact-sheet row pitch for 128px native specimens.
for family,*_ in q.FAMILIES:
 details=[d for d in q.J('work/integrated_image_independent_verify_010/native_results.json')['selected'] if d['family']==family]
 for scale in [1,.75]:
  sheet=Image.new('RGB',(1600,len(details)*180+35),(38,38,38));dr=ImageDraw.Draw(sheet);dr.text((10,8),'ACTUAL ISO010 / STATIC NATIVE '+str(scale)+' / NOT GAMEPLAY / '+family,fill='white')
  for row,d in enumerate(details):
   im=Image.open(W/(d['name']+'_final_decoded.png'));im=im.resize(tuple(round(k*scale) for k in im.size),Image.Resampling.BILINEAR);y=35+row*180;dr.text((8,y),d['name'],fill='white')
   for col,bg in enumerate([24,112,235]):
    c=Image.new('RGBA',im.size,(bg,bg,bg,255));c.alpha_composite(im);sheet.paste(c.convert('RGB'),(8+col*530,y+20))
  sheet.save(W/(family+('_native.png' if scale==1 else '_75.png')))
q.put('integrated_compositions.json',dict(status='PASS_STATIC',actual_named_ISO_common_dictionary_sha256=H(cb),token_bindings=bindings,cases=rows,candidate_overlap_cases=0,limits=['Frozen CPU token geometry; no dispatch coexistence, timing, GPU filtering, blending or runtime claim.','All action14 plus combo6 and unchanged digit/punctuation/KO inputs resolved from actual ISO010.']))
print('PASS 276 ACTUAL FINAL COMPOSITIONS')

