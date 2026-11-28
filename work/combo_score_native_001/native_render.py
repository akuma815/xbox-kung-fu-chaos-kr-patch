import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parents[1]
sys.path[:0]=[str(R/'workspace/scripts'),str(R/'work/locked_label_native_codec_001')]
from analyze_jam import txd
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
P=J('work/combo_score_native_plan_001/plan.json')
def save(im,p):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
def dump(v,p):(O/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
images={}
for style,path in [('Source','work/integrated_development_image_009/global_en.txd'),('BC3','work/combo_score_native_001/candidate_001/global_en.txd')]:
 b=(R/path).read_bytes()
 for e in txd(b)['textures']:
  if e['name'] not in [i['name'] for i in P['items']]:continue
  s=e['struct_offset'];n=b[s:s+e['struct_size']]
  if n[87]!=15:continue
  import struct
  w,h=struct.unpack_from('<HH',n,80);images[style,e['name']]=Image.frombytes('RGBA',(w,h),decode_bc3(n[92:92+w*h],w,h))

