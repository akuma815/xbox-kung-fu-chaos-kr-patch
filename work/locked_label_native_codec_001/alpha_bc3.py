"""Isolated straight-RGBA BC3 encoder. No CLI or asset writes. V1 development only."""
import hashlib, struct
import numpy as np
from PIL import Image
from color_fit import encode_block as color_block
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
W,HGT=128,32
EDITABLE=frozenset(y*32+x for y in range(1,7) for x in range(3,29))
SOURCE_SHA='294cc4ad60b8fbf56cfd1021f069306da5d107a50901a27d439a7a68108da340'

def require(ok,msg):
 if not ok:raise ValueError(msg)

def alpha_palette(a,b):
 return [a,b]+([((7-i)*a+i*b)//7 for i in range(1,7)] if a>b else [((5-i)*a+i*b)//5 for i in range(1,5)]+[0,255])
# Every ordered endpoint pair, deterministic lexicographic tie breaking.
PAIRS=np.indices((256,256)).reshape(2,-1).T
AP=np.array([alpha_palette(int(a),int(b)) for a,b in PAIRS],dtype=np.int32)

def encode_alpha(values):
 v=np.asarray(values)
 require(v.shape==(16,) and np.issubdtype(v.dtype,np.integer) and np.all((v>=0)&(v<=255)),'16 alpha bytes required')
 unique,counts=np.unique(v,return_counts=True);cost=np.zeros(65536,dtype=np.int64)
 for a,n in zip(unique,counts):
  errors=((AP-int(a))**2).min(axis=1)
  # Preserve true transparent and opaque texels exactly, not approximately.
  if a in (0,255):cost+=np.where(errors==0,0,10**12)
  cost+=errors*int(n)
 k=int(cost.argmin());a,b=map(int,PAIRS[k]);ix=((v[:,None]-AP[k])**2).argmin(axis=1)
 return bytes([a,b])+sum(int(x)<<(3*j) for j,x in enumerate(ix)).to_bytes(6,'little')

def encode_block(p):
 p=np.asarray(p)
 require(p.shape==(16,4) and np.issubdtype(p.dtype,np.integer) and np.all((p>=0)&(p<=255)),'16 RGBA byte texels required')
 rgb=p[:,:3].astype(np.int64).copy();alpha=p[:,3].astype(np.int64)
 # Hidden RGB is not visible color evidence; ignore it in fit. No RGB dilation/repaint.
 visible=alpha>0
 if not visible.any():rgb[:]=0
 else:rgb[~visible]=np.floor(rgb[visible].mean(axis=0)+.5).astype(np.int64)
 return encode_alpha(alpha)+color_block(rgb,weights=alpha*alpha)[8:]

def encode_image(image,*,alpha_mode='straight',format='BC3'):
 require(alpha_mode=='straight','Only explicit straight alpha is accepted; premultiplied input rejected')
 require(format=='BC3','Only BC3 supported')
 require(image.mode=='RGBA' and image.width>0 and image.height>0 and image.width%4==0 and image.height%4==0,'RGBA positive block-aligned dimensions required')
 a=np.array(image,dtype=np.int64)
 return b''.join(encode_block(a[y:y+4,x:x+4].reshape(16,4)) for y in range(0,image.height,4) for x in range(0,image.width,4))

def source_pixels(payload):
 require(len(payload)==4096 and H(payload)==SOURCE_SHA,'Unexpected source payload size/hash')
 # Pillow matches source PNG exactly; independent floor reference may differ by 1.
 return Image.frombytes('RGBA',(128,32),payload,'bcn',(3,'DXT5'))

def prepare_payload(image,source,*,alpha_mode='straight',format='BC3'):
 require(alpha_mode=='straight' and format=='BC3','Unsupported alpha interpretation or format')
 require(image.mode=='RGBA' and image.size==(128,32),'Native RGBA canvas must be exactly 128x32')
 before=source_pixels(source);old=np.array(before);new=np.array(image)
 out=bytearray(source);writes=[]
 for n in range(256):
  x=n%32*4;y=n//32*4;a=old[y:y+4,x:x+4];b=new[y:y+4,x:x+4]
  if np.array_equal(a,b):continue
  require(n in EDITABLE,'Protected RGBA change')
  encoded=encode_block(b.reshape(16,4));prior=source[n*16:n*16+16]
  if encoded!=prior:
   out[n*16:n*16+16]=encoded
   writes.append({'block':n,'offset':n*16,'before_hex':prior.hex(),'after_hex':encoded.hex()})
 result=bytes(out);verify_payload(source,result,writes)
 return result,writes

def verify_payload(source,result,writes):
 source_pixels(source);require(len(result)==4096,'Payload size changed')
 expected=bytearray(source);seen=set()
 for w in writes:
  n=w['block'];require(n in EDITABLE and n not in seen and w['offset']==n*16,'Protected/overlapping/invalid write');seen.add(n)
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex'])
  require(len(a)==len(b)==16 and a==source[n*16:n*16+16] and a!=b,'Stale or empty write')
  expected[n*16:n*16+16]=b
 require(result==bytes(expected),'Unexplained final bytes')
 old=decode_bc3(source,128,32);new=decode_bc3(result,128,32)
 for y in range(32):
  for x in range(128):
   if y//4*32+x//4 not in EDITABLE:
    k=(y*128+x)*4;require(old[k:k+4]==new[k:k+4],'Protected decoded change')
 return True

def locate_native(txd):
 """Name/structure-based lookup; works after earlier textures grow. No absolute offsets."""
 def chunks(a,z):
  out=[]
  while a<z:
   require(a+12<=z,'Truncated chunk');t,n,v=struct.unpack_from('<III',txd,a)
   require(a+12+n<=z,'Chunk length');out.append((t,a+12,a+12+n));a+=12+n
  require(a==z,'Chunk end');return out
 roots=chunks(0,len(txd));require(len(roots)==1 and roots[0][0]==22,'TXD root')
 cs=chunks(roots[0][1],roots[0][2]);require(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'Dictionary struct')
 count=struct.unpack_from('<H',txd,cs[0][1])[0];found=[];natives=0
 for t,a,z in cs[1:]:
  if t!=21:continue
  natives+=1;inner=chunks(a,z);require(inner[0][0]==1,'Native struct')
  _,s,e=inner[0];require(e-s>=92,'Native header')
  name=txd[s+8:s+40].split(b'\0')[0]
  if name==b'fe_locked':found.append((s,e))
 require(natives==count and len(found)==1,'Texture count/name uniqueness')
 s,e=found[0]
 require(struct.unpack_from('<I',txd,s)[0]==5,'Platform')
 require(struct.unpack_from('<IHHHHBBBBI',txd,s+72)==(1280,1,0,128,32,32,1,4,15,4096) and e-s==4188,'Native format')
 source_pixels(txd[s+92:e])
 return s+92,e

def splice_txd(txd,payload,writes):
 a,z=locate_native(txd);verify_payload(txd[a:z],payload,writes)
 out=txd[:a]+payload+txd[z:]
 require(len(out)==len(txd) and out[:a]==txd[:a] and out[z:]==txd[z:],'Container invariant')
 return out

def resize_native(image,*,alpha_mode='straight'):
 """Technical RGBA resize only, full 4:1 canvas. Filter premultiplied float channels,
 then unpremultiply once; output remains straight RGBA. No tint/multiplier applied."""
 require(image.mode=='RGBA' and image.width>0 and image.height>0 and image.width==4*image.height and alpha_mode=='straight','Straight RGBA 4:1 canvas required')
 if image.size==(128,32):return image.copy()
 a=np.array(image,dtype=np.float64);alpha=a[:,:,3]/255.;premul=a[:,:,:3]*alpha[:,:,None]
 planes=[premul[:,:,i] for i in range(3)]+[a[:,:,3]]
 r=np.stack([np.asarray(Image.fromarray(p.astype(np.float32)).resize((128,32),Image.Resampling.LANCZOS)) for p in planes],axis=2).astype(np.float64)
 al=np.clip(r[:,:,3],0,255);rgb=np.zeros_like(r[:,:,:3]);np.divide(r[:,:,:3]*255,al[:,:,None],out=rgb,where=al[:,:,None]>1e-8)
 return Image.fromarray(np.floor(np.clip(np.dstack([rgb,al]),0,255)+.5).astype(np.uint8),'RGBA')
