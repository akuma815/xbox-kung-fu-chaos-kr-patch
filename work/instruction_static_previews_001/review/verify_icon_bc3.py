import pathlib,struct,hashlib,json
import numpy as np
from PIL import Image
H=pathlib.Path(__file__).resolve().parents[1];P=H.parents[1]
data=(P/'extracted/jam/global_en/global_en.txd').read_bytes()[177296:177296+16384]
def rgb565(v):
 r,g,b=(v>>11)&31,(v>>5)&63,v&31
 return [(r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2)]
out=np.zeros((128,128,4),dtype=np.uint8)
for by in range(32):
 for bx in range(32):
  block=data[(by*32+bx)*16:(by*32+bx+1)*16];a0,a1=block[:2];al=[a0,a1]
  if a0>a1:al += [((7-i)*a0+i*a1)//7 for i in range(1,7)]
  else:al += [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255]
  abits=int.from_bytes(block[2:8],'little');c0,c1,bits=struct.unpack('<HHI',block[8:]);c=[rgb565(c0),rgb565(c1)]
  # BC3 always uses the four-color palette, independent of endpoint ordering.
  c += [[(2*c[0][k]+c[1][k])//3 for k in range(3)],[(c[0][k]+2*c[1][k])//3 for k in range(3)]]
  for i in range(16):out[by*4+i//4,bx*4+i%4]=c[(bits>>(i*2))&3]+[al[(abits>>(i*3))&7]]
ref=np.asarray(Image.frombytes('RGBA',(128,128),data,'bcn',3));diff=np.abs(out.astype(int)-ref.astype(int));report={'status':'PASS' if not np.any(diff) else 'FAIL','method':'Standalone scalar BC3 alpha/color block decoder; no renderer functions used. Full RGBA comparison with Pillow.','payload_sha256':hashlib.sha256(data).hexdigest(),'decoded_scalar_rgba_sha256':hashlib.sha256(out.tobytes()).hexdigest(),'decoded_pillow_rgba_sha256':hashlib.sha256(ref.tobytes()).hexdigest(),'pixels':16384,'channels':65536,'differing_channels':int(np.count_nonzero(diff)),'max_difference':int(diff.max()),'reviewer_code_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'limit':'Establishes file decoding equivalence only, not runtime GPU texture upload or sampler behavior.'};(H/'review/icon_bc3_verification.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
