"""Source-first image012; --prepare writes plans only. --emit requires explicit frozen gate.
All product bytes come from immutable original plus inherited source reconstruction and11 named natives.
"""
import sys,pathlib,json,hashlib,copy,os,shutil,importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize:raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('frozen011',R/'work/integrated_development_image_011/build.py');comp=load('composition012',W/'composition.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core,transform,v8=prev.core,prev.transform,prev.v8
BASE=prev.TARGET;BASE_SHA='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56'
B=R/'build/poc_integrated_1010_012';TARGET=B/'KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
DOJO='dojo_deleted_scene_en.group';DN='dojo_deleted_scene_en.txd'
LIMITS=['NON_DISTRIBUTABLE_DEVELOPMENT; runtime NOT_RUN; human_artwork_approval false.', 'Eleven new natives only: shared original128x32 LIFEUP, original256x32 DONKEY, nine original256x64 biography FILM introduction names.', 'All cumulative011 assets and XBE unchanged except selected native payloads in two groups. No new code,128x64 HUD atlas,media or title changes.', 'Dojo-specific runtime cache/source identity unresolved. Prior global/front_end/loader exclusion does not establish dojo load identity.', 'Artwork/wording release approval and runtime remain pending; other unfinished localization scope persists.']
def js(p):return json.loads(p.read_bytes())
def pin(pins,p,h=None):prev.pin(pins,p,h)
def package(pins,folder,file,h,kind):
 p=folder/file;pin(pins,p,h);obj=js(p);rows=obj['files'] if kind=='files' else obj
 for rel,v in rows.items():
  wanted=v['sha256'] if isinstance(v,dict) else v
  pin(pins,folder/rel,wanted)
 return obj

def prepare():
 pins={}
 for p in [W/'build.py',W/'composition.py',W/'RUNTIME_CHECKLIST.md']:pin(pins,p)
 lp=R/'work/lifeup_shared_native_001';dp=R/'work/donkey_feedback_native_001';np=R/'work/character_name_native_001'
 package(pins,lp,'PACKAGE_FREEZE.json','89996a3c31951fb9d99ac2c944f7156346036fa534f7b712579033435a50116e','files')
 package(pins,dp,'final_hashes.json','4f07efa54e4fb23ef6a6932a45d23389c278c7cf351ec86b6e0c73f4337e9b7c','map')
 nf=package(pins,np,'frozen_manifest.json','682aed7ef19f98cdf4d880f510644070b2ec4ffb0b5ffb2df92975802ea3e547','map')
 for p,h in [('work/remaining_hud_components_independent_002/REPORT.md','00838305888b9f90cf86e335cc8ae299276895aa6d7e58b93e81e9bcfcd2056f'),('work/remaining_hud_components_independent_002/COMPONENT_VERIFICATION_FREEZE.json','ec704222e4fbb2ba5235acaaad91fa38d48e2630a749ecd333cee1bd978918d2')]:pin(pins,R/p,h)
 print('REPLAY_FROZEN011_SOURCE_GRAPH',flush=True)
 ip,assets,fs,plan,*_=prev.prepare()
 ck(js(prev.B/'expected_writes.json')==json.loads(enc(plan)),'011 plan drift')
 vr=prev.verify(BASE,assets,fs,plan);ck(vr['output_sha256']==BASE_SHA and js(prev.B/'verification.json')==json.loads(enc(vr)),'011 verification identity')
 for p,h in ip.items():pin(pins,pathlib.Path(p),h)
 pin(pins,BASE,BASE_SHA);pin(pins,core.SOURCE,'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2')
 tree=core.iso003.parse_independent(BASE);plan=copy.deepcopy(plan);assets=dict(assets);delta=[];results={}
 hud={'hud_lifeup':(lp/'hud_lifeup.native').read_bytes(),'hud_donkey':(dp/'hud_donkey.native').read_bytes()}
 ck(H(hud['hud_lifeup'])=='e959718addbce726e04f20f0780949bb8ca9ee5d8b0760bdc9a54690fc0f3034' and H(hud['hud_donkey'])=='6d2af546ee56c1bde680d0d72557c5586d3f7cc62b2ab2e83ab997f896f0e291','HUD identities')
 names={pathlib.Path(p).stem:(np/p).read_bytes() for p in nf if p.startswith('candidate_002/bio_name_') and p.endswith('.native')}
 ck(set(names)=={'bio_name_'+s for s in ['cap','chi','cho','lam','luc','nin','sha','spa','xui']},'exact9')
 for archive,member,selected in [('global_en.group','global_en.txd',hud),(DOJO,DN,names)]:
  e=fs[archive]
  with core.SOURCE.open('rb') as f:f.seek(e['offset']);original=f.read(e['size'])
  baseline=assets.get(archive,original)
  with BASE.open('rb') as f:f.seek(tree[archive]['offset']);ck(f.read(tree[archive]['size'])==baseline,'011 actual archive')
  result,info=comp.compose(original,baseline,member,selected);results[archive]=info
  if archive==DOJO:
   ck(archive not in assets and tree[archive]==e,'dojo original unchanged011');ck(H(result)=='7a3af0cbf85b1cf2d00cab3c8366e010b526f434acb87c6265a9fe8ed4a9e5a2','selected dojo package')
   ck(result==(np/'candidate_002'/archive).read_bytes(),'selected package exact replay')
  else:ck(H(result)=='5b39060522a4e688ccd5225985a256b3d6dca00176b930fb9867dd3bec3551b2','combined HUD expected')
  assets[archive]=result
  dw=[dict(w,offset=tree[archive]['offset']+w['offset']) for w in info['delta_writes']];delta.extend(dw)
  ap=next((a for a in plan['appends'] if a['writer']==archive),None)
  if ap:ck(ap['size']==len(result),'append exact size');ap['sha256']=H(result)
  else:plan['writes'].extend(dw)
  plan['selected_inputs'][archive]=[str((W/archive).relative_to(R)),H(result)]
  plan['archives'][archive]=dict(source_first=True,source_inverse=True,members=len(comp.jam.parse(original,comp.profile(original))),writes=info['source_writes'],body=info['source_body'])
 plan['writes'].sort(key=lambda w:w['offset']);delta.sort(key=lambda w:w['offset'])
 end=0
 with core.SOURCE.open('rb') as src:
  for w in plan['writes']:
   a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);o=w['offset'];ck(end<=o and len(a)==len(b) and o+len(a)<=plan['source_size'],'prefix overlap/bounds');src.seek(o);ck(src.read(len(a))==a,'source applicability');end=o+len(a)
 cursor=plan['source_size']
 for ap in plan['appends']:ck(ap['offset']==cursor and ap['size']==len(assets[ap['writer']]) and ap['sha256']==H(assets[ap['writer']]),'append owner/size/hash');cursor+=ap['size']
 ck(cursor==plan['output_size']==3482644480,'EOF unchanged')
 plan.update(schema='kungfu_iso012_source_composition_v1',limits=LIMITS,baseline_sha256=BASE_SHA,expected_filesystem=tree,delta012_writes=delta,new_native_results=results,changed_bytes_from_011=sum(sum(a!=b for a,b in zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) for w in delta),runtime='NOT_RUN',human_artwork_approval=False)
 for p,h in pins.items():ck(fh(pathlib.Path(p))==h,'prepare pin drift')
 print('PLAN_READY blocks='+str(len(delta))+' bytes='+str(plan['changed_bytes_from_011']),flush=True)
 return pins,assets,fs,plan

