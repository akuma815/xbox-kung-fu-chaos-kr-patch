from pathlib import Path
import sys,json,struct,hashlib
import numpy as np
from PIL import Image
import texture2ddecoder
from opaque_bc3_v1 import palette,encode_block,encode_image
O=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
def check(raw):
 a=Image.frombytes('RGBA',(4,4),raw,'bcn',(3,'DXT5'))
 b=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(raw,4,4),'raw','BGRA')
 if a.tobytes()!=b.tobytes():raise ValueError('Decoder disagreement')
 return a
# All index positions and endpoint orders, including equal, c0<c1 and black/white/primary endpoints.
count=0
for a,b in [(0,65535),(65535,0),(0,0),(65535,65535),(63488,31),(31,2016),(2016,63488)]:
 for ix in range(4):
  bits=sum(ix<<(2*j) for j in range(16));raw=bytes([255,255,0,0,0,0,0,0])+struct.pack('<HHI',a,b,bits)
  im=Image.frombytes('RGBA',(4,4),raw,'bcn',(3,'DXT5'));expected=tuple(int(v) for v in palette(a,b)[ix])+(255,)
  if a>b or ix<2:check(raw)
  if any(c!=expected for c in im.getdata()):raise ValueError('Standards palette mismatch')
  count+=1
rng=np.random.default_rng(20261108)
for _ in range(80):
 p=rng.integers(0,256,(16,3),dtype=np.int32);raw=encode_block(p)
 if raw!=encode_block(p):raise ValueError('Nondeterminism')
 if check(raw).getchannel('A').getextrema()!=(255,255):raise ValueError('Alpha')
src=O/'candidate_002';comp=Image.open(src/'candidate_protected_composite_256.png').convert('RGBA');seed=(src/'load_back.bc3').read_bytes()
encoded=encode_image(comp,seed);orig=bytearray(seed);plan=json.loads((O.parent/'loading_logo_patch_001/source_and_roundtrip.json').read_text())
for n in plan['block_plan']['allowed_block_indices']:orig[n*16:(n+1)*16]=encoded[n*16:(n+1)*16]
out=O/'codec_comparison_002';out.mkdir(exist_ok=False);raw=bytes(orig)
dec=Image.frombytes('RGBA',(256,256),raw,'bcn',(3,'DXT5'));ind=Image.frombytes('RGBA',(256,256),texture2ddecoder.decode_bc3(raw,256,256),'raw','BGRA')
if dec.tobytes()!=ind.tobytes():raise ValueError('Full image independent disagreement')
(out/'optimized_native_256.png').write_bytes(b'') # replaced immediately by lossless PNG encoder, no source mutation
dec.save(out/'optimized_native_256.png');(out/'optimized.bc3').write_bytes(raw)
errors=[abs(a-b) for a,b in zip(comp.convert('RGB').tobytes(),dec.convert('RGB').tobytes())]
report={'known_independent_decoder_limit':'texture2ddecoder1.0.6 incorrectly applies BC1 three-color rule when color0<=color1; standard palette tests use Pillow. Encoder canonicalizes color0>=color1 and equal endpoints use index0.', 'palette_fixture_count':count,'random_determinism_and_alpha_tests':80,'all_rgb_mae':sum(errors)/len(errors),'all_rgb_rmse':(sum(e*e for e in errors)/len(errors))**.5,'max_rgb_error':max(errors),'payload_sha256':H(raw),'independent_full_decode_exact':True,'codec_source_sha256':H((O/'opaque_bc3_v1.py').read_bytes()),'numpy_version':np.__version__,'specification':'https://learn.microsoft.com/en-us/windows/win32/direct3d9/textures-with-alpha-channels','scope':'Opaque BC3 only, fixed4x4 blocks; no general alpha encoder claim; no quality acceptance threshold; visual selection pending.'}
(out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

