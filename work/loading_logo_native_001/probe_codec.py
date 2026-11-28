import sys,json,hashlib,io,struct,platform,importlib.metadata
from pathlib import Path
import PIL,PIL._imaging,PIL.DdsImagePlugin,PIL.Image
from PIL import Image
import texture2ddecoder
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def encode(im):
 s=io.BytesIO(); im.save(s,format='DDS',pixel_format='DXT5');b=s.getvalue()
 assert b[:4]==b'DDS ' and b[84:88]==b'DXT5' and len(b)==128+im.width*im.height
 assert struct.unpack_from('<II',b,12)==(im.height,im.width)
 return b[128:]
def independent(raw,w,h):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(raw,w,h),'raw','BGRA')
# Probe includes all 24-bit cube corner solids and a mixed color block.
fixtures=[]
for c in [(r,g,b,255) for r in (0,255) for g in (0,255) for b in (0,255)]:
 im=Image.new('RGBA',(4,4),c);raw=encode(im);a=Image.frombytes('RGBA',(4,4),raw,'bcn',(3,'DXT5'));b=independent(raw,4,4)
 assert a.tobytes()==b.tobytes()==im.tobytes() and raw==encode(im)
 fixtures.append({'solid':c,'encoded_sha256':H(raw),'exact_pixels':True})
im=Image.new('RGBA',(16,16));im.putdata([(x*17,y*17,((x+y)%16)*17,255) for y in range(16) for x in range(16)])
raw=encode(im);a=Image.frombytes('RGBA',im.size,raw,'bcn',(3,'DXT5'));b=independent(raw,16,16)
delta=[abs(x-y) for x,y in zip(a.tobytes(),b.tobytes())]
assert max(delta)<=1 and a.getchannel('A').getextrema()==(255,255)
pins={'python':platform.python_version(),'pillow':PIL.__version__,'texture2ddecoder':importlib.metadata.version('texture2ddecoder'),'modules':{}}
for m in [PIL._imaging,PIL.DdsImagePlugin,PIL.Image,texture2ddecoder]:
 p=Path(m.__file__);pins['modules'][str(p)]={'sha256':H(p.read_bytes()),'bytes':p.stat().st_size}
for p in Path(texture2ddecoder.__file__).parent.glob('*.pyd'):pins['modules'][str(p)]={'sha256':H(p.read_bytes()),'bytes':p.stat().st_size}
out={'pins':pins,'codec':'Pillow DDS pixel_format=DXT5; strip verified 128-byte DDS header; no additional encoder options','resampling':'If square candidate exceeds 256, full-canvas Pillow LANCZOS resize to 256x256; no crop or creative change; reject nonsquare or undersized input unless separately planned','test_fixtures':fixtures,'gradient_independent_max_decoder_difference':max(delta),'gradient_encoded_sha256':H(raw),'determinism':raw==encode(im),'alpha':'Opaque fixed for this source profile','limitations':'BC3 is lossy. Independent decoder interpolation can differ by one channel level; native protection comparisons use the same pinned Pillow decoder and exact protected block bytes. Test does not grant visual approval or runtime proof.'}
(O/'codec_probe.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2))

