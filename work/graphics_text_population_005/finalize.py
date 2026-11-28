import json,struct,hashlib
from pathlib import Path
from collections import Counter,defaultdict
R=Path.cwd();O=R/'work/graphics_text_population_005';H=lambda b:hashlib.sha256(b).hexdigest();ts=json.loads((R/'work/graphics_text_population_002/textures.json').read_text());a=json.loads((R/'work/graphics_text_population_002/assets.json').read_text());t=json.loads((O/'format_contracts.json').read_text());d=[x for x in json.loads((O/'dds_contracts.json').read_text()) if x['status']!='unresolved']+json.loads((O/'dds_rgb_contracts.json').read_text());reviews=[]
for x in t:
 k=x['asset_index'],x['texture_ordinal'];cl='no_obvious_text_at_sheet_scale';words=None
 if k==(96,1):cl='pixel_text_normalmap_candidate';words='BUMP'
 if k==(106,9):cl='pixel_text';words='CREW'
 if k==(106,6):cl='microtext_candidate';words='Camera-body micro labels unresolved'
 reviews.append(dict(asset_index=k[0],texture_ordinal=k[1],name=x['name'],png=x['png'],rgba_sha256=x['rgba_sha256'],visual_class=cl,transcription=words,review='Actual original-derived mip0 sheet viewed'+('; native-resolution PNG also viewed' if k in [(96,1),(106,9)] else ''),consumer_status='unresolved'))
for x in d:
 for p in x['parts']:
  if p['level']!=0:continue
  reviews.append(dict(asset_index=x['asset_index'],face=p['face'],source_asset=x['source_asset'],png=p['png'],rgba_sha256=p['rgba_sha256'],visual_class='pixel_text_axis_label' if x['asset_index']==56 else 'no_obvious_text_at_sheet_scale',transcription={'posX':'+X','negX':'-X','posY':'+Y','negY':'-Y','posZ':'+Z','negZ':'-Z'}[p['face']] if x['asset_index']==56 else None,review='Actual original-derived face mip0 sheet viewed'+('; native-resolution PNG also viewed' if x['asset_index']==56 and p['face']=='posX' else ''),consumer_status='unresolved'))
s=(R/'work/graphics_text_population_003/review_and_bind.py').read_text(encoding='utf8');exec(s[s.index('containers={'):s.index('with next(')]);sur=json.loads((R/'work/analysis/text_population_survey_001.json').read_text());targets={'sta_bump_norm','titds_crew','titds_camera','sky_cubemap.dds','sky_cubemap'};refs=[];hints=[];checked=0
with next((R/'original').glob('*.iso')).open('rb') as f:
 for c in sur['containers']:
  for m in c['members']:
   if not m['name'].endswith(('.dff','.fes','.txt')):continue
   f.seek(m['iso_offset']);b=f.read(m['size'])
   if m['name'].endswith('.dff'):
    out=[];walk(b,0,len(b),[],out);checked+=1
    for z in out:
     if z['name'] in targets:refs.append(dict(container=c['container'],member=m['name'],member_index=m['index'],member_iso_offset=m['iso_offset'],member_sha256=H(b),**z))
   else:
    for name in targets:
     off=b.find(name.encode())
     if off>=0:hints.append(dict(container=c['container'],member=m['name'],member_index=m['index'],member_iso_offset=m['iso_offset'],member_sha256=H(b),name=name,offset=off,kind='byte occurrence only'))
b=(R/'extracted/disc/default.xbe').read_bytes()
for name in targets:
 start=0
 while True:
  pos=b.find(name.encode(),start)
  if pos<0:break
  hints.append(dict(file='extracted/disc/default.xbe',sha256=H(b),name=name,offset=pos,kind='byte occurrence only'));start=pos+1
seen=set()
for p in ['002','003','004']:
 for x in json.loads((R/f'work/graphics_text_population_{p}/visual_reviews.json').read_text(encoding='utf8')):seen.add((x['asset_index'],x['texture_ordinal']))
assert len(seen)==1258
for x in t:assert (x['asset_index'],x['texture_ordinal']) not in seen;seen.add((x['asset_index'],x['texture_ordinal']))
remaining=[dict(x,source_asset=a[x['asset_index']]) for x in ts if (x['asset_index'],x['texture_ordinal']) not in seen]
for n,v in [('visual_reviews.json',reviews),('dds_final_contracts.json',d),('dff_texture_refs.json',refs),('consumer_hints.json',hints),('remaining_texture_instances.json',remaining)]: (O/n).write_text(json.dumps(v,indent=2),encoding='utf8')
print('cumulative',len(seen),'remaining',len(remaining),'mips',sum(len(x['mips']) for x in t),'DDSsubresources',sum(len(x['parts']) for x in d));print('dff',checked,'refs',refs,'hints',hints);print('remaining',Counter(a[x['asset_index']]['container'] for x in remaining))
