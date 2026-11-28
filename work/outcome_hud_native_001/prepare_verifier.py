from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[1]
s=(R/'work/action_hud_native_001/verify.py').read_text('utf8')
a=s.index('# Recreate the selected art');b=s.index('# Restore expected source blocks',a);s=s[:a]+s[b:]
s=s.replace('action_hud_font_001','outcome_hud_font_001').replace("len(siblings)==59,'All 59", "len(siblings)==62,'All 62").replace("'siblings_59_native_sha256'","'siblings_62_native_sha256'").replace("'recipe_rerender_png_exact':True","'frozen_art_pins_exact':True")
a=s.index('# Wrong writer/name');b=s.index('for name in siblings:',a)
s=s[:a]+'''# All target header mutations rejected separately.
q=copy.deepcopy(plan);q['writes'][0]['writer']='not_an_asset';reject('wrong_native_writer',lambda:p.apply(q))
for name,a in assets.items():
 altered=flip(out,a['s']+72);reject(name+'_header',lambda:p.verify(plan,altered,jam[:m['offset']]+altered+jam[m['offset']+len(out):]))
'''+s[b:]
a=s.index(" for mode in ['native'");b=s.index('\nelse:',a)
s=s[:a]+''' for mode in ['native','base','base75','opening_half']:
  cw=540;rh=440
  sheet=Image.new('RGB',(cw*3,rh*len(terms)+40),(38,42,48));draw=ImageDraw.Draw(sheet);draw.text((10,10),mode+' | SOURCE / SELECTED ART / DECODED BC3 | NOT GAMEPLAY',fill='white')
  for row,term in enumerate(terms):
   n=term['name'];base=plan['selection']['assets'][n]['events'][0]['consumer_base']
   for col,im in enumerate(imgs[n]):
    factor={'native':1,'base':1,'base75':.75,'opening_half':.5}[mode]
    sz=im.size if mode=='native' else tuple(max(1,round(v*factor)) for v in base);im=im if im.size==sz else im.resize(sz,Image.Resampling.BILINEAR)
    x=col*cw;yy=40+row*rh;draw.text((x+8,yy),['Source ','Art ','BC3 '][col]+n,fill='white')
    for k,bg in enumerate([(20,23,28),(112,112,112),(235,235,227)]):
     bb=Image.new('RGBA',sz,(*bg,255));bb.alpha_composite(im);sheet.paste(bb.convert('RGB'),(x+(cw-im.width)//2,yy+22+k*(im.height+10)))
  p.png(O/('comparison_'+mode+'.png'),sheet)
'''+s[b:]
(O/'verify.py').write_text(s,'utf8')