def verify(target,assets,fs,plan):
 hs=hashlib.sha256();ho=hashlib.sha256();pos=0
 with core.SOURCE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));ck(y==transform(x,pos,plan['writes']),'full source prefix/complement');hs.update(x);ho.update(y);pos+=len(x)
  ck(hs.hexdigest()==plan['source_sha256'] and pos==plan['source_size'],'source identity')
  for ap in plan['appends']:
   d=assets[ap['writer']];ck(b.tell()==ap['offset'] and b.read(ap['size'])==d,'exact append');ho.update(d)
  ck(not b.read(1) and target.stat().st_size==plan['output_size'],'exact EOF')
 tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'complete filesystem unchanged011');rows=[]
 with core.SOURCE.open('rb') as a,target.open('rb') as b:
  for n,e in sorted(fs.items()):
   if e['kind']=='directory':continue
   a.seek(e['offset']);b.seek(tree[n]['offset']);hb=hashlib.sha256();ha=hashlib.sha256()
   if n in assets:
    x=a.read(e['size']);y=b.read(tree[n]['size']);ck(y==assets[n],'re-extracted selected file');ha.update(x);hb.update(y)
   else:
    left=e['size']
    while left:
     x=a.read(min(left,8*1024*1024));y=b.read(len(x));ck(x and x==y,'unchanged file '+n);ha.update(x);hb.update(y);left-=len(x)
   rows.append(dict(path=n,source_sha256=ha.hexdigest(),output_sha256=hb.hexdigest(),changed=ha.digest()!=hb.digest()))
 ck(len(rows)==400 and {r['path'] for r in rows if r['changed']}==set(assets),'exact file denominator')
 inverse=hashlib.sha256();bh=hashlib.sha256();changed=pos=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));z=v8.delta(x,y,pos,plan['delta012_writes']);inverse.update(z);bh.update(x);pos+=len(x)
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
  ck(not b.read(1),'inverse EOF')
 ck(inverse.hexdigest()==bh.hexdigest()==BASE_SHA and changed==plan['changed_bytes_from_011'],'whole011 inverse')
 natives={}
 with target.open('rb') as f:
  for archive,info in plan['new_native_results'].items():
   e=tree[archive];f.seek(e['offset']);raw=f.read(e['size']);members=comp.jam.parse(raw,info['profile']);member='global_en.txd' if archive=='global_en.group' else DN;t=members[member]['data'];ns=comp.natives(t)
   for row in info['native_results']:
    s,z=ns[row['name']];ck((s,z-s)==(row['offset'],row['size']) and H(t[s:z])==row['sha256'],'actual native re-extraction')
   natives[archive]=info['native_results']
 return dict(status='PASS_STATIC_DEVELOPMENT_ONLY',output_sha256=ho.hexdigest(),output_size=plan['output_size'],source_sha256=hs.hexdigest(),inverse_012_to_011_sha256=inverse.hexdigest(),source_reconstruction_complete=True,files=400,directories=23,changed_files_from_source=len(assets),members=rows,natives=natives,new_natives=11,changed_bytes_from_011=changed,XBE_exact011=True,filesystem_exact011=True,runtime='NOT_RUN',human_artwork_approval=False,independent_final_review='PENDING',limits=LIMITS)

