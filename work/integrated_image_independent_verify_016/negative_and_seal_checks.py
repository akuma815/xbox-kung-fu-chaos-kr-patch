import sys,mmap,struct
sys.dont_write_bytecode=True
import verify as v
class Overlay:
 def __init__(self,m,o,b,length=None):self.m,self.o,self.b,self.length=m,o,b,len(m) if length is None else length
 def __len__(self):return self.length
 def __getitem__(self,k):
  a,z,step=k.indices(len(self));v.ck(step==1,'step');raw=bytearray(self.m[a:z]);l=max(a,self.o);e=min(z,self.o+len(self.b))
  if l<e:raw[l-a:e-a]=self.b[l-self.o:e-self.o]
  return bytes(raw)
def main():
 v.freeze('work/integrated_development_image_016/PACKAGE_FREEZE.json','b3c0ec40d9473da8ce021ca8341962f9264410e09261094292ef7ff8ed41654c')
 result={};identity=v.j(v.W/'completed_identity.json');v.pin(identity['path'],identity['sha256'])
 with (v.R/identity['path']).open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  tree,_=v.fs(m)
  cases={'signature':Overlay(m,65536,b'X'),'extent_out_of_bounds':Overlay(m,v.NODE+4,struct.pack('<I',2**32-1)),'extent_overlap':Overlay(m,v.NODE+4,struct.pack('<I',tree['default.xbe']['sector'])),'directory_cycle':Overlay(m,v.NODE,struct.pack('<H',(v.NODE-(v.NODE//2048)*2048)//4)),'truncated_video_extent':Overlay(m,0,b'',v.BS+4261024)}
  for name,x in cases.items():
   try:v.fs(x)
   except (ValueError,UnicodeError,struct.error) as e:result[name]=str(e)
   else:raise ValueError('negative accepted '+name)
 for p,h in v.pins.items():v.ck(v.fh(p)==h,'seal drift')
 v.put('negative_checks.json',result);v.put('producer_seal_checked.json',v.pins)
 print('NEGATIVES_AND_PRODUCER_SEAL_PASS',flush=True)
if __name__=='__main__':main()
