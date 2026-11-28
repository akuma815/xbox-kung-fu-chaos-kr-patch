from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops, __version__ as PIL_VERSION
from fontTools.ttLib import TTFont
import fontTools,json,hashlib,io,sys
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent.parent
FONTS=ROOT.parent.parent/'Font'
sha=lambda b:hashlib.sha256(b).hexdigest()
wp=ROOT/'workspace/text/reports/graphics_wording_worklist_007.json'
np=ROOT/'work/rank_penalty_native_plan_001/source_and_noop.json'
plan=json.loads(np.read_text('utf-8-sig')); names=plan['scope']
entries={e['id'].split(':')[-1]:e for e in json.loads(wp.read_text('utf-8-sig'))['entries'] if e['id'].split(':')[-1] in names}
expected=['1\uc704','2\uc704','3\uc704','4\uc704','\ubc8c\uce59 +3\ucd08','\ubc8c\uce59 +6\ucd08']
assert [entries[n]['draft_text'] for n in names]==expected
fonts={}; chars=sorted(set(''.join(expected)))
for variant,fn in [('regular_plus1','Galmuri11.ttf'),('bold_native','Galmuri11-Bold.ttf')]:
 p=FONTS/fn; t=TTFont(p); cm=t.getBestCmap()
 assert all(ord(c) in cm for c in chars)
 ns={str(i):sorted(set(n.toUnicode() for n in t['name'].names if n.nameID==i and n.platformID==3)) for i in [0,1,2,5,13,14]}
 assert any('SIL Open Font License 1.1' in s for s in ns['13'])
 fonts[variant]={'path':str(p),'sha256':sha(p.read_bytes()),'names':ns,'cmap':{f'U+{ord(c):04X}':cm[ord(c)] for c in chars}}
assert fonts['regular_plus1']['sha256']=='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
metrics=[]; images={}; sources={}
def ink(text,variant,size=24):
 f=ImageFont.truetype(fonts[variant]['path'],size)
 bb=f.getbbox(text); a=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8)); ImageDraw.Draw(a).text((4-bb[0],4-bb[1]),text,font=f,fill=255)
 if variant=='regular_plus1': a=a.filter(ImageFilter.MaxFilter(3))
 return a.crop(a.getbbox())
def styled(mask,kind):
 a=mask.filter(ImageFilter.MaxFilter(3)); shadow=Image.new('L',mask.size);shadow.paste(a,(1,1))
 im=Image.new('RGBA',mask.size,(0,0,0,0)); layer=Image.new('RGBA',mask.size,(15,12,9,0));layer.putalpha(shadow);im.alpha_composite(layer)
 layer=Image.new('RGBA',mask.size,(38,25,7,0) if kind=='gold' else (25,18,20,0));layer.putalpha(a);im.alpha_composite(layer)
 bb=mask.getbbox();top,bottom={'gold':((255,242,151),(220,164,20)),'red':((255,131,133),(226,43,50)),'white':((255,255,255),(221,231,239))}[kind]
 layer=Image.new('RGBA',mask.size);d=ImageDraw.Draw(layer)
 for y in range(bb[1],bb[3]):
  t=(y-bb[1])/max(1,bb[3]-bb[1]-1); rgb=tuple(round(top[c]*(1-t)+bottom[c]*t) for c in range(3));d.line((0,y,mask.width-1,y),fill=(*rgb,255))
 layer.putalpha(mask);im.alpha_composite(layer);return im