def gate(pins):
 g=js(W/'emission_gate.json');ck(g['approved_to_emit'] is True and g['scope']=='HUD2_BioNames9' and g['runtime']=='NOT_RUN','explicit final gate')
 pin(pins,W/'emission_gate.json')
 ck(g['independent_name_review'],'name review gate absent')
 for p,h in g['independent_name_review'].items():pin(pins,R/p,h)
 return g

def main():
 ck(len(sys.argv)==2 and sys.argv[1] in ['--prepare','--emit','--verify'],'explicit mode required')
 mode=sys.argv[1]
 if mode in ['--emit','--verify']:gate({})
 pins,assets,fs,plan=prepare()
 if mode=='--prepare':
  out=W/'prepared';ck(not out.exists(),'preparation collision');out.mkdir()
  for name,obj in [('expected_writes.json',plan),('input_pins.json',pins)]:put(out/name,enc(obj))
  for n in ['global_en.group',DOJO]:put(out/n,assets[n])
  print('PREPARED_NO_ISO',flush=True);return
 gate(pins)
 if mode=='--verify':
  ck(js(B/'expected_writes.json')==json.loads(enc(plan)),'persisted plan');r=verify(TARGET,assets,fs,plan);ck(js(B/'verification.json')==json.loads(enc(r)),'persisted report');ck(prev.replay_hash(assets,plan)==r['output_sha256'],'clean replay')
  for p,h in pins.items():ck(fh(pathlib.Path(p))==h,'final input pin')
  print('READ_ONLY_PASS '+r['output_sha256'],flush=True);return
 ck(not B.exists(),'build collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'disk space')
 B.mkdir()
 for name,obj in [('expected_writes.json',plan),('frozen_before.json',pins)]:put(B/name,enc(obj))
 for n in ['global_en.group',DOJO]:put(W/n,assets[n])
 partial=TARGET.with_suffix('.iso.partial');pos=0;hs=hashlib.sha256()
 print('BUILD_FROM_IMMUTABLE_SOURCE',flush=True)
 with core.SOURCE.open('rb') as src,partial.open('xb') as dst:
  while x:=src.read(8*1024*1024):hs.update(x);dst.write(transform(x,pos,plan['writes']));pos+=len(x)
  ck(pos==plan['source_size'] and hs.hexdigest()==plan['source_sha256'],'source copy identity')
  for ap in plan['appends']:ck(dst.tell()==ap['offset'],'append placement');dst.write(assets[ap['writer']])
  dst.flush();os.fsync(dst.fileno())
 r=verify(partial,assets,fs,plan);rh=prev.replay_hash(assets,plan);ck(rh==r['output_sha256'],'separate source construction')
 put(B/'verification.json',enc(r));put(B/'reconstruction.json',enc(dict(method='separate segment stream from original',sha256=rh,match=True)))
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'input drift');put(B/'frozen_after.json',enc(after));partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=rh,bytes=plan['output_size'],classification='NON_DISTRIBUTABLE_DEVELOPMENT',runtime='NOT_RUN',human_artwork_approval=False,independent_final_review='PENDING',limits=LIMITS)))
 print('CREATED '+rh,flush=True)
if __name__=='__main__':main()
