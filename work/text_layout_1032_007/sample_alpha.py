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
 p=ROOT/('work/font_delta_candidates_'+('007'if family=='ornate'else'006')+'/assets/'+family);abc=(p/f'fe_font_{family}.abc').read_bytes();bc3=(p/'atlas.bc3').read_bytes();h,g,_=m.abc(abc);fonts['FONT_'+family.upper()]=(h,g,d.decode_bc3(bc3,h[2],h[3]).getchannel('A'))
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
allpairs=[]
for label,rows,pairs in [('EN source',source,r['credits']['source_english_same_accepted_assets']['adjacent_ink_bbox_overlaps']),('KO candidate',candidate,r['credits']['adjacent_ink_bbox_overlaps'])]:
 for pair in pairs:
  a=rows[pair['previous']];b=rows[pair['next']];common=ImageChops.darker(mask(a,a['y']),mask(b,a['y']));hist=common.histogram();allpairs.append(dict(population=label,previous=a['id'],next=b['id'],nonzero_overlap_samples=sum(hist[1:]),above8=sum(hist[9:]),max_common_alpha=max(i for i,v in enumerate(hist)if v)))

source_nonzero={(x['previous'],x['next']):x for x in allpairs if x['population']=='EN source' and x['nonzero_overlap_samples']}
newpairs=[x for x in allpairs if x['population']=='KO candidate' and x['nonzero_overlap_samples'] and (x['previous'],x['next'])not in source_nonzero]
prior=json.loads((ROOT/'work/text_layout_1017_005/credits_alpha_comparison.json').read_bytes())
audit.need(allpairs==prior['all_bbox_warning_pairs_alpha_sampled'],'all inherited sampled-alpha diagnostics must agree')
rawbio=[dict(profile=b['profile'],wording_id=e['id'],width=e['metrics']['pen'],comparison_width=425,not_serialized=True)for b in r['biographies']for e in b['raw_logical_units']if e['metrics']['pen']is not None and e['metrics']['pen']>425]
pins['work/text_layout_1017_005/credits_alpha_comparison.json']=hashlib.sha256((ROOT/'work/text_layout_1017_005/credits_alpha_comparison.json').read_bytes()).hexdigest()
pins['work/text_layout_1032_007/result.json']=hashlib.sha256((OUT/'result.json').read_bytes()).hexdigest()
report=dict(status='CURRENT_FONT_SAMPLED_ALPHA_DIAGNOSTIC_NOT_RUNTIME',font_combination='SIMPLE006_ORNATE007',assumptions=prior['assumptions'],all_bbox_warning_pairs_alpha_sampled=allpairs,new_sampled_overlap_pairs=newpairs,all_current_samples_equal_prior=True,raw_biography_width_warnings=rawbio,raw_biography_warning_count=len(rawbio),unadopted_plan005_width_overflows=r['summary']['biography_plan_width_overflows'],current_linespacing=0,timeout_seconds=185,spacing_alternatives_selected=False,changes_applied=False,input_pins=pins,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
raw=audit.enc(report);path=OUT/'credits_alpha_comparison.json'
if '--verify'in sys.argv:audit.need(path.read_bytes()==raw,'sampled alpha report reproduction')
else:
 with path.open('xb')as f:f.write(raw)
print(json.dumps(dict(pair_count=len(allpairs),new_sampled_pairs=[(e['previous'],e['next'])for e in newpairs],raw_bio_warnings=len(rawbio),sha256=hashlib.sha256(raw).hexdigest())))
