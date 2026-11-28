"""Independent persisted comparison, no image writes; ISO016 comparison only."""
import ast,hashlib,json,mmap,pathlib,struct
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def ck(v,s):
 if not v:raise ValueError(s)
def h(b):return hashlib.sha256(b).hexdigest()
def fh(p):
 d=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):d.update(b)
 return d.hexdigest()
def j(p):return json.loads(p.read_bytes())
old=R/'build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso'
new=R/'build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
source=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
video=R/'work/nc_intro_asf_compatibility_001/nc_intro_016_explicit_padding.wmv'
plan=j(W/'candidate.expected_writes.json')
ck(fh(old)=='9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf','016 comparison identity')
ck(fh(video)=='04a0962b2f8f3140b26b32fb86de6f195a070863fcdcc5324a7e17511689e4fc','video identity')
ind=R/'work/integrated_image_independent_verify_015';freeze=j(ind/'PACKAGE_FREEZE.json')
code=(ind/'verify_v2.py').read_bytes();ck(h(code)==freeze['files']['verify_v2.py']['sha256'],'parser provenance')
node=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=='filesystem')
ns={'ck':ck,'struct':struct};exec(compile(ast.Module(body=[node],type_ignores=[]),'<pinned pure parser>','exec'),ns);parser=ns['filesystem']
rows=[]
with old.open('rb') as of,new.open('rb') as nf,source.open('rb') as sf,mmap.mmap(of.fileno(),0,access=mmap.ACCESS_READ) as o,mmap.mmap(nf.fileno(),0,access=mmap.ACCESS_READ) as n,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s:
 ot,_=parser(o);nt,_=parser(n);ck(set(ot)==set(nt) and len(nt)==423,'full tree membership')
 for name,e in sorted(nt.items()):
  if e['attr']&16:ck(e==ot[name],'directory metadata');continue
  data=n[e['sector']*2048:e['sector']*2048+e['size']]
  if name=='video/nc_intro_en.wmv':ck(data==video.read_bytes(),'exact video reextract')
  else:
   ck(e==ot[name],'non-video metadata');oe=ot[name];ck(data==o[oe['sector']*2048:oe['sector']*2048+oe['size']],'non-video bytes '+name)
  rows.append({'path':name,'sha256':h(data)})
 ck(len(rows)==400,'400 files')
 ck(n[3472615424:3478065152]==s[3472615424:3478065152],'original video allocation unchanged')
 ck(n[32768:65536]==s[32768:65536],'protected descriptors')
 ck(len(n)==plan['output_size'] and len(n)%2048==0,'EOF')
 for a in plan['appends']:
  d=n[a['offset']:a['offset']+a['size']];ck(h(d)==a['sha256'],'append hash')
  if a['writer']=='nc_intro sector padding':ck(d==bytes(len(d)),'padding')
 # Independently reconstruct every source-prefix chunk, including all complements.
 inv=hashlib.sha256()
 for off in range(0,len(s),8<<20):
  end=min(len(s),off+(8<<20));expected=bytearray(s[off:end]);actual=n[off:end];inverse=bytearray(actual)
  for item in plan['writes']:
   at=item['offset'];before=bytes.fromhex(item['before_hex']);after=bytes.fromhex(item['after_hex']);lo=max(off,at);hi=min(end,at+len(before))
   if lo<hi:
    ck(expected[lo-off:hi-off]==before[lo-at:hi-at],'source preimage');expected[lo-off:hi-off]=after[lo-at:hi-at]
    ck(actual[lo-off:hi-off]==after[lo-at:hi-at],'final write');inverse[lo-off:hi-off]=before[lo-at:hi-at]
  ck(expected==actual,'entire forward/complement');ck(inverse==s[off:end],'entire inverse');inv.update(inverse)
 ck(inv.hexdigest()=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','source inverse hash')
retired=j(W/'RETENTION_POLICY.json')['retired_paths'];ck(len(retired)==15 and all(not pathlib.Path(p).exists() for p in retired),'15 retired remain absent')
result=dict(status='PASS_STATIC_DEVELOPMENT_ONLY',artifact_sha256=fh(new),artifact_bytes=new.stat().st_size,nonvideo_files_directly_byte_compared_to016=399,all_files=rows,original_video_allocation='UNCHANGED',source_forward_inverse_complement='PASS',retired_absent=15,native_runtime='NOT_RUN',release_candidate=False,reviewer_script_sha256=fh(pathlib.Path(__file__)))
with (W/'persisted_comparison.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(result['artifact_sha256'],result['artifact_bytes'],'399 unchanged; video exact; all15 retired absent')
