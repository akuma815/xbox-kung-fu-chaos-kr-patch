"""Retention-aware source-first next-video build. No ISO emission without --emit and scoped pinned approval."""
import argparse, ast, copy, hashlib, json, mmap, os, pathlib, struct, sys
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent; R=W.parents[1]
SS=3478323200; BS=3482644480; NODE=3292424584; V='video/nc_intro_en.wmv'
SH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
TH='bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c'
AH='38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0'
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,s):
 if not v: raise ValueError(s)
def J(p): return json.loads(pathlib.Path(p).read_bytes())
def fh(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''): h.update(b)
 return h.hexdigest()
HIST_EXTERNAL={}
def safe(p):
 p=pathlib.Path(p).resolve(); ck(p.is_relative_to(R) or str(p) in HIST_EXTERNAL,'outside project'); ck(not any(x in str(p).lower() for x in ['qcow','eeprom','.vhd','xbox_hdd']),'forbidden save/device'); return p
pins={}
def pin(p,h):
 p=safe(p); a=fh(p); ck(a==h,'hash mismatch: '+str(p));pins[str(p)]=a

PREVIOUS015=R/'build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso'
BASE016=R/'build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso'
BASE016_HASH='9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf'
def historical_pin(p,h):
 p=safe(p)
 if p==PREVIOUS015.resolve():
  ck(h==TH,'wrong historical015 hash')
  if not p.exists():
   return dict(path=str(p),historical_sha256=h,status='UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN',authority='Output absence observed, cause unknown; not user-authorized retirement. Mandatory full original-source reconstruction to historical hash retained.')
 pin(p,h)
 return None

def compare016(target,parser):
 tree,_=parser(target);count=0
 with BASE016.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as baseline:
  old,_=parser(baseline);ck(set(tree)==set(old),'016 complete membership')
  for name,e in tree.items():
   if name==V:continue
   ck(e==old[name],'016 protected metadata '+name)
   if not e['attr']&16:
    start=e['sector']*2048;end=start+e['size']
    ck(target[start:end]==baseline[start:end],'016 nonvideo bytes '+name);count+=1
 ck(count==399,'016 comparison denominator')
 return count

def inputs():
 pin(BASE016,BASE016_HASH)
 fixed={
 'work/integrated_development_image_015/PACKAGE_FREEZE.json':'3e21fd6ee10be5d2e77edb0594b90a1b4fbf80f859a4dbebee4114f7270f0ea2',
 'work/integrated_image_independent_verify_015/PACKAGE_FREEZE.json':'06eda82a95bd574eab45a45f4ba1834149dd6528f38ecf2bb4b403e8612af208',
 'work/integrated_image_independent_verify_015/FINAL_REPORT.md':'9a4f1b7ae34c16b765f9ba7466063fcd5d10da1e96bd228ae161e4d209a4dcac'}
 for p,h in fixed.items():pin(R/p,h)
 independent=R/'work/integrated_image_independent_verify_015'
 for n,d in J(independent/'PACKAGE_FREEZE.json')['files'].items():pin(independent/n,d['sha256']);ck((independent/n).stat().st_size==d['bytes'],'independent bytes')
 retention=J(W/'RETENTION_POLICY.json')
 for n,h in retention['records'].items():pin(R/n,h)
 retired={str(safe(p)) for p in J(R/'docs/build_retention_001.json')['deleted_files']}
 ck(len(retired)==15 and retired==set(retention['retired_paths']),'retired scope mismatch')
 checks=[]
 historical=J(independent/'pins_before.json')
 HIST_EXTERNAL.update({str(pathlib.Path(p).resolve()):h for p,h in historical.items() if not pathlib.Path(p).resolve().is_relative_to(R)})
 for p,h in historical.items():
  p=safe(p)
  if str(p) in retired:
   ck(not p.exists(),'retired image unexpectedly restored; reassess policy')
   checks.append(dict(path=str(p),historical_sha256=h,status='RETIRED_NOT_RERUN',authority='explicit deletion; frozen independent015 full source reconstruction'))
  elif str(p) not in pins:
   unavailable=historical_pin(p,h)
   if unavailable:checks.append(unavailable)
  else:ck(pins[str(p)]==h,'pin conflict')
 for p in retired:ck(not pathlib.Path(p).exists(),'retired unexpectedly restored')
 p=J(R/'build/poc_integrated_1014_015/expected_writes.json')
 ck(p['source_sha256']==SH and p['source_size']==SS and p['translation_count']==1014,'source graph')
 ck(p['delta015_writes']==[w for w in p['writes'] if w['offset']==NODE+4],'single video metadata writer')
 assets={}
 for n,(path,h) in p['selected_inputs'].items():pin(R/path,h);assets[n]=(R/path).read_bytes()
 old=J(R/'workspace/text/translation/nc_intro_user_approval_001.json');pin(R/'workspace/text/translation/nc_intro_user_approval_001.json',AH)
 q=old['development_test_selection']['payload'];assets[V]=safe(R/q['path']).read_bytes();ck(H(assets[V])==p['intro015']['payload_sha256'],'old payload')
 assets['nc_intro sector padding']=bytes(p['intro015']['padding_bytes'])
 # Extract only the frozen pure parser definition, never execute its historical ISO glob/main code.
 code=(independent/'verify_v2.py').read_text(encoding='utf8');tree=ast.parse(code)
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='filesystem')
 ns={'ck':ck,'struct':struct};exec(compile(ast.Module(body=[node],type_ignores=[]),'<frozen filesystem>','exec'),ns)
 report=J(independent/'verification.json')
 return p,assets,ns['filesystem'],report,checks

