import json,sys,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(R/'work/locked_label_native_codec_001'))
from bc3_reference import decode_bc3
H=lambda x:hashlib.sha256(x).hexdigest()
s=json.loads((O/'source_and_noop.json').read_text('utf-8'));src=(R/'extracted/jam/global_en/global_en.txd').read_bytes();out=[]
for e in s['english']:
 f=e['format'];w,h=f['width'],f['height'];off=e['source_offsets']['payload_txd'];raw=src[off:off+f['payload_bytes']];rgba=decode_bc3(raw,w,h);a=e['proposed_edit']['rectangle_half_open']; b=[min(a[0],4),0,max(a[2],w-4),h];masks=[]
 for label,rect in [('source_envelope',a),('wider_canvas',b)]:
  edit=[i for i in range(len(raw)//16) if rect[0]<=(i%(w//4))*4<rect[2] and rect[1]<=(i//(w//4))*4<rect[3]]; protected=sorted(set(range(len(raw)//16))-set(edit));clean=bytearray(rgba)
  for y in range(rect[1],rect[3]):clean[(y*w+rect[0])*4:(y*w+rect[2])*4]=bytes((rect[2]-rect[0])*4)
  assert all(clean[i:i+4]==rgba[i:i+4] for y in range(h) for x in range(w) if not(rect[0]<=x<rect[2] and rect[1]<=y<rect[3]) for i in [(y*w+x)*4])
  assert all(clean[(y*w+x)*4+3]==0 for y in range(h) for x in range(w))
  masks.append({'name':label,'rectangle_half_open':rect,'editable_blocks':edit,'protected_blocks':protected,'clean_RGBA_sha256':H(clean),'clean_rule':'zero RGBA inside rectangle; exact source RGBA outside','all_source_ink_removed':True,'protected_RGBA_exact':True,'adopted':False})
 runs=[]
 for y in range(h):
  rr=[];start=None
  for x in range(w+1):
   visible=x<w and rgba[(y*w+x)*4+3]!=0
   if visible and start is None:start=x
   if not visible and start is not None:rr.append([start,x]);start=None
  runs.append(rr)
 out.append({'name':e['name'],'individually_viewed_original_png':e['source_png'],'source_png_sha256':e['source_png_sha256'],'observation':'Standalone angular text with integral shading on transparency; no separate nontext ornament observed','source_alpha_runs_by_row':runs,'source_alpha_bbox':e['nonzero_alpha_bbox_half_open'],'proposals':masks})
d={'status':'source/native preparation only; no artwork/native files created','rows':out,'original_locale_native_TXD_JAM_noops':len(s['same_name_inventory_variants']),'current009_native_TXD_JAM_noops':len(s['english']),'pillow_max_delta_all_variants':max(e['pillow_max_delta'] for e in s['same_name_inventory_variants']),'limits':'12 English images individually viewed; other24 locale variants decoded/byte-checked only. Retained-block no-op is not lossy re-encode identity. Consumer unresolved status does not impair physical native proof.'}
f=O/'mask_clean_reference_addendum.json'
if f.exists():assert json.loads(f.read_text('utf-8'))==d
else:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf-8')
print('12 individually viewed sources,24 proposed masks/references;36 source and12 current noops; decoder max delta',d['pillow_max_delta_all_variants'])
