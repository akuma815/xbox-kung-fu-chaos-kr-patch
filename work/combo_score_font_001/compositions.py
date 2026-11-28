import render as r
from PIL import Image,ImageChops,ImageDraw
import math,struct
a={}
for e in r.J('work/hud_graphics_consumer_context_001/context.json')['alphabet47']:a.setdefault(e['token'],e)
imgs={};pins={}
for path in ['work/action_hud_native_001/candidate_001/global_en.txd','extracted/jam/global_common/global_common.txd']:
 b=(r.R/path).read_bytes()
 for e in r.txd(b)['textures']:
  if e['name'] not in {x['texture'] for x in a.values()}:continue
  s=e['struct_offset'];n=b[s:s+e['struct_size']]
  if n[87]!=15:continue
  w,h=struct.unpack_from('<HH',n,80);rgba=r.decode_bc3(n[92:92+w*h],w,h);imgs[e['name']]=Image.frombytes('RGBA',(w,h),rgba);pins[e['name']]=dict(path=path,native_sha256=r.H(n),rgba_sha256=r.H(rgba))
samples=r.P['composition_geometry'][:]
for recipe in r.P['score_line_fixtures']:
 for label,sx,sy in [('style4second',22,22),('style0second',24,24),('style3secondbase',32,32),('style3second95',40,24),('style3second99',78.656,17.6)]:
  x=0;tokens=[]
  for c in recipe:
   e=a[c];tokens.append(dict(token=c,texture=e['texture'],x=x,width=e['width_units']*sx,height=e['height_units']*sy));x+=e['width_units']*sx*.8
  samples.append(dict(recipe=recipe,diagnostic_sample=label,tokens=tokens))
def compose(e,style):
 width=math.ceil(max(t['x']+t['width'] for t in e['tokens']))+1;height=math.ceil(max(t['height'] for t in e['tokens']))+1;prior=[];hits=[];canvas=Image.new('RGBA',(width,height))
 for t in e['tokens']:
  n=t['texture']
  if n is None:continue
  im=r.images.get((style,n),imgs[n]).resize((round(t['width']),round(t['height'])),Image.Resampling.BILINEAR);m=Image.new('L',(width,height));m.paste(im.getchannel('A'),(round(t['x']),0));m=m.point(lambda v:255 if v>=32 else 0)
  for token,pm in prior:
   count=sum(v>0 for v in ImageChops.multiply(pm,m).getdata())
   if count:hits.append(dict(left=token,right=t['token'],overlap_pixels_alpha_ge32=count))
  prior.append((t['token'],m));canvas.alpha_composite(im,(round(t['x']),0))
 return canvas,dict(recipe=e['recipe'],sample=e['diagnostic_sample'],descriptor_extent=[width,height],overlaps=hits)
base=r.J('work/combo_score_native_plan_001/composition_baseline.json');results={};delta={}
for style in ['Source','Galmuri','Gamja']:
 rows=[]
 for i,e in enumerate(samples):
  im,res=compose(e,style);rows.append(res);r.save(im,r.Path('compositions')/style/f'{i:03d}.png')
 if style=='Source':assert rows==base['cases']
 results[style]=rows
 if style!='Source':
  delta[style]=[]
  for i,(old,new) in enumerate(zip(base['cases'],rows)):
   oldpairs={(p['left'],p['right']):p['overlap_pixels_alpha_ge32'] for p in old['overlaps']};newpairs={(p['left'],p['right']):p['overlap_pixels_alpha_ge32'] for p in new['overlaps']}
   if oldpairs!=newpairs:delta[style].append(dict(index=i,recipe=new['recipe'],sample=new['sample'],old=old['overlaps'],new=new['overlaps'],new_or_increased_pairs=[k for k,v in newpairs.items() if v>oldpairs.get(k,0)]))
 # Readable visual board of all 27 recipes at style3 base, preserving actual token advances.
 chosen=[(i,e) for i,e in enumerate(samples[:216]) if i%8==0]
 board=Image.new('RGB',(1000,50+len(chosen)*80),(48,48,48));d=ImageDraw.Draw(board);d.text((5,5),style+' | 27 exact first-line recipes | baseline first diagnostic sample',fill='white')
 for j,(i,e) in enumerate(chosen):
  im,_=compose(e,style);d.text((5,35+j*80),repr(e['recipe']),fill='white');board.paste(im,(160,35+j*80),im)
 r.save(board,r.Path('composition_'+style+'.png'))
 # Two-line descriptors: exact LF; COUNTER keeps its second-line leading space.
 recipes=r.P['composition_recipes'];board=Image.new('RGB',(1000,50+len(recipes)*100),(38,38,38));d=ImageDraw.Draw(board)
 for j,recipe in enumerate(recipes):
  second=(' ' if recipe=='I' else '')+'100p';text=recipe+'\n'+second
  d.text((5,35+j*100),repr(text),fill='white');line_extents=[]
  for li,(line,sx,sy) in enumerate([(recipe,25.6,25.6),(second,32,32)]):
   x=0;tokens=[]
   for c in line:
    e=a[c];tokens.append(dict(token=c,texture=e['texture'],x=x,width=e['width_units']*sx,height=e['height_units']*sy));x+=e['width_units']*sx*.8
   im,_=compose(dict(recipe=line,diagnostic_sample='two_line',tokens=tokens),style);board.paste(im,(260,35+j*100+li*33),im);line_extents.append(im.size)
  # 33px line origin is explicitly a diagnostic, not asserted engine baseline spacing.
 r.save(board,r.Path('two_line_'+style+'.png'))
r.dump(dict(input_pins=pins,source_baseline_exact=True,cases_per_font=276,source_overlap_cases=50,results=results,deltas=delta,method='CPU bilinear integer-rounded alpha>=32, no alpha-fade applied for collision stress; exact action14 BC3 inputs. Two-line 33px gap is diagnostic, not GPU baseline proof.'),'compositions.json')
print('COMPOSITIONS',[(s,sum(bool(c['overlaps']) for c in rows)) for s,rows in results.items()]);print('NEW_OR_INCREASED',[(s,sum(bool(x['new_or_increased_pairs']) for x in ds)) for s,ds in delta.items()])
