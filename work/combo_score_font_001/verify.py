from pathlib import Path
import json,hashlib,subprocess,sys
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()
def snapshot():return {str(p.relative_to(O)):H(p.read_bytes()) for p in sorted(O.rglob('*')) if p.is_file() and p.suffix in ['.png','.json'] and p.name not in ['SHA256.json','repeat_run.json']}
before=snapshot();subprocess.run([sys.executable,str(O/'compositions.py')],check=True,stdout=subprocess.DEVNULL);after=snapshot();assert before==after
v=json.loads((O/'verification.json').read_text('utf8'))
for p,h in v['input_pins'].items():assert H((R/p).read_bytes())==h
for f in v['fonts'].values():assert H(Path(f['path']).read_bytes())==f['sha256']
checks=[]
for e in v['records']:
 n=e['name'];f=e['font'];src=Image.open(O/'source'/(n+'.png')).convert('RGBA');out=Image.open(O/f/(n+'_composite.png')).convert('RGBA');new=Image.open(O/f/(n+'_new.png')).convert('RGBA');x0,y0,x1,y1=e['mask'];count=0
 for y in range(src.height):
  for x in range(src.width):
   if not (x0<=x<x1 and y0<=y<y1):assert src.getpixel((x,y))==out.getpixel((x,y));assert new.getpixel((x,y))[3]==0;count+=1
 checks.append(dict(name=n,font=f,protected_pixels=count,full_mask=count==0,no_spill=True,exact_protected_rgba=True))
ko=Image.open(O/'source/hud_ko.png').convert('RGBA');s=json.loads((R/'work/combo_score_native_plan_001/source_and_noop.json').read_text('utf8'));e=next(e for e in s['english'] if e['name']=='hud_ko');assert H(ko.tobytes())==e['rgba_sha256_reference_decoder']
c=json.loads((O/'compositions.json').read_text('utf8'));assert c['source_baseline_exact'] and c['source_overlap_cases']==50
assert all(not x['new_or_increased_pairs'] for ds in c['deltas'].values() for x in ds)
(O/'repeat_run.json').write_text(json.dumps(dict(reproduced_identically=True,artifact_count=len(after),checks=checks,ko_exact=True,source_276_exact=True),indent=2)+'\n','utf8')
pins={str(p.relative_to(O)):H(p.read_bytes()) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='SHA256.json' and '__pycache__' not in str(p)};(O/'SHA256.json').write_text(json.dumps(pins,indent=2)+'\n','utf8');print('PASS',len(after),'repeated artifacts;',len(checks),'protected/no-spill checks')
