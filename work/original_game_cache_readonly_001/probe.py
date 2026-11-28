import pathlib,struct,hashlib,json,os
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/original_game_cache_readonly_001'; D=pathlib.Path(r'H:\xemu-win-release\xbox_hdd.qcow2')
def ck(t,m):
 if not t: raise ValueError(m)
def identity():
 s=D.stat();h=hashlib.sha256()
 with D.open('rb') as f:
  while b:=f.read(8*1024*1024):h.update(b)
 e=D.stat();ck((s.st_size,s.st_mtime_ns)==(e.st_size,e.st_mtime_ns),'disk changed during hash')
 return dict(size=s.st_size,mtime_ns=s.st_mtime_ns,sha256=h.hexdigest())
class QC:
 def __init__(self):
  self.f=D.open('rb');self.size=D.stat().st_size;h=self.phys(0,104)
  magic,ver,back,backlen,bits,vsize,crypt,l1n,l1off=struct.unpack_from('>IIQIIQIIQ',h)
  ck(magic==0x514649fb and ver in (2,3),'QCOW2 magic/version');ck(not back and not backlen and not crypt,'backing/encryption unsupported')
  ck(9<=bits<=21,'cluster size');self.C=1<<bits;self.vsize=vsize;self.l1n=l1n;self.l1off=l1off;self.l2n=self.C//8;self.cache={}
  incompatible=struct.unpack_from('>Q',h,72)[0] if ver==3 else 0
  ck(incompatible==0,'QCOW2 incompatible/dirty/corrupt/extended feature flags unsupported')
  self.header=dict(version=ver,cluster_bits=bits,cluster_size=self.C,virtual_size=vsize,l1_size=l1n,l1_offset=l1off,incompatible_flags=incompatible,backing_file=False,encryption=False)
 def phys(self,o,n):
  ck(0<=o<=o+n<=self.size,'physical bounds');self.f.seek(o);b=self.f.read(n);ck(len(b)==n,'short physical read');return b
 def read(self,o,n):
  ck(0<=o<=o+n<=self.vsize,'virtual bounds');out=bytearray()
  while n:
   c=o//self.C;li=c//self.l2n;lj=c%self.l2n;ck(li<self.l1n,'L1 index');l1=struct.unpack('>Q',self.phys(self.l1off+8*li,8))[0];off=l1&0x00fffffffffffe00
   k=min(n,self.C-o%self.C)
   if off==0:b=bytes(k)
   else:
    ck(off%self.C==0,'L2 alignment')
    if off not in self.cache:self.cache[off]=self.phys(off,self.C)
    e=struct.unpack_from('>Q',self.cache[off],lj*8)[0];ck(not(e&(1<<62)),'compressed cluster unsupported');p=e&0x00fffffffffffe00
    if e&1 or p==0:b=bytes(k)
    else:ck(p%self.C==0,'data alignment');b=self.phys(p+o%self.C,k)
   out+=b;o+=k;n-=k
  return bytes(out)
if __name__=='__main__':
 before=identity();ck(before['sha256']=='e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd','original baseline differs');q=QC()
 out=dict(before=before,qcow=q.header,partitions=[])
 for start in (0x80000,0x2ee80000,0x5dc80000):
  b=q.read(start,4096);out['partitions'].append(dict(offset=start,length=0x2ee00000,header_first16_hex=b[:16].hex(),magic=b[:4].decode('ascii','replace'),fields=list(struct.unpack_from('<III',b,4))))
 q.f.close();out['after']=identity();ck(out['before']==out['after'],'original changed')
 (O/'metadata.json').write_text(json.dumps(out,indent=2),'utf8');print(json.dumps(out,indent=2))
