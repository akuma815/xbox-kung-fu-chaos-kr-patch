import verify_independent as v
import json,math,re
import numpy as np
from PIL import Image
H,P=v.H,v.P
load=lambda p:json.loads((H/p).read_text(encoding='utf-8'))
m=load('manifest.json');models={x['model_id']:x for x in load('models.json')};measure=load('measurements.json');entries={e['id']:e for e in v.c['entries'] if e['role']=='instruction'}
checks=[]
def ck(b,s):checks.append({'check':s,'pass':bool(b)})
for p,d in m['source_hashes_before_and_after'].items():ck(v.sha((P/p).read_bytes())==d,'source '+p)
for p,d in m['payload_hashes'].items():ck(v.sha((H/p).read_bytes())==d,'payload '+p)
for x in models.values():
 e=entries[x['id']];height,overflow,rows=v.expected(e['draft_text'],x['configuration_alternative']['icons']);g=x['geometry']
 ck(height==g['height'] and overflow==g['overflow'] and [(r['width'],r['start_x'],r['y']) for r in g['rows']]==[r[:3] for r in rows],x['model_id']+' saved geometry')
 ck('\\n'.join(r['text'] for r in g['rows'])==e['draft_text'],x['model_id']+' authored rows unchanged')
textures={'font':np.asarray(Image.frombytes('RGBA',(512,1024),(P/'work/simple_unified_candidate_002/assets/atlas.bc3').read_bytes(),'bcn',3)),'icons':np.asarray(Image.frombytes('RGBA',(128,128),(P/'extracted/jam/global_en/global_en.txd').read_bytes()[177296:177296+16384],'bcn',3))}
def styles(i):
 b=v.c['style_evidence'][str(i)]['source_block'];val=lambda s:int(float(re.search(r'\b'+s+r'\s*\(\s*([0-9.]+)',b).group(1)))
 return {'text':[val('Text'+s) for s in ['Red','Green','Blue','Alpha']],'shadow':[val('Shadow'+s) for s in ['Red','Green','Blue','Alpha']]}
def pixel(items,style,px,py):
 dst=[float(232 if style==23 else 56)]*3;colors=styles(style)
 for q in items:
  for shadow in (True,False):
   x=q['x']+(1.5 if shadow else 0);y=q['y']+(1.5 if shadow else 0)
   if not(x<=px+.5<x+q['width'] and y<=py+.5<y+q['height']):continue
   color=([0,0,0,255] if shadow else [255]*4) if q['kind']=='icons' else colors['shadow' if shadow else 'text']
   s=v.scalar(textures[q['kind']],q['uv'],x,y,q['width'],q['height'],px,py)
   mod=[round(s[k]*color[k]/255*(q['opacity'] if k==3 else 1)) for k in range(4)];a=mod[3]/255
   dst=[mod[k]*a+dst[k]*(1-a) for k in range(3)]
 return [round(z) for z in dst]
scalar_total=0;maxdiff=0;image_hashes={}
for pr in measure:
 im=Image.open(H/pr['path']).convert('RGB');crop=im.crop((16,64,656,544));rgb=np.asarray(crop);items=models[pr['model_id']]['geometry']['items']
 ck(im.size==(672,620) and pr['nominal_image_rectangle_in_labeled_png']==[16,64,656,544],'label bounds '+pr['path'])
 ck(v.sha(crop.tobytes())==pr['nominal_scene_rgb_sha256'],'unmodified nominal crop '+pr['path']);image_hashes[pr['path']]=v.sha(crop.tobytes())
 selected=[items[k] for k in sorted(set([0,len(items)//4,len(items)//2,3*len(items)//4,len(items)-1]))]+[q for q in items if q['kind']=='icons']
 points={(0,0),(639,479),(320,220)}
 for q in selected:
  for fx,fy in [(.2,.2),(.5,.5),(.8,.8),(.9,.95)]:points.add((math.floor(q['x']+q['width']*fx),math.floor(q['y']+q['height']*fy)))
 err=0
 for px,py in points:
  if not(0<=px<640 and 0<=py<480):continue
  want=pixel(items,pr['style'],px,py);err=max(err,max(abs(want[k]-int(rgb[py,px,k])) for k in range(3)));scalar_total+=1
 maxdiff=max(maxdiff,err);ck(err==0,'independent scalar crop pixels '+pr['path'])
for f in load('fixtures/overflow_fixtures.json'):
 h,o,rr=v.expected(f['text'],{});g=f['geometry'];ck(o and g['overflow'] and h==g['height'],'fixture overflow '+f['id'])
 ck([(q['x'],q['opacity']) for q in g['items']]==[(q[1],q[5]) for r in rr for q in r[3]],'fixture sequential opacity '+f['id'])
ck(len(models)==35 and len(measure)==70 and len(entries)==27,'scope denominator')
r={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':checks,'scalar_samples_checked':scalar_total,'scalar_max_pixel_difference':maxdiff,'nominal_crop_pixel_hashes':image_hashes,'manifest_sha256':v.sha((H/'manifest.json').read_bytes()),'limits':['Static CPU diagnostic only; no runtime, background, safe-area or whole-screen overlap claim.','Scalar samples verify selected pixels, not an independently regenerated full-frame image.','Source font decoded BC3 validation is separately pinned in font reviewer report.']}
(H/'review/generated_artifact_verification.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(r['status'],len(checks),'checks;',scalar_total,'scalar pixels;',maxdiff,'max error')
for c in checks:
 if not c['pass']:print('FAIL',c['check'])
