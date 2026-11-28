"""Opaque BC3 v1: standard RGB565 four-color palette, deterministic least-squares fit.
Format: https://learn.microsoft.com/en-us/windows/win32/direct3d9/textures-with-alpha-channels
BC3 ALWAYS uses four color entries irrespective of endpoint ordering. No art operations.
"""
import struct
import numpy as np
WEIGHTS=np.array([[1.,0.],[0.,1.],[2/3,1/3],[1/3,2/3]])
def quant(rgb):
 v=np.clip(np.floor(np.asarray(rgb)*np.array([31,63,31])/255.+.5),0,[31,63,31]).astype(np.int32)
 return int((v[0]<<11)|(v[1]<<5)|v[2])
def unquant(q):
 r=q>>11;g=(q>>5)&63;b=q&31
 return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2)],dtype=np.int32)
def palette(a,b):
 c=unquant(a);d=unquant(b)
 return np.array([c,d,(2*c+d)//3,(c+2*d)//3],dtype=np.int32)
def fit(p,a,b):
 if a<b:a,b=b,a
 pal=palette(a,b);dist=((p[:,None,:]-pal[None,:,:])**2).sum(axis=2);ix=dist.argmin(axis=1)
 return int(dist[np.arange(16),ix].sum()),a,b,ix
def encode_block(p,seed=None):
 p=np.asarray(p,dtype=np.int32)
 if p.shape!=(16,3) or np.any(p<0) or np.any(p>255):raise ValueError('Expected sixteen RGB bytes')
 seeds=[(quant(p.min(axis=0)),quant(p.max(axis=0)))]
 ds=((p[:,None,:]-p[None,:,:])**2).sum(axis=2);a,b=np.unravel_index(ds.argmax(),ds.shape);seeds.append((quant(p[a]),quant(p[b])))
 if seed is not None:seeds.append(tuple(struct.unpack('<HH',seed[8:12])))
 best=None
 for a,b in seeds:
  seen=set()
  for repeat in range(8):
   if (a,b) in seen:break
   seen.add((a,b));cur=fit(p,a,b)
   if best is None or (cur[0],cur[1],cur[2])<(best[0],best[1],best[2]):best=cur
   w=WEIGHTS[cur[3]];aa=float((w[:,0]**2).sum());bb=float((w[:,1]**2).sum());ab=float((w[:,0]*w[:,1]).sum());det=aa*bb-ab*ab
   if det<1e-10:break
   ax=(p*w[:,0,None]).sum(axis=0);bx=(p*w[:,1,None]).sum(axis=0)
   a=quant((bb*ax-ab*bx)/det);b=quant((aa*bx-ab*ax)/det)
 # One quantized coordinate neighborhood pass, fixed order and deterministic tie handling.
 for _ in range(2):
  initial=best
  for endpoint in (1,2):
   q=best[endpoint]
   for shift,maximum in [(11,31),(5,63),(0,31)]:
    component=(q>>shift)&maximum
    for step in (-1,1):
     if not 0<=component+step<=maximum:continue
     nq=q+step*(1<<shift);cur=fit(p,nq if endpoint==1 else best[1],nq if endpoint==2 else best[2])
     if (cur[0],cur[1],cur[2])<(best[0],best[1],best[2]):best=cur
  if best is initial:break
 bits=sum(int(k)<<(2*j) for j,k in enumerate(best[3]))
 return bytes([255,255,0,0,0,0,0,0])+struct.pack('<HHI',best[1],best[2],bits)
def encode_image(image,seed_payload=None):
 if image.mode!='RGBA' or image.width%4 or image.height%4 or image.getchannel('A').getextrema()!=(255,255):raise ValueError('Opaque RGBA, dimensions divisible by4 required')
 a=np.array(image,dtype=np.int32)[:,:,:3];out=bytearray()
 for y in range(0,image.height,4):
  for x in range(0,image.width,4):
   n=(y//4)*(image.width//4)+x//4;seed=seed_payload[n*16:(n+1)*16] if seed_payload else None
   out.extend(encode_block(a[y:y+4,x:x+4].reshape(16,3),seed))
 return bytes(out)

