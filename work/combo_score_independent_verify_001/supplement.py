# Independent companion verification of named source extent and 276 compositions.
import verify as v
from PIL import Image
import numpy as np
import math,struct
R=v.R;O=v.O
plan=v.js(R/'work/combo_score_native_plan_001/plan.json');ip=plan['actual_ISOs']['009'];iso=R/ip['path'];stat=(iso.stat().st_size,iso.stat().st_mtime_ns);fs,embedded=v.iso_named(iso);v.ck(embedded['global_en.group']==v.bj,'independent named ISO009 group')
alphabet={}
for entry in v.js(R/'work/hud_graphics_consumer_context_001/context.json')['alphabet47']:alphabet.setdefault(entry['token'],entry)
imgs={}
for path in ['work/action_hud_native_001/candidate_001/global_en.txd','extracted/jam/global_common/global_common.txd']:
 b=(R/path).read_bytes();root=v.chunks(b,0,len(b))[0]
 for t,a,z in v.chunks(b,*root[1:]):
  if t!=21:continue
  _,s,e=v.chunks(b,a,z)[0];n=b[s+8:s+40].split(b'\0')[0].decode('ascii')
  if b[s+87]!=15 or n not in {x['texture'] for x in alphabet.values()}:continue
  w,h=struct.unpack_from('<HH',b,s+80);imgs[n]=Image.fromarray(v.decode(b[s+92:s+92+w*h],w,h))
samples=plan['composition_geometry'][:]
for text in plan['score_line_fixtures']:
 for label,sx,sy in [('style4second',22,22),('style0second',24,24),('style3secondbase',32,32),('style3second95',40,24),('style3second99',78.656,17.6)]:
  x=0;ts=[]
  for char in text:
   entry=alphabet[char];ts.append(dict(token=char,texture=entry['texture'],x=x,width=entry['width_units']*sx,height=entry['height_units']*sy));x+=entry['width_units']*sx*.8
  samples.append(dict(recipe=text,diagnostic_sample=label,tokens=ts))
results={}
for style,data in [('Source',v.bt),('BC3',v.ft)]:
 current=imgs.copy()
 for n in v.scope|{'hud_ko'}:
  s,e=v.bn[n];w,h=struct.unpack_from('<HH',data,s+80);current[n]=Image.fromarray(v.decode(data[s+92:e],w,h))
 rows=[]
 for sample in samples:
  width=math.ceil(max(t['x']+t['width'] for t in sample['tokens']))+1;height=math.ceil(max(t['height'] for t in sample['tokens']))+1;previous=[];hits=[]
  for token in sample['tokens']:
   if token['texture'] is None:continue
   im=current[token['texture']].resize((round(token['width']),round(token['height'])),Image.Resampling.BILINEAR);mask=np.zeros((height,width),bool);x=round(token['x']);mask[:im.height,x:x+im.width]=np.asarray(im)[:,:,3]>=32
   for char,prior in previous:
    count=int(np.count_nonzero(mask & prior))
    if count:hits.append(dict(left=char,right=token['token'],overlap_pixels_alpha_ge32=count))
   previous.append((token['token'],mask))
  rows.append(dict(recipe=sample['recipe'],sample=sample['diagnostic_sample'],descriptor_extent=[width,height],overlaps=hits))
 results[style]=rows
expected=v.js(v.P/'compositions.json');v.ck(results==expected['results'],'independent all composition rows');v.ck(results['Source']==v.js(R/'work/combo_score_native_plan_001/composition_baseline.json')['cases'],'original overlaps exact');v.ck(len(samples)==276 and sum(bool(x['overlaps']) for x in results['Source'])==50 and not any(x['overlaps'] for x in results['BC3']),'overlap denominators');v.ck(stat==(iso.stat().st_size,iso.stat().st_mtime_ns),'ISO unchanged stat')
for p,h in v.inputs.items():v.ck(v.H(p.read_bytes())==h,'final inputs unchanged')
v.put('supplement.json',dict(status='PASS',named_ISO009_group=fs['global_en.group'],named_group_matches_pinned_baseline=True,whole_ISO_hash='not needed; exact parsed extent compared',ISO_unmodified=True,source_compositions=276,candidate_compositions=276,source_overlap_cases=50,candidate_overlap_cases=0,composition_rows_exact=True))
print('PASS source extent and independent compositions')

