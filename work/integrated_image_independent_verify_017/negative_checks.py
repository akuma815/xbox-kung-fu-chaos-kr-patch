import sys,ast,mmap,struct,pathlib
sys.dont_write_bytecode=True
import verify as v
class Overlay:
 def __init__(self,m,o,b,length=None):self.m,self.o,self.b,self.length=m,o,b,len(m) if length is None else length
 def __len__(self):return self.length
 def __getitem__(self,k):
  a,z,step=k.indices(len(self));v.ck(step==1,'step');raw=bytearray(self.m[a:z]);l=max(a,self.o);e=min(z,self.o+len(self.b))
  if l<e:raw[l-a:e-a]=self.b[l-self.o:e-self.o]
  return bytes(raw)

def policy_controls():
 # Execute only the producer's narrow historical-pin gate in an isolated fake filesystem.
 code=(v.R/'work/integrated_development_image_017/build_v2.py').read_text();tree=ast.parse(code)
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='historical_pin')
 class P:
  def __init__(self,name,exists=False):self.name,self.present=name,exists
  def resolve(self):return self
  def exists(self):return self.present
  def __eq__(self,other):return isinstance(other,P) and self.name==other.name
  def __str__(self):return self.name
 previous=P('exact015');events=[]
 def pin(p,h):
  events.append((str(p),h))
  if not p.exists():raise FileNotFoundError(str(p))
  v.ck(h==v.BH,'hash mismatch')
 ns={'safe':lambda p:p,'PREVIOUS015':previous,'TH':v.BH,'ck':v.ck,'pin':pin}
 exec(compile(ast.Module(body=[node],type_ignores=[]),'<isolated historical015 policy>','exec'),ns)
 fn=ns['historical_pin'];v.ck(fn(previous,v.BH)['status']=='UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN' and not events,'exact absent015 accepted without read')
 cases=[('wrong015hash',previous,'0'*64),('other_missing',P('other'),v.BH),('near015name',P('exact015.copy'),v.BH),('present015bad',P('exact015',True),'0'*64)]
 result={}
 for label,p,h in cases:
  try:fn(p,h)
  except (ValueError,FileNotFoundError) as e:result[label]=type(e).__name__+': '+str(e)
  else:raise ValueError('policy accepted '+label)
 v.ck(fn(P('exact015',True),v.BH) is None and events[-1]==('exact015',v.BH),'present015 must pin')
 result['valid_absent_exact015']='accepted exact path/hash only';result['valid_present_exact015']='strict pin invoked'
 return result

def main():
 result={'producer_policy':policy_controls()};identity=v.j(v.W/'completed_identity.json')
 with (v.R/identity['path']).open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  tree,_=v.fs(m);result['valid_parser']='423 entries, 400 files, 23 directories'
  cases={'signature':Overlay(m,65536,b'X'),'descriptor_tail_signature':Overlay(m,67564,b'X'),'root_directory_EOF':Overlay(m,65556,struct.pack('<I',2**32-1)),'zero_name_length':Overlay(m,v.NODE+13,b'\x00'),'extent_out_of_bounds':Overlay(m,v.NODE+4,struct.pack('<I',2**32-1)),'extent_overlap':Overlay(m,v.NODE+4,struct.pack('<I',tree['default.xbe']['sector'])),'directory_cycle':Overlay(m,v.NODE,struct.pack('<H',(v.NODE-(v.NODE//2048)*2048)//4)),'truncated_video_extent':Overlay(m,0,b'',v.BS+4281504),'node_name_overflow':Overlay(m,v.NODE+13,b'\xff')}
  for name,x in cases.items():
   try:v.fs(x)
   except (ValueError,UnicodeError,struct.error) as e:result[name]=str(e)
   else:raise ValueError('negative accepted '+name)
 v.put('negative_checks.json',result);print('NEGATIVE_CONTROLS_PASS',flush=True)
if __name__=='__main__':main()