for variant in fonts:
 (OUT/variant).mkdir(exist_ok=True)
 for n in names:
  e=entries[n]; src=ROOT/e['source_png']; assert sha(src.read_bytes())==e['source_png_sha256']; sources[n]=Image.open(src).convert('RGBA')
  ep=next(x for x in plan['english'] if x['name']==n);w,h=ep['format']['width'],ep['format']['height']; env=ep['proposed_edit']['rectangle_half_open']
  canvas=Image.new('RGBA',(w,h));layout=[]
  lines=e['draft_text'].split(' ') if w==128 else [e['draft_text']]
  inks=[ink(s,variant,22 if w==128 else 24) for s in lines]; gap=5 if len(lines)==2 else 0; total=sum(a.height for a in inks)+gap*(len(lines)-1)
  y=(env[1]+env[3]-total)//2-1
  for j,(s,a) in enumerate(zip(lines,inks)):
   x=(env[0]+env[2]-a.width)//2-1; mask=Image.new('L',(w,h));mask.paste(a,(x,y));kind='gold' if w==64 else ('red' if j==0 else 'white');canvas.alpha_composite(styled(mask,kind));layout.append({'literal':s,'ink_bbox':mask.getbbox(),'color':kind});y+=a.height+gap
  bb=canvas.getchannel('A').getbbox();margins=[bb[0]-env[0],bb[1]-env[1],env[2]-bb[2],env[3]-bb[3]];assert min(margins)>=1,(variant,n,bb,env)
  # New-only layers. Do NOT composite onto source or call this native protection.
  target=OUT/variant/(n+'.png');canvas.save(target);repeat=io.BytesIO();canvas.save(repeat,format='PNG');assert target.read_bytes()==repeat.getvalue()
  images[variant,n]=canvas
  metrics.append({'variant':variant,'name':n,'literal':e['draft_text'],'size':[w,h],'envelope':env,'ink_bbox_with_effects':bb,'margins_left_top_right_bottom':margins,'layout':layout,'png_sha256':sha(target.read_bytes()),'repeat_png_identical':True,'mode':'RGBA straight/unassociated','outside_envelope_alpha_zero':True,'source_png_sha256':e['source_png_sha256'],'native_protection_verified':False})
# Review sheet, actual diagnostic pixel sizes plus larger nearest-neighbor inspection copies.
for scale in [1,4]:
 sheet=Image.new('RGB',(1000,760),(55,60,68));d=ImageDraw.Draw(sheet)
 d.text((12,8),'FONT COMPARISON ONLY | source / regular +1px / bold native | NO runtime sampling claim',fill='white')
 for row,n in enumerate(names):
  yy=40+row*115;d.text((8,yy),n,fill='white')
  for col,(label,im) in enumerate([('source',sources[n]),('regular +1',images['regular_plus1',n]),('bold native',images['bold_native',n])]):
   x=180+col*265;d.text((x,yy),label,fill='white');bg=Image.new('RGBA',im.size,(24,27,32,255));bg.alpha_composite(im);sheet.paste(bg.convert('RGB').resize((im.width*1,im.height*1)),(x,yy+20))
   light=Image.new('RGBA',im.size,(224,224,216,255));light.alpha_composite(im);sheet.paste(light.convert('RGB'),(x+132,yy+20))
 sheet.save(OUT/'source_new_comparison.png');break
sheet=Image.new('RGB',(1000,650),(48,53,61));d=ImageDraw.Draw(sheet)
d.text((10,6),'RANK DIAGNOSTICS: actual 38 / 40 / 48 px canvases, BILINEAR and LANCZOS. Not runtime proof.',fill='white')
for vi,v in enumerate(fonts):
 for fi,(filtername,filt) in enumerate([('bilinear',Image.Resampling.BILINEAR),('lanczos',Image.Resampling.LANCZOS)]):
  yy=32+(vi*2+fi)*150;d.text((10,yy),v+' '+filtername,fill='white')
  for ni,n in enumerate(names[:4]):
   xx=220+ni*190;d.text((xx,yy),n,fill='white')
   for si,size in enumerate([38,40,48]):
    reduced=images[v,n].resize((size,size),filt);d.text((xx+si*58,yy+18),str(size),fill='white');bg=Image.new('RGBA',(size,size),(20,24,28,255));bg.alpha_composite(reduced);sheet.paste(bg.convert('RGB'),(xx+si*58,yy+34));light=Image.new('RGBA',(size,size),(225,225,217,255));light.alpha_composite(reduced);sheet.paste(light.convert('RGB'),(xx+si*58,yy+88))
sheet.save(OUT/'rank_small_sizes.png');sheet.resize((2000,1300),Image.Resampling.NEAREST).save(OUT/'rank_small_sizes_zoom2.png')
report={'scope':names,'font_size_px':{'rank':24,'penalty':22},'fonts':fonts,'input_wording_sha256':sha(wp.read_bytes()),'input_plan_sha256':sha(np.read_bytes()),'versions':{'python':sys.version,'Pillow':PIL_VERSION,'fontTools':fontTools.__version__},'effects':{'regular_fill_expansion':1,'bold_fill_expansion':0,'outline_px':1,'shadow_offset':[1,1],'native_resampling':False,'diagnostics_filters':['BILINEAR','LANCZOS']},'artifacts':metrics,'human_art_approval':False,'runtime_verified':False,'release_eligible':False,'native_encode_or_build':False,'ISO007_unchanged':True}
(OUT/'evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
print('OK',len(metrics),'textures; repeatPNG identical, margins >=1; source hashes verified')



