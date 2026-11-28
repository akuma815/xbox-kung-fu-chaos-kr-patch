from pathlib import Path
import json,re,struct,hashlib,numpy as np
H=Path(__file__).resolve().parent;R=H.parents[1]
s=json.loads((H/'source_asf.json').read_text());c=json.loads((H/'candidate_asf.json').read_text());r=json.loads((H/'result.json').read_text());m=json.loads((H/'pixel_metrics.json').read_text());recipe=json.loads((H/'recipe.json').read_text())
source_pts=[int(x[1]) for x in re.finditer(r'n:\s*\d+ pts:\s*(-?\d+)',(H/'decode_source_yuv.log').read_text())]
expected=json.loads((R/'work/title_region_plan_001/extraction_manifest.json').read_text())
assert source_pts==[x['normalized_pts_ms'] for x in expected['frames']]
assert all(source_pts[n]<=t for n,t in zip(recipe['display_source_decode_index'],recipe['object_pts_ms']))
agg={}
for x in m:
 for name,v in x['metrics'].items():
  a=agg.setdefault(name,dict(object_count=0,samples=0,changed=0,absolute_error_sum=0,squared_error_sum=0,max_absolute_error=0));a['object_count']+=1;a['samples']+=v['samples'];a['changed']+=v['changed'];a['absolute_error_sum']+=round(v['mae']*v['samples']);a['squared_error_sum']+=round(v['mse']*v['samples']);a['max_absolute_error']=max(a['max_absolute_error'],v['max_absolute_error'])
for a in agg.values():a['mae']=a['absolute_error_sum']/a['samples'];a['mse']=a['squared_error_sum']/a['samples'];a['changed_percent']=100*a['changed']/a['samples']
codec={}
for label,asf in [('source',s),('candidate',c)]:
 streams=[]
 for sid,v in asf['streams'].items():
  b=bytes.fromhex(v['type_specific_hex']);d={'stream_id':sid,'type_guid':v['type_guid'],'type_specific_hex':v['type_specific_hex']}
  if v['type_guid'].startswith('bc19efc0'):
   d.update({'width':struct.unpack_from('<I',b,0)[0],'height':struct.unpack_from('<I',b,4)[0],'bitmap_compression':b[27:31].decode('ascii'),'codec_private_hex':b[51:].hex()})
  streams.append(d)
 codec[label]=streams
summary={'source_decode_pts_match_extraction_manifest':True,'metrics_denominator':'300 timed objects equally weighted, NOT wall-clock-duration weighted. Full YUV includes all luma/chroma samples. Regional metrics use luma only and are provisional protected review boxes, not accepted write masks.','aggregate':agg,'codec':codec}
(H/'verification_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
