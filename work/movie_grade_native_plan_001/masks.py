import json,hashlib,struct
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
p=J('work/movie_grade_native_plan_001/source_and_noop.json');c=J('work/movie_grade_native_plan_001/current008_and_consumer.json');masks=[]
literals=['초대박','뜻밖의 흥행작','본전','망작','비디오 직행']
for a,t,text in zip(p['english'],c['terms'],literals):
 assert t['wording']==text and t['name']==a['name']
 im=Image.open(R/a['source_png']).convert('RGBA');w,h=im.size;raw=im.tobytes();alpha=im.getchannel('A').tobytes();env=a['proposed_edit']['rectangle_half_open'];runs=[]
 for y in range(h):
  x=0
  while x<w:
   if not alpha[y*w+x]:x+=1;continue
   start=x
   while x<w and alpha[y*w+x]:x+=1
   runs.append([y,start,x])
 clean=bytearray(raw)
 for y in range(env[1],env[3]):
  for x in range(env[0],env[2]):clean[(y*w+x)*4:(y*w+x)*4+4]=bytes(4)
 assert H(clean)==a['proposed_edit']['clean_reference_rgba_sha256']; assert struct.unpack_from('<II',bytes.fromhex(a['header_hex']))==(5,0x1102)
 masks.append(dict(name=a['name'],alpha_nonzero_row_runs_y_x0_x1=runs,editable_half_open=env,editable_native_block_indices=a['proposed_edit']['editable_native_block_indices'],protected_native_block_indices=a['proposed_edit']['protected_native_block_indices'],protected_pixels='Every pixel outside editable rectangle; native byte identity also required for every protected block, including hidden RGB.',clean_reference_algorithm='RGBA = (0,0,0,0) inside rectangle; exact decoded source outside. Proposed comparison reference, not adopted artwork.',clean_reference_rgba_sha256=H(clean),native_filter_addressing_hex='0x00001102',format_interpretation='platform Xbox5; filter2 linear, U1/V1 wrap per existing rank filter addendum; actual GPU state unresolved',base_display_envelope=[v*t['base_scale_from_native'][i%2] for i,v in enumerate(env)]))
out={'schema':1,'masks':masks,'source_visual_review':'All five bound originals viewed individually. Text with integral strokes/shading/shadows only; no separate visible background ornament. Colors and treatments vary by movie grade; preserve distinction. Transparent region is not an opaque black background.','source_reference_code_pins':{str(q.relative_to(R)):H(q.read_bytes()) for q in [R/'workspace/scripts/analyze_jam.py',R/'work/locked_label_native_codec_001/prepare_current_candidate.py',R/'work/locked_label_native_codec_001/bc3_reference.py',R/'work/integrated_image_independent_verify_007/verify.py']}}
f=O/'exact_masks_and_format.json'
if f.exists():assert json.loads(f.read_text('utf8'))==json.loads(json.dumps(out))
else:f.write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print('MASKS_AND_FIXED_LITERALS_PASS')
