import sys,json,hashlib,struct,datetime
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
O=R/'work/runtime_cache_refresh_002'
sys.path.insert(0,str(R/'work/original_game_cache_readonly_001'))
import probe,inspect_cache
D=R/'work/local_runtime_iso008_002/hdd.runtime.qcow2'
probe.D=D
N={'global_en.group','loader_en.group','front_end_en.group'}
inspect_cache.NAMES=N
ck=probe.ck
H=lambda b:hashlib.sha256(b).hexdigest()
def readj(p):return json.loads((R/p).read_text('utf-8-sig'))
def stat(p):
 s=p.stat();return dict(size=s.st_size,mtime_ns=s.st_mtime_ns)
def save(n,v):
 with (O/n).open('x',encoding='utf8') as f:json.dump(v,f,indent=2)
closure=readj('work/local_runtime_iso008_002/closure.json');ck(closure['count']==0,'recorded closure')
prepared=readj('work/local_runtime_iso008_002/prepared_inputs.json')
ck(Path(prepared['runtime_copy']['path'])==D,'target binding')
ck(prepared['candidate']['sha256']==prepared['runtime_copy']['sha256']=='5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd','prepared copy equality')
old=readj('work/cache_excluded_hdd_independent_001/final.json');ck(old['status']=='PASS','clean baseline verified')
protected=readj('work/local_runtime_iso008_002/protected_after.json');ck(all(f['matches_before'] and f['stable_during_read'] for f in protected['files']),'runtime source preservation')
iso=R/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'
ib=stat(iso);before=probe.identity()
recorded=readj('work/local_runtime_iso008_002/runtime_hdd_after.json')
ck(all(before[k]==recorded[k] for k in before),'runtime artifact matches closure hash')
expected={'global_en.group':(3934208,'cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8'),'loader_en.group':(204800,'5aab5eae35c6bb34c8521b8ca6dafacd83bcd69d43623e4077161e0aaa6fed7f'),'front_end_en.group':(387072,'9557e551705ca50b95bf32be4adc5614a6ec22cd550926cc5012da970941a356')}
actual={}
with iso.open('rb') as f:
 f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS magic')
 sector,size=struct.unpack_from('<II',v,20);ck(0<size<=1024*1024 and sector*2048+size<=ib['size'],'root bounds');f.seek(sector*2048);b=f.read(size);seen=set();names=set()
 def node(p):
  ck(p not in seen and 0<=p<=len(b)-14,'directory cycle/bounds');seen.add(p)
  left,right,start,n,attr,nl=struct.unpack_from('<HHIIBB',b,p);ck(nl and p+14+nl<=len(b),'name bounds');name=b[p+14:p+14+nl].decode('ascii').lower();ck(name not in names,'duplicate name');names.add(name)
  if name in N:
   ck(not(attr&16) and start*2048+n<=ib['size'],'file bounds');f.seek(start*2048);data=f.read(n);ck(len(data)==n,'short read');ck((n,H(data))==expected[name],'exact008 file anchor')
   actual[name]=(data,dict(sector=start,offset=start*2048,size=n,sha256=H(data),directory_entry_offset=sector*2048+p))
  if left:node(left*4)
  if right:node(right*4)
 node(0)
ck(set(actual)==N,'all three ISO names')
q=probe.QC();out=dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),target=str(D),before=before,qcow=q.header,closure_evidence=closure,partitions=[])
try:
 for start in (0x80000,0x2ee80000,0x5dc80000):
  fs=inspect_cache.FATX(q,start);found=fs.selected();chains=[fs.meta['root_chain']]+[e['chain'] for _,e in found.values()];flat=[c for ch in chains for c in ch];ck(len(flat)==len(set(flat)),'selected/root chain overlap')
  rec=dict(**fs.meta,selected_root_chains_disjoint=True,files={})
  for name,(data,e) in found.items():
   e.update(actual008=actual[name][1],byte_equal_actual008=data==actual[name][0],old_source=old['target_evidence'][name],matches_old_source_hash=H(data)==old['target_evidence'][name]['sha256'],chain_cluster_count=len(e['chain']),chain_cycle_free=True,chain_exact_logical_size=True)
   rec['files'][name]=e
  out['partitions'].append(rec)
finally:q.f.close()
after=probe.identity();ck(before==after,'target changed during all reads');ck(ib==stat(iso),'ISO changed during reads')
mid=out['partitions'][1];ck(set(mid['files'])==N,'regenerated middle cache entries');ck(all(e['byte_equal_actual008'] and not e['matches_old_source_hash'] for e in mid['files'].values()),'cache equality result')
out.update(after=after,stable_during_entire_inspection=True,iso=dict(path=str(iso),before=ib,after=stat(iso),inherited_whole_sha256='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56',whole_iso_rehashed=False,named_extents_independently_read=True),baseline_removed_names=sorted(N),baseline_verification='work/cache_excluded_hdd_independent_001/final.json',prepared_runtime_copy_sha256=prepared['runtime_copy']['sha256'],source_preservation=dict(source='work/local_runtime_iso008_002/protected_after.json',recorded_utc=protected['recorded_utc'],all_seven_matches=True,original_hdd_sha256=old['source']['sha256'],source_files_not_reopened=True),status='PASS: all three removed cache files regenerated and byte-identical to exact008, different from old source')
print(json.dumps(out,indent=2))
print(json.dumps(dict(status=out['status'],target_sha256=after['sha256'],files={n:dict(size=e['size'],sha256=e['sha256'],clusters=e['chain_cluster_count']) for n,e in mid['files'].items()}),indent=2))
