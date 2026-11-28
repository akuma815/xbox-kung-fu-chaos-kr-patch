"""No image writes. Valid graph acceptance and corrupt graph/parser controls."""
import build_v2 as b
import copy, json, mmap, struct, pathlib
p,assets,parser,report,retired=b.inputs()
passed=[]
def reject(n,fn):
 try:fn()
 except (ValueError,KeyError,struct.error,UnicodeError,RecursionError,FileNotFoundError):passed.append(n);return
 raise ValueError('negative accepted: '+n)
b.guard(p,assets)
for label,change in [
 ('duplicate_writer',lambda q:q['writes'].append(q['writes'][-1])),
 ('overlap_writer',lambda q:q['writes'][1].update(offset=q['writes'][0]['offset'])),
 ('protected_old_video',lambda q:q['writes'].append(dict(offset=3472615424,before_hex='00',after_hex='01'))),
 ('bad_video_reference',lambda q:next(w for w in q['writes'] if w['offset']==b.NODE+4).update(after_hex='00'*8)),
 ('append_gap',lambda q:q['appends'][0].update(offset=b.SS+1)),
 ('truncated_EOF',lambda q:q.update(output_size=q['output_size']-1))]:
 q=copy.deepcopy(p);change(q);reject(label,lambda q=q:b.guard(q,assets,p))
a=dict(assets);a[b.V]=a[b.V][:-1];reject('payload_hash_size_mismatch',lambda:b.guard(p,a,p))
a=dict(assets);a['nc_intro sector padding']=b'X'*len(a['nc_intro sector padding']);reject('nonzero_padding',lambda:b.guard(p,a,p))
reject('source_preimage',lambda:b.transform(b'XX',0,[(0,b'YY',b'ZZ')]))
class Overlay:
 def __init__(self,v,o,data):self.v,self.o,self.data=v,o,data
 def __len__(self):return len(self.v)
 def __getitem__(self,key):
  a,z,step=key.indices(len(self));r=bytearray(self.v[a:z]);l=max(a,self.o);e=min(z,self.o+len(self.data))
  if l<e:r[l-a:e-a]=self.data[l-self.o:e-self.o]
  return bytes(r)
source=b.R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
with source.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s:
 v=b.Virtual(s,p,assets);tree,ext=parser(v);b.ck(tree==report['trees']['final015'],'positive virtual parser')
 for n,off,data in [('bad_signature',65536,b'X'),('out_of_bounds_extent',b.NODE+4,struct.pack('<I',0xffffffff)),('overlapping_extent',b.NODE+4,struct.pack('<I',tree['default.xbe']['sector'])),('directory_cycle',b.NODE,struct.pack('<H',(b.NODE-tree['video']['sector']*2048)//4))]:
  reject(n,lambda off=off,data=data:parser(Overlay(v,off,data)))
from unittest.mock import patch
reject('unknown_missing_path',lambda:b.historical_pin(b.W/'unlisted_missing_dependency.bin','0'*64))
reject('wrong_historical015_hash',lambda:b.historical_pin(b.PREVIOUS015,'0'*64))
with patch.object(pathlib.Path,'exists',return_value=True),patch.object(b,'fh',return_value='0'*64):
 reject('existing015_mismatch',lambda:b.historical_pin(b.PREVIOUS015,b.TH))
 reject('existing016_mismatch',lambda:b.pin(b.BASE016,b.BASE016_HASH))
result=dict(status='PASS' ,controls=passed,positive='frozen source graph guard and actual virtual XDVDFS parser accepted',image_writes=False)
with (b.W/'negative_tests_v2.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
print(result)
