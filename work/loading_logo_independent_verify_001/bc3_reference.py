"""Pure Python BC3 decoder: little-endian RGB565; always four color entries.
Alpha uses independent endpoint comparison. Integer interpolation rounds down;
comparison with Pillow permits one unit RGB/alpha rounding, never layout changes.
"""
import struct

def decode_bc3(data,width=256,height=256):
 if width%4 or height%4 or len(data)!=width*height:raise ValueError('BC3 dimensions/length')
 out=bytearray(width*height*4)
 for n in range(len(data)//16):
  b=data[n*16:n*16+16];a0,a1=b[:2];ai=int.from_bytes(b[2:8],'little');c0,c1,ci=struct.unpack_from('<HHI',b,8)
  def rgb(c):
   r=c>>11;g=(c>>5)&63;v=c&31
   return ((r<<3)|(r>>2),(g<<2)|(g>>4),(v<<3)|(v>>2))
  p,q=rgb(c0),rgb(c1)
  colors=[p,q,tuple((2*x+y)//3 for x,y in zip(p,q)),tuple((x+2*y)//3 for x,y in zip(p,q))]
  alphas=[a0,a1]+([( (7-i)*a0+i*a1)//7 for i in range(1,7)] if a0>a1 else [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255])
  bx=(n%(width//4))*4;by=(n//(width//4))*4
  for k in range(16):
   i=((by+k//4)*width+bx+k%4)*4;out[i:i+4]=bytes((*colors[(ci>>(k*2))&3],alphas[(ai>>(k*3))&7]))
 return bytes(out)

def endpoint_patterns(data,indices):
 counts={'blocks':0,'less':0,'equal':0,'greater':0,'less_using_interpolated':0,'equal_using_index3':0};examples=[]
 for n in indices:
  c0,c1,i=struct.unpack_from('<HHI',data,n*16+8);counts['blocks']+=1;kind='less' if c0<c1 else 'equal' if c0==c1 else 'greater';counts[kind]+=1
  used={(i>>(k*2))&3 for k in range(16)}
  bad=(c0<c1 and bool(used&{2,3})) or (c0==c1 and 3 in used and c0!=0)
  counts['less_using_interpolated']+=c0<c1 and bool(used&{2,3});counts['equal_using_index3']+=c0==c1 and 3 in used
  if bad:examples.append(n)
 counts['second_decoder_nonconforming_pattern_indices']=examples
 return counts