def writes(plan):
 out=[];end=0
 for w in plan['writes']:
  o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex'])
  ck(a and len(a)==len(b) and end<=o and o+len(a)<=SS,'duplicate/overlap/bounds');end=o+len(a)
  ck(not (o<3478065152 and end>3472615424),'protected old video')
  ck(not (o<65536 and end>32768),'protected descriptors')
  out.append((o,a,b))
 return out

def transform(raw,pos,ws,inverse=False):
 out=bytearray(raw)
 for o,a,b in ws:
  l=max(pos,o);z=min(pos+len(raw),o+len(a))
  if l<z:
   pre,post=(b,a) if inverse else (a,b);ck(raw[l-pos:z-pos]==pre[l-o:z-o],'preimage');out[l-pos:z-pos]=post[l-o:z-o]
 return bytes(out)

def guard(p,assets,frozen=None):
 ws=writes(p);cursor=SS
 for a in p['appends']:
  b=assets[a['writer']];ck(a['offset']==cursor and a['size']==len(b) and a['sha256']==H(b),'append content/continuity');cursor+=len(b)
 ck(cursor==p['output_size'] and cursor%2048==0,'output length/alignment')
 ck([x['writer'] for x in p['appends']]==['global_en.group','front_end_en.group',V,'nc_intro sector padding'],'append owners')
 ck(assets['nc_intro sector padding']==bytes((-len(assets[V]))%2048),'zero padding')
 ck(p['appends'][2]['offset']==BS and 0<len(assets[V])<2**32,'payload capacity')
 e=p['expected_filesystem'][V];ck((e['sector'],e['offset'],e['size'])==(BS//2048,BS,len(assets[V])),'video geometry')
 w=next(w for w in p['writes'] if w['offset']==NODE+4)
 ck(w['before_hex']==struct.pack('<II',1695613,5448871).hex() and w['after_hex']==struct.pack('<II',BS//2048,len(assets[V])).hex(),'directory field scope')
 if frozen:
  ck([w for w in p['writes'] if w['offset']!=NODE+4]==[w for w in frozen['writes'] if w['offset']!=NODE+4],'protected writers changed')
  ck(p['appends'][:2]==frozen['appends'][:2],'protected appends')
  ck({k:v for k,v in p['expected_filesystem'].items() if k!=V}=={k:v for k,v in frozen['expected_filesystem'].items() if k!=V},'protected metadata')
 return ws

class Virtual:
 def __init__(self,source,p,assets):self.source,self.p,self.assets,self.ws=source,p,assets,guard(p,assets)
 def __len__(self):return self.p['output_size']
 def __getitem__(self,key):
  ck(isinstance(key,slice),'slice only');a,z,step=key.indices(len(self));ck(step==1,'slice step');out=bytearray()
  if a<SS:out.extend(transform(self.source[a:min(z,SS)],a,self.ws))
  for e in self.p['appends']:
   l=max(a,e['offset']);end=min(z,e['offset']+e['size'])
   if l<end:out.extend(self.assets[e['writer']][l-e['offset']:end-e['offset']])
  ck(len(out)==z-a,'virtual gap');return bytes(out)

def hashview(v,a,z):
 h=hashlib.sha256()
 for pos in range(a,z,8<<20):h.update(v[pos:min(z,pos+(8<<20))])
 return h.hexdigest()

def verify(source,p,assets,parser,report,actual=None):
 ws=guard(p,assets);v=Virtual(source,p,assets);target=actual if actual is not None else v
 ck(len(target)==len(v),'exact EOF');sourcehash=hashlib.sha256();inverse=hashlib.sha256();forward=hashlib.sha256()
 for pos in range(0,len(v),8<<20):
  z=min(len(v),pos+(8<<20));expected=v[pos:z];got=target[pos:z];ck(got==expected,'full reconstruction/complement');forward.update(got)
  if pos<SS:
   raw=source[pos:min(z,SS)];inv=transform(got[:len(raw)],pos,ws,True);ck(inv==raw,'full inverse');sourcehash.update(raw);inverse.update(inv)
 ck(sourcehash.hexdigest()==inverse.hexdigest()==SH,'original identity/inverse')
 tree,ext=parser(target);st,se=parser(source)
 ck(st==report['trees']['source'],'complete source tree');expected=copy.deepcopy(report['trees']['final015']);expected[V].update(sector=BS//2048,size=len(assets[V]));ck(tree==expected,'complete reparse tree')
 ck(len(tree)==423 and sum(bool(e['attr']&16) for e in tree.values())==23,'population')
 ck(all(0<=a<=b<=len(target) for a,b,n in ext),'rounded extents bounds')
 rows=[];old={r['path']:r for r in report['members']}
 for n,e in sorted(tree.items()):
  if e['attr']&16:continue
  h=hashview(target,e['sector']*2048,e['sector']*2048+e['size']);expected=H(assets[V]) if n==V else old[n]['final015'];ck(h==expected,'reextraction '+n);rows.append(dict(path=n,sha256=h))
 ck(len(rows)==400,'file denominator')
 compared016=compare016(target,parser)
 return dict(nonvideo_files_directly_byte_compared_to016=compared016,status='PASS_STATIC_DEVELOPMENT_ONLY',sha256=forward.hexdigest(),bytes=len(v),source_inverse_sha256=inverse.hexdigest(),files=rows,translation_count=1014,runtime='NOT_RUN',release_candidate=False,release_eligible=False,independent_new_artifact_review='PENDING')

def candidate(p,assets,a):
 pin(a.approval,a.approval_sha256);approval=J(a.approval)
 ck(approval['schema']=='kungfu_next_video_scoped_approval_v1' and approval['approved_wording_timing_sha256']==AH,'approval identity')
 ck(approval['scope']=='replace video/nc_intro_en.wmv only; preserve all 1014 strings/fonts/HUD/assets/code','approval scope')
 ck(approval['development_only'] is True and approval['release_candidate'] is False and approval['native_runtime']=='NOT_RUN','claim boundary')
 ck(bool(approval['authorization_evidence']) and approval['allow_build'] is True,'explicit build authorization')
 payload=safe(R/approval['payload']['path']);ck(payload.suffix.lower()=='.wmv','WMV only');pin(payload,approval['payload']['sha256']);data=payload.read_bytes();ck(len(data)==approval['payload']['bytes'] and data[:16]==bytes.fromhex('3026b2758e66cf11a6d900aa0062ce6c'),'ASF identity/header')
 ck(H(data)!=p['intro015']['payload_sha256'],'same known-corrupt015 payload requires reassessment')
 q=copy.deepcopy(p);assets=dict(assets);assets[V]=data;assets['nc_intro sector padding']=bytes((-len(data))%2048)
 next(w for w in q['writes'] if w['offset']==NODE+4)['after_hex']=struct.pack('<II',BS//2048,len(data)).hex()
 for e in q['appends'][2:]:e.update(offset=BS if e['writer']==V else BS+len(data),size=len(assets[e['writer']]),sha256=H(assets[e['writer']]))
 q['output_size']=BS+len(data)+len(assets['nc_intro sector padding']);q['expected_filesystem'][V]['size']=len(data)
 q.update(schema='kungfu_next_video_source_composition_v1',next_video_approval_sha256=a.approval_sha256,runtime='NOT_RUN',release_candidate=False,release_eligible=False)
 q.pop('delta015_writes');q.pop('intro015');guard(q,assets,p)
 return q,assets

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=pathlib.Path,default=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso');ap.add_argument('--approval',type=pathlib.Path);ap.add_argument('--approval-sha256');ap.add_argument('--emit',action='store_true');ap.add_argument('--report',default='base_readiness.json');a=ap.parse_args()
 ck(not a.emit or a.approval,'emission requires exact candidate approval');ck(bool(a.approval)==bool(a.approval_sha256),'approval hash required')
 output=W/a.report;ck(output.parent==W and output.suffix=='.json' and not output.exists(),'create-only report confined/collision')
 source=safe(a.source);ck(source.stat().st_size==SS,'original size');pin(source,SH)
 p,assets,parser,report,retired=inputs();print('INPUTS_PINNED',len(pins),'retired historical comparisons',len(retired),flush=True)
 with source.open('rb') as sf,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s:
  base=verify(s,p,assets,parser,report);ck(base['sha256']==TH,'frozen source graph reconstruction015');print('BASE_SOURCE_RECONSTRUCTION_PASS',TH,flush=True)
  result=dict(status='READY_FOR_EXACT_CANDIDATE_AND_SCOPED_APPROVAL',baseline_reconstruction=base,retired_checks=[x for x in retired if x['status']=='RETIRED_NOT_RERUN'],unavailable_previous_output_checks=[x for x in retired if x['status']=='UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN'],retired_policy='explicit frozen historical evidence; no regeneration; current full original reconstruction',emitted_iso=False)
  if a.approval:
   q,aa=candidate(p,assets,a);result['candidate']=verify(s,q,aa,parser,report);result['status']='PASS_STATIC_DEVELOPMENT_ONLY';result['approval_sha256']=a.approval_sha256;result['payload_sha256']=H(aa[V])
   if a.emit:
    out=R/'build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso';partial=out.with_suffix('.iso.partial');ck(out.parent.is_dir() and not out.exists() and not partial.exists(),'create-only collision/directory')
    with partial.open('xb') as f:
     v=Virtual(s,q,aa)
     for pos in range(0,len(v),8<<20):f.write(v[pos:min(len(v),pos+(8<<20))])
     f.flush();os.fsync(f.fileno())
    with partial.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:actual=verify(s,q,aa,parser,report,m)
    ck(actual==result['candidate'],'persisted verification');result['emitted_iso']=True
    with (W/'candidate.expected_writes.json').open('x',encoding='utf8') as f:json.dump(q,f,ensure_ascii=False,indent=2)
  # Every retained dependency is rechecked; exceptions are only the exact authorized retired list.
  for path,h in pins.items():ck(fh(pathlib.Path(path))==h,'input drift '+path)
  if a.emit:partial.rename(out)
  result['retained_pins_checked']=len(pins);result['builder_sha256']=fh(pathlib.Path(__file__))
  output=W/a.report;ck(output.parent==W and output.suffix=='.json','report confined')
  with output.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
  print(result['status'],flush=True)
if __name__=='__main__':main()
