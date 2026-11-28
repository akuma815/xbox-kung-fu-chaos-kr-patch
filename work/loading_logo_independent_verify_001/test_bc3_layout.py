"""Handcrafted BC3 decoder-layout tests, independent of producer encoder."""
import struct,json
from pathlib import Path
from PIL import Image
import texture2ddecoder
from bc3_reference import decode_bc3

def block(c0,c1,indices,a0=255,a1=255,alphas=None):
 alphas=alphas or [0]*16
 return bytes([a0,a1])+sum(v<<(3*k) for k,v in enumerate(alphas)).to_bytes(6,'little')+struct.pack('<HHI',c0,c1,sum(v<<(2*k) for k,v in enumerate(indices)))
def check(name,b,size,expected):
 p=Image.frombytes('RGBA',size,b,'bcn',(3,'DXT5')).tobytes()
 t=Image.frombytes('RGBA',size,texture2ddecoder.decode_bc3(b,*size),'raw','BGRA').tobytes()
 assert p==bytes(expected),name+' Pillow mismatch'
 assert decode_bc3(b,*size)==bytes(expected),name+' independent reference mismatch'
 second_matches=t==bytes(expected)
 return dict(name=name,pillow_matches=True,second_decoder_matches=second_matches,second_decoder_first_row=list(t[:16]),expected_first_row=expected[:16],bytes=len(b),pixels=size[0]*size[1])
out=[]
# BC3 color is always four-color, including c0<c1 and equal endpoints.
for c0,c1,palette in [(0,65535,[(0,0,0),(255,255,255),(85,85,85),(170,170,170)]),(65535,0,[(255,255,255),(0,0,0),(170,170,170),(85,85,85)]),(63488,63488,[(255,0,0)]*4)]:
 idx=[0,1,2,3]*4;expected=[v for i in idx for v in (*palette[i],255)]
 out.append(check('four-color endpoints '+str((c0,c1)),block(c0,c1,idx),(4,4),expected))
# Isolate each of sixteen row-major 2-bit index slots and RGB565 channel packing.
for k in range(16):
 idx=[1]*16;idx[k]=0;expected=[v for i in idx for v in ((255,0,0,255) if i==0 else (0,0,255,255))]
 out.append(check('color index slot '+str(k),block(0xf800,0x001f,idx),(4,4),expected))
# Alpha 6-entry mode includes explicit zero/255; 8-entry mode uses both endpoints.
for a0,a1,idx,values in [(0,255,[0,1,2,3,4,5,6,7]*2,[0,255,51,102,153,204,0,255]),(255,255,[0,1,2,3,4,5,7,0]*2,[255]*8)]:
 expected=[v for a in idx for v in (0,255,0,values[a])]
 out.append(check('alpha endpoints '+str((a0,a1)),block(0x07e0,0x07e0,[0]*16,a0,a1,idx),(4,4),expected))
# Four differently colored blocks test block order across both axes.
colors=[(255,0,0),(0,255,0),(0,0,255),(255,255,255)];words=[0xf800,0x07e0,0x001f,0xffff]
b=b''.join(block(v,v,[0]*16) for v in words)
expected=[v for y in range(8) for x in range(8) for v in (*colors[(y//4)*2+x//4],255)]
out.append(check('2x2 row-major blocks',b,(8,8),expected))
print(json.dumps(dict(status='Pillow passed; inspect second-decoder mismatches',tests=out,scope='Known synthetic decoder/layout facts; not a lossy encoder quality proof.'),indent=2))

