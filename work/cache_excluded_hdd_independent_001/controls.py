import importlib.util,pathlib,json,struct
O=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\cache_excluded_hdd_independent_001')
spec=importlib.util.spec_from_file_location('review',O/'verify_final.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
d=v.Disk(v.SOURCE);c=v.Cache(d);plan,ev,tc=v.plan_for(d,c);results={}
def reject(name,fn):
 try:fn()
 except (ValueError,KeyError) as e:results[name]={'rejected':True,'reason':str(e)}
 else:raise AssertionError('accepted negative control '+name)
v.validate_plan(d,plan);results['valid_exact_plan']={'accepted':True}
def change(index,**fields):
 z=list(plan);r=list(z[index]);keys={'p':0,'old':1,'new':2,'virtual':3,'reason':4}
 for k,x in fields.items():r[keys[k]]=x
 z[index]=tuple(r);return z
reject('stale_old_bytes',lambda:v.validate_plan(d,change(0,old=b'\0'*len(plan[0][1]))))
reject('overlap',lambda:v.validate_plan(d,plan+[plan[0]]))
reject('incorrect_tombstone_or_FAT_mask',lambda:v.validate_plan(d,change(0,new=b'\xff'*len(plan[0][2]))))
reject('missing_expected_write',lambda:v.validate_plan(d,plan[1:]))
wrong_v=c.named['build.id']['offset'];wrong=(d.mapping(wrong_v,True),d.read(wrong_v,1),b'\xe5',wrong_v,'delete build.id')
reject('protected_entry_wrong_target',lambda:v.validate_plan(d,plan[1:]+[wrong]))
reject('wrong_partition_or_coordinate',lambda:v.validate_plan(d,change(0,virtual=plan[0][3]+0x2ee00000)))
class Overlay(v.Disk):
 def __init__(self,patch):self.patch=patch;super().__init__(v.SOURCE)
 def raw(self,p,n):
  b=bytearray(super().raw(p,n))
  for k,x in self.patch.items():
   if p<=k<p+n:b[k-p]=x
  return bytes(b)
reject('header_incompatible_flag',lambda:Overlay({79:1}))
reject('header_snapshot_count',lambda:Overlay({63:1}))
p=plan[0][0];cl=p//65536;rp=d.rt[cl//32768]+2*(cl%32768)
reject('shared_refcount',lambda:Overlay({rp:0,rp+1:2}).mapping(plan[0][3],True))
# Duplicate one actual target mapping into a currently unallocated L2 slot in memory only.
guest=plan[0][3]//65536;lt=d.l1[guest//8192]&((1<<56)-512);tab=d.tables[lt];empty=next(i for i,x in enumerate(tab) if x==0);value=tab[guest%8192]
patch={lt+empty*8+i:x for i,x in enumerate(struct.pack('>Q',value))}
reject('duplicate_guest_alias',lambda:Overlay(patch).mapping(plan[0][3],True))
reject('source_identity',lambda:v.require('0'*64==v.EXPECTED,'source identity'))
# Same full-complement predicate as final verification, controlled immutable block.
a=d.raw(0,65536);b=bytearray(a);b[104]^=1
reject('protected_header_complement_byte',lambda:v.require(bytes(b)==a,'unexplained physical difference'))
# Verify all original target identities and contrast named ISO008 resources independently.
iso=v.R/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso';iso_before=v.identity(iso)
v.require(iso_before['sha256']=='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56','exact ISO008')
found={}
with iso.open('rb') as f:
 f.seek(65536);h=f.read(2048);v.require(h[:20]==h[-20:]==b'MICROSOFT*XBOX*MEDIA','ISO volume');sector,length=struct.unpack_from('<II',h,20);v.require(0<length<=1048576,'root size');f.seek(sector*2048);root=f.read(length);todo=[0];seen=set()
 while todo:
  k=todo.pop();v.require(k not in seen and k+14<=length,'root bounds/cycle');seen.add(k);left,right,start,n,attr,nl=struct.unpack_from('<HHIIBB',root,k);v.require(k+14+nl<=length,'name bounds');name=root[k+14:k+14+nl].decode('ascii').lower()
  if left:todo.append(left*4)
  if right:todo.append(right*4)
  if name in v.TARGETS:
   v.require(not attr&16 and 0<n<134217728 and start*2048+n<=iso_before['bytes'],'file bounds');f.seek(start*2048);b=f.read(n);v.require(len(b)==n,'short ISO');found[name]=dict(bytes=n,sha256=v.sha(b),differs_original=v.sha(b)!=ev[name]['sha256'])
v.require(found.keys()==v.TARGETS and all(x['differs_original'] for x in found.values()),'stale targets contrast')
d.f.close();out=dict(negative_controls=results,iso_before=iso_before,iso_targets=found,iso_after=v.identity(iso),source_after=v.identity(v.SOURCE));v.require(out['iso_after']==iso_before,'ISO changed');v.require(out['source_after']['sha256']==v.EXPECTED,'source changed')
with (O/'controls_and_iso.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
print(json.dumps(out,indent=2))
