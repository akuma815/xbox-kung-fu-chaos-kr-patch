import struct,hashlib,json,pathlib
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,m):
 if not v:raise ValueError(m)

def u(b,p):return struct.unpack_from('<I',b,p)[0]

def disjoint(r):
 r=sorted(r);ck(all(a[1]<=b[0] for a,b in zip(r,r[1:])),'sector or interval ownership collision')

def filesystem(path):
 entries={};allocated=[(32,33,'volume')];visited=set()
 with path.open('rb')as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','volume signature')
  def directory(prefix,sector,size):
   ck((sector,size)not in visited,'directory reuse');visited.add((sector,size));ck(size and sector*2048+size<=path.stat().st_size,'directory bounds')
   allocated.append((sector,sector+(size+2047)//2048,prefix+'/'));f.seek(sector*2048);data=f.read(size);nodes=set();intervals=[]
   def node(p):
    ck(p not in nodes and p+14<=size,'directory node');nodes.add(p)
    left,right,start,n,attr,nlen=struct.unpack_from('<HHIIBB',data,p);ck(nlen and p+14+nlen<=size,'name bounds')
    name=data[p+14:p+14+nlen].decode('ascii');ck(not any(c in name for c in '/\\\0:')and name not in ('.','..'),'name')
    key=prefix+'/'+name if prefix else name;ck(key.casefold()not in entries,'duplicate');ck(start*2048+n<=path.stat().st_size,'file bounds')
    entries[key.casefold()]={'path':key,'sector':start,'size':n,'attr':attr,'entry':sector*2048+p,'left':left,'right':right}
    intervals.append((p,p+14+nlen,key))
    if attr&16:
     if n:directory(key,start,n)
    elif n:allocated.append((start,start+(n+2047)//2048,key))
    if left:node(left*4)
    if right:node(right*4)
   node(0);disjoint(intervals)
  directory('',u(v,20),u(v,24))
 disjoint(allocated);return entries,allocated

def chunks(b,a,z):
 while a<z:
  req(a+12<=z,'short chunk');t,n,v=struct.unpack_from('<III',b,a);req(a+12+n<=z,'chunk overflow')
  yield t,a+12,a+12+n
  a+=12+n
 req(a==z,'chunk tail')

def member(b):
 req(b[:4]==b'JAM1' and len(b)>=556,'JAM header');start,size=struct.unpack_from('<II',b,4)
 req(start%2048==0 and start>=556 and start+size==len(b),'JAM extent');count=struct.unpack_from('<I',b,544)[0];end=556+28*count;req(end<=start,'JAM table');found=[];ranges=[];names=set()
 for i in range(count):
  o=556+28*i;v=struct.unpack_from('<7I',b,o);ns=o+v[1];req(end<=ns<start,'JAM name');ne=b.find(b'\0',ns,start);req(ne>=0,'name terminator');name=b[ns:ne];req(name not in names,'duplicate name');names.add(name)
  a=v[2]*2048;z=a+v[3];req(start<=a<=z<=len(b),'member bounds');ranges.append((a,z))
  if name==b'global_en.txd':found.append((a,z))
 ranges.sort();req(all(ranges[i][1]<=ranges[i+1][0] for i in range(len(ranges)-1)),'overlap');req(len(found)==1,'unique dictionary');return found[0]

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

req=ck
