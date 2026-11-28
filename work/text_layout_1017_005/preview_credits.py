"""Diagnostic 8x alpha sample comparison, NOT a runtime screenshot/GPU emulation."""
from pathlib import Path
import json,struct,math,sys,hashlib
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageChops,ImageFont
import audit
ROOT=audit.ROOT;OUT=audit.OUT;S=8
r=json.loads((OUT/'result.json').read_bytes());candidate={x['id']:x for x in r['credits']['rows']};source={x['id']:x for x in r['credits']['source_english_same_accepted_assets']['rows']}
m=audit.module('workspace/scripts/analyze_ui_font_requirements_015.py');d=audit.module('work/font_candidates_005_independent_verify/reviewed004.py');fonts={};pins={}
for family in ['simple','ornate']:
 p=ROOT/f'work/{family}_expanded_candidate_005/assets';abc=(p/f'fe_font_{family}.abc').read_bytes();bc3=(p/'atlas.bc3').read_bytes();h,g,_=m.abc(abc);fonts['FONT_'+family.upper()]=(h,g,d.decode_bc3(bc3,h[2],h[3]).getchannel('A'))
 for f in [p/f'fe_font_{family}.abc',p/'atlas.bc3']:pins[f.relative_to(ROOT).as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()
def mask(row,y0):
 h,g,a=fonts[row['family']];s=row['scale'];out=Image.new('L',(490*S,90*S));pen=(490-row['width'])/2 if row['width']<=490 else 0;y=row['y']-y0+(20*s-h[1]*s)/2+12
 for c in row['text']:
  q=g[ord(c)];pen=m.f32(pen+m.f32(q['left']*s));u,v,u1,v1=q['uv'];w=q['bitmap_width']*s;hh=h[1]*s
  if w>0:
   # Pixel-center positions on an8x grid. UV maps to texel centers with -0.5.
   for dx,dy,opacity in [(1.5,1.5,170),(0,0,255)]:
    x=pen+dx;yy=y+dy;left=math.floor(x*S);top=math.floor(yy*S);right=math.ceil((x+w)*S);bottom=math.ceil((yy+hh)*S)
    sx=(u1-u)*h[2]/w;sy=(v1-v)*h[3]/hh
    tile=a.transform((right-left,bottom-top),Image.Transform.AFFINE,(sx/S,0,u*h[2]+(left/S-x)*sx-.5,0,sy/S,v*h[3]+(top/S-yy)*sy-.5),resample=Image.Resampling.BILINEAR)
    if opacity!=255:tile=tile.point(lambda z:z*opacity//255)
    layer=Image.new('L',out.size);layer.paste(tile,(left,top));out=ImageChops.lighter(out,layer)
  pen=m.f32(pen+m.f32(q['advance']*s))
 return out
canvas=Image.new('RGB',(2000,1690),'white');draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
draw.text((20,10),'STATIC ACCEPTED-ATLAS ALPHA MODEL, NOT RUNTIME | 8x samples, 4x displayed crop',fill='black',font=font)
draw.text((20,44),'Blue = previous; red = next; green = shared nonzero alpha. Shadow170/255. No new bbox overlap, but some pixel positions differ.',fill='black',font=small)
results=[]
for n,pair in enumerate([(51,52),(98,99),(140,141)]):
 for j,(label,rows)in enumerate([('EN source',source),('KO candidate',candidate)]):
  a,b=[rows[i]for i in pair];aa=mask(a,a['y']);bb=mask(b,a['y']);both=ImageChops.darker(aa,bb);nz=both.getbbox();hist=both.histogram();results.append(dict(pair=pair,population=label,nonzero_overlap_samples=sum(hist[1:]),overlap_samples_alpha_above8=sum(hist[9:]),max_common_alpha=max(i for i,v in enumerate(hist)if v),sample_grid=8,scope='bilinear alpha sampled model including shadow, not target GPU'))
  # Crop common central text region and downsample only for manageable preview.
  combo=Image.new('RGB',aa.size,'white');blue=Image.new('RGB',aa.size,(20,70,220));red=Image.new('RGB',aa.size,(220,40,40));combo.paste(blue,(0,0),aa);combo.paste(red,(0,0),bb);combo.paste((0,180,0),(0,0),both.point(lambda x:255 if x else 0))
  crop=combo.crop((110*S,0,355*S,65*S)).resize((980,260),Image.Resampling.NEAREST);x=10+j*1000;y=110+n*490
  canvas.paste(crop,(x,y+40));draw.text((x,y),f'{label} physical lines{pair[0]}->{pair[1]} | SIMPLE scale1',fill='black',font=font)
  draw.text((x,y+315),f'Common alpha samples: {sum(hist[1:])}; max common alpha: {max(i for i,v in enumerate(hist)if v)}',fill='black',font=small)
  draw.text((x,y+345),'All bounds are local scrolly space; scroll position translates both rows equally.',fill='black',font=small)
allpairs=[]
for label,rows,pairs in [('EN source',source,r['credits']['source_english_same_accepted_assets']['adjacent_ink_bbox_overlaps']),('KO candidate',candidate,r['credits']['adjacent_ink_bbox_overlaps'])]:
 for pair in pairs:
  a=rows[pair['previous']];b=rows[pair['next']];common=ImageChops.darker(mask(a,a['y']),mask(b,a['y']));hist=common.histogram();allpairs.append(dict(population=label,previous=a['id'],next=b['id'],nonzero_overlap_samples=sum(hist[1:]),above8=sum(hist[9:]),max_common_alpha=max(i for i,v in enumerate(hist)if v)))
name='credits_comparison_STATIC_NOT_RUNTIME.png'
import io
buffer=io.BytesIO();canvas.save(buffer,format='PNG');png=buffer.getvalue()
if '--verify'in sys.argv:audit.need((OUT/name).read_bytes()==png,'preview reproduction')
else:
 with (OUT/name).open('wb')as f:f.write(png)

report=dict(status='DIAGNOSTIC_NOT_RUNTIME',assumptions=['Pillow bilinear texel-center mapping at8x samples, not Xbox/D3D rasterization.','Main alpha255 and shadow170; shadow offset1.5 pixels.','Per-row summed alpha uses maximum, not GPU source-over; common-alpha overlap tests include main and shadow.','No camera, screen, emulator, UI or game input used.','51 includes a translated role but51/52 bbox overlap is unchanged.98/99 includes changed prose with decreased bbox overlap. No newly introduced bbox overlap exists.'],results=results,all_bbox_warning_pairs_alpha_sampled=allpairs,input_pins=pins,preview_sha256=hashlib.sha256((OUT/name).read_bytes()).hexdigest())
source_nonzero={(x['previous'],x['next']):x for x in allpairs if x['population']=='EN source' and x['nonzero_overlap_samples']}
report['new_sampled_overlap_pairs']=[x for x in allpairs if x['population']=='KO candidate' and x['nonzero_overlap_samples'] and (x['previous'],x['next'])not in source_nonzero]
report['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();report['result_sha256']=hashlib.sha256((OUT/'result.json').read_bytes()).hexdigest()
raw=(json.dumps(report,indent=2)+'\n').encode()
if '--verify'in sys.argv:audit.need((OUT/'credits_alpha_comparison.json').read_bytes()==raw,'alpha report reproduction')
else:(OUT/'credits_alpha_comparison.json').write_bytes(raw)
print(json.dumps(dict(representative=results,all_pairs=len(allpairs),nonzero_pairs=[x for x in allpairs if x['nonzero_overlap_samples']])))
