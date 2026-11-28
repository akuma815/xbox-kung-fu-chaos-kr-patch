"""Read-only source-first integration planning. Never emits ISO/XBE or changes selection.
Run: python -B work/jambanner_iso_integration_plan_001/plan.py
Reports are create-only under this directory. Existing reports make reruns fail closed.
"""
import ast,bisect,copy,hashlib,json,mmap,pathlib,struct,sys,contextlib
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent; R=W.parents[1]
V='video/jambanner_en.wmv'; H=lambda b:hashlib.sha256(b).hexdigest()
SS=3478323200; BH='bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c'
SH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
def ck(x,m):
 if not x:raise ValueError(m)
def j(p):return json.loads(pathlib.Path(p).read_bytes())
def fh(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
pins={}
def pin(p,h):
 p=pathlib.Path(p);p=p if p.is_absolute() else R/p
 key=str(p.resolve())
 if key in pins:ck(pins[key]==h,'conflicting pin');return
 ck(fh(p)==h,'pin mismatch '+str(p));pins[key]=h

def main():
 ck(not sys.flags.optimize and not sys.argv[1:],'No flags, emission, optimization or output override accepted')
 ck(not (W/'PLAN.json').exists() and not (W/'CHECKS.json').exists(),'create-only report collision')
 sel=j(R/'docs/development_selection_017.json')
 for p,h in sel['evidence_pins'].items():pin(p,h)
 for folder in ['integrated_development_image_017','integrated_image_independent_verify_017']:
  root=R/'work'/folder
  for n,d in j(root/'PACKAGE_FREEZE.json')['files'].items():pin(root/n,d['sha256']);ck((root/n).stat().st_size==d['bytes'],'seal size')
 policy=j(R/'work/integrated_development_image_017/RETENTION_POLICY.json')
 for p,h in policy['records'].items():pin(p,h)
 retired=set(policy['retired_paths']);ck(len(retired)==15 and retired==set(j(R/'docs/build_retention_001.json')['deleted_files']),'exact retirement list')
 ck(all(not pathlib.Path(p).exists() for p in retired),'retired restored')
 p15=R/'build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso'
 ck(str(p15) not in retired,'015 must be distinct')
 unavailable=[]
 for p,h in j(R/'work/integrated_image_independent_verify_017/pins_after.json').items():
  if p in retired:ck(not pathlib.Path(p).exists(),'retired restored');continue
  if pathlib.Path(p).resolve()==p15.resolve() and not p15.exists():ck(h==BH,'015 historical identity');unavailable.append(p);continue
  pin(p,h)
 pin('original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',SH)
 pin(sel['artifact'],'36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4')
 payloadpath='work/jambanner_native_wmv_candidate_001/jambanner_all_positions_explicit_padding.wmv'
 pin(payloadpath,'245056af1178b703d84202bf885f7e1f295ee18792ea2b21652952397f119217')
 pin('work/jambanner_native_independent_001/result.json','97c6b25d34b1d5bc1b2846227d13029d3a3bf4cd9eea667bd577b88b418cc131')
 payload=(R/payloadpath).read_bytes();ck(len(payload)==1188953 and payload[:16]==bytes.fromhex('3026b2758e66cf11a6d900aa0062ce6c'),'actual payload')
 code=ast.parse((R/'work/integrated_image_independent_verify_017/verify.py').read_text())
 ns=dict(ck=ck,j=j,R=R,SS=SS,H=H,hashlib=hashlib,struct=struct,V='video/nc_intro_en.wmv')
 nodes=[n for n in code.body if isinstance(n,ast.FunctionDef) and n.name in ['fs','filehash','reconstruct015']]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pinned independent pure functions>','exec'),ns)
 p=j(R/'work/integrated_development_image_017/candidate.expected_writes.json');old=j(R/'work/integrated_image_independent_verify_017/verification.json')
 assets={}
 for a in p['appends']:
  name=a['writer']
  if name=='nc_intro sector padding':b=bytes(a['size'])
  else:
   path=j(R/'workspace/text/translation/nc_intro_iso017_development_selection_001.json')['payload']['path'] if name=='video/nc_intro_en.wmv' else p['selected_inputs'][name][0]
   pin(path,a['sha256']);b=(R/path).read_bytes()
  ck(len(b)==a['size'] and H(b)==a['sha256'],'baseline append');assets[name]=b
 with contextlib.ExitStack() as stack:
  maps=[]
  for path in [R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',R/sel['artifact']]:
   f=stack.enter_context(path.open('rb'));maps.append(stack.enter_context(mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)))
  s,t=maps;ck(len(s)==SS and len(t)==p['output_size']==3486926848,'exact sizes')
  st,se=ns['fs'](s);tt,te=ns['fs'](t);ck(tt==old['trees']['final017'],'baseline full metadata')
  ck(st[V]==tt[V],'unchanged source jambanner entry')
  e=st[V];node=e['entry'];offset=len(t);padding=(-len(payload))%2048;end=offset+len(payload)+padding
  added=dict(writer='jambanner_en.wmv directory sector/size',offset=node+4,before_hex=struct.pack('<II',e['sector'],e['size']).hex(),after_hex=struct.pack('<II',offset//2048,len(payload)).hex())
  ws=sorted(p['writes']+[added],key=lambda w:w['offset']);cursor=0
  olda=e['sector']*2048;oldz=olda+(e['size']+2047)//2048*2048
  for w in ws:
   o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);z=o+len(a)
   ck(cursor<=o and a and len(a)==len(b) and z<=SS,'writer overlap/bounds');ck(s[o:z]==a,'immutable preimage')
   ck(not(o<oldz and z>olda) and not(o<67584 and z>32768) and not(o<3478065152 and z>3472615424),'protected allocation/descriptor');cursor=z
  apps=copy.deepcopy(p['appends']);assets[V]=payload;assets['jambanner sector padding']=bytes(padding)
  for name,o in [(V,offset),('jambanner sector padding',offset+len(payload))]:apps.append(dict(writer=name,offset=o,size=len(assets[name]),sha256=H(assets[name])))
  cursor=SS
  for a in apps:ck(a['offset']==cursor,'append gap/overlap');cursor+=a['size']
  ck(cursor==end and end%2048==0,'EOF/alignment')
  class View:
   def __len__(self):return end
   def __getitem__(self,key):
    a,z,step=key.indices(end);ck(step==1,'step');out=bytearray(s[a:min(z,SS)]) if a<SS else bytearray()
    for w in ws:
     o=w['offset'];b=bytes.fromhex(w['after_hex']);l=max(a,o);r=min(z,o+len(b))
     if l<r:out[l-a:r-a]=b[l-o:r-o]
    for app in apps:
     o=app['offset'];l=max(a,o);r=min(z,o+app['size'])
     if l<r:out.extend(assets[app['writer']][l-o:r-o])
    ck(len(out)==z-a,'view gap');return bytes(out)
  v=View();vt,ve=ns['fs'](v);expected=copy.deepcopy(tt);expected[V].update(sector=offset//2048,size=len(payload));ck(vt==expected,'full prospective metadata');ck(len(vt)==423,'tree count')
  rows=[]
  for n,x in sorted(vt.items()):
   if x['attr']&16:continue
   got=ns['filehash'](v,x);want=H(payload) if n==V else next(r['final017'] for r in old['members'] if r['path']==n)
   ck(got==want,'logical hash '+n);rows.append(dict(path=n,sha256=got))
  ck(len(rows)==400 and v[olda:oldz]==s[olda:oldz]==t[olda:oldz],'files and original allocation')
  # Complete source graph and current017 comparison: every prefix byte except the new field must match.
  h=hashlib.sha256()
  for a in range(0,end,8<<20):
   z=min(end,a+(8<<20));b=v[a:z];h.update(b)
   if a<len(t):
    base=bytearray(t[a:min(z,len(t))]);l=max(a,node+4);r=min(z,node+12)
    if l<r:base[l-a:r-a]=bytes.fromhex(added['after_hex'])[l-node-4:r-node-4]
    ck(bytes(base)==b[:len(base)],'017 complete prefix complement')
  historical=ns['reconstruct015'](s,j(R/'build/poc_integrated_1014_015/expected_writes.json'));ck(historical==BH,'historical015 source reconstruction')
  plan=dict(schema='kungfu_jambanner_development_plan_v1',status='PLAN_ONLY_UNAPPROVED_NO_EMISSION',source=dict(path='original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',sha256=SH,bytes=SS),base_graph=dict(path='work/integrated_development_image_017/candidate.expected_writes.json',sha256=fh(R/'work/integrated_development_image_017/candidate.expected_writes.json'),write_count=len(p['writes']),preserve_all_writes_and_appends=True),target=V,original_entry=e,original_allocation=[olda,oldz],additional_writes=[added],additional_appends=apps[-2:],payload_path=payloadpath,output_bytes=end,prospective_sha256=h.hexdigest(),proposed_output='build/poc_integrated_1014_018/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_JamBanner_Dev_018.iso',output_path_unreserved=True,development_only=True,release_eligible=False,build_authorized=False,selected=False,runtime='NOT_RUN',wording_layout='UNAPPROVED',existing_nc_intro_authorization_not_applicable=True,gates=['Explicit exact jambanner payload and wording/layout selection, or explicitly bounded development exception, with authorized development build scope.', 'New dedicated jambanner builder: immutable-source graph, exact pins, all writes registered; never call 017 emitter or modify existing output.', 'Independent persisted ISO verifier: full forward/inverse and complement, 400 file hashes, 423 entries, extents, original allocations, padding and EOF, actual reextracted WMV bound to media audit.', 'Separate explicit selection/activation decision after static verification; no automatic current baseline replacement.', 'Native playback of exact image: hold/fade, audio drain, natural transition, skip/re-entry; preserved nc_intro regression. No release claim without broader closure.'])
  checks=dict(status='PASS_PLAN_ONLY_NOT_NEW_IMAGE_VERIFICATION',source_first=True,new_writer_count=1,total_write_count=len(ws),logical_files=rows,unchanged_logical_files=399,nc_intro_preserved=True,original_jambanner_allocation_preserved=True,zero_padding_bytes=padding,retired_paths=sorted(retired),retired_status='15 NOT_RERUN_NOT_RECREATED',unavailable015='UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN; cause unknown; distinct exact exception only',historical015_reconstructed_sha256=historical,pins=pins,iso_emitted=False)
 for path,digest in pins.items():
  # All immutable inputs were pinned before computation. Restat required files; full rehash of new inputs.
  ck(pathlib.Path(path).is_file(),'input disappeared')
 for path in [payloadpath,'work/jambanner_native_independent_001/result.json']:ck(fh(R/path)==pins[str((R/path).resolve())],'payload/evidence drift')
 for name,obj in [('PLAN.json',plan),('CHECKS.json',checks)]:
  with (W/name).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
 print(json.dumps({k:plan[k] for k in ['status','original_entry','original_allocation','additional_writes','additional_appends','output_bytes','prospective_sha256']}),flush=True)
if __name__=='__main__':main()

