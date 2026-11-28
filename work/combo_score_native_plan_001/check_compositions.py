import sys,json,struct,hashlib,math
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'workspace/scripts'),str(R/'work/locked_label_native_codec_001')]
from analyze_jam import txd
from bc3_reference import decode_bc3
from PIL import Image,ImageChops
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads((R/p).read_text('utf8'))
p=J('work/combo_score_native_plan_001/plan.json');ctx=J('work/hud_graphics_consumer_context_001/context.json');a={}
for e in ctx['alphabet47']:a.setdefault(e['token'],e)
imgs={};pins={}
for path in ['work/action_hud_native_001/candidate_001/global_en.txd','extracted/jam/global_common/global_common.txd']:
 b=(R/path).read_bytes()
 for e in txd(b)['textures']:
  if e['name'] not in {x['texture'] for x in a.values()}:continue
  s=e['struct_offset'];n=b[s:s+e['struct_size']]
  if n[87]!=15:continue
  w,h=struct.unpack_from('<HH',n,80);rgba=decode_bc3(n[92:92+w*h],w,h);imgs[e['name']]=Image.frombytes('RGBA',(w,h),rgba);pins[e['name']]=dict(path=path,native_sha256=H(n),rgba_sha256=H(rgba))
source_plan=J('work/combo_score_native_plan_001/source_and_noop.json')
candidate=(R/'work/action_hud_native_001/candidate_001/global_en.txd').read_bytes()
for e in source_plan['english']:
 rec=next(x for x in txd(candidate)['textures'] if x['name']==e['name']);st=rec['struct_offset']
 assert H(candidate[st:st+rec['struct_size']])==e['native_sha256'], 'Existing action candidate altered pending/protected neighbor'
results=[]
samples=p['composition_geometry'][:]
for recipe in p['score_line_fixtures']:
 for label,sx,sy in [('style4second',22,22),('style0second',24,24),('style3secondbase',32,32),('style3second95',40,24),('style3second99',78.656,17.6)]:
  x=0;tokens=[]
  for c in recipe:
   e=a[c];tokens.append(dict(token=c,texture=e['texture'],x=x,width=e['width_units']*sx,height=e['height_units']*sy));x+=e['width_units']*sx*.8
  samples.append(dict(recipe=recipe,diagnostic_sample=label,tokens=tokens))
for e in samples:
 width=math.ceil(max(t['x']+t['width'] for t in e['tokens']))+1;height=math.ceil(max(t['height'] for t in e['tokens']))+1;prior=[];hits=[]
 for t in e['tokens']:
  if t['texture'] is None:continue
  im=imgs[t['texture']].resize((round(t['width']),round(t['height'])),Image.Resampling.BILINEAR);m=Image.new('L',(width,height));m.paste(im.getchannel('A'),(round(t['x']),0));m=m.point(lambda v:255 if v>=32 else 0)
  for token,pm in prior:
   n=sum(v>0 for v in ImageChops.multiply(pm,m).getdata())
   if n:hits.append(dict(left=token,right=t['token'],overlap_pixels_alpha_ge32=n))
  prior.append((t['token'],m))
 results.append(dict(recipe=e['recipe'],sample=e['diagnostic_sample'],descriptor_extent=[width,height],overlaps=hits))
used={t['texture'] for e in samples for t in e['tokens'] if t['texture']}
result=dict(purpose='Read-only alpha-overlap baseline: exact existing action14 BC3 candidate with original six pending targets, protected KO, original digits/punctuation. No proposed Korean raster exists.',input_pins={k:pins[k] for k in sorted(used)},cases=results,cases_with_overlap=sum(bool(x['overlaps']) for x in results),method='Bilinear diagnostic, integer round, source alpha>=32; not GPU pixels. Preserve source collisions as baseline, do not claim prospective Korean fit.',png_or_native_written=False)
f=O/'composition_baseline.json';t=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
if f.exists():assert f.read_text('utf8')==t
else:f.write_text(t,'utf8')
print(json.dumps({'cases':len(results),'cases_with_overlap':result['cases_with_overlap'],'used_native_pins':len(used)}))
