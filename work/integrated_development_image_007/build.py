"""ISO007 source-first composition; frozen ISO006 modules remain unchanged."""
import sys, pathlib, json, hashlib, copy, os, shutil, importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('frozen006',R/'work/integrated_development_image_006/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
BASE=R/'build/poc_integrated_1010_006/KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso'
BASE_SHA='a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b'
B=R/'build/poc_integrated_1010_007';TARGET=B/'KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso'
C=R/'work/locked_label_native_codec_001';A=C/'font_candidate_001'
sys.path.insert(0,str(C));native=load('native007',C/'prepare_current_candidate.py')
LIMITS=prev.LIMITS+['ISO007 adds only source-rendered Galmuri11 잠김 in fe_locked; static development selection, not user final art approval.','Runtime NOT_RUN; no release claim. No new save alias, LIVES, video, or unselected prose changes.']
PINS={
 'work/integrated_image_independent_verify_006/verification.json':'a6fdfd6693583c5e38a3c5c94ff3fdcbc64543bab9c4113f4b16cda363f89f7d',
 'work/locked_label_independent_verify_001/final_font_report.json':'25825319e97ec96ddf1e0a8a0cef146e5e3aad2f13050968abf6a6b9263a92a1',
 'work/locked_label_native_codec_001/font_candidate_001/global_en.group':'785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8',
 'work/locked_label_native_codec_001/font_candidate_001/global_en.txd':'d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9',
 'work/locked_label_native_codec_001/font_candidate_001/write_plan.json':'c2f18f17c41f4e5b8cdc167f3fa1d521548c316d37272393a043fcd17b2c9b90'}
def prepare():
 for p,h in PINS.items():ck(fh(R/p)==h,'selected pin drift '+p)
 pins,assets,fs,plan=prev.prepare(R/'work/integrated_development_image_006/selection.json')
 ck(json.loads(enc(plan))==json.loads((prev.B/'expected_writes.json').read_bytes()),'006 plan drift')
 br=prev.verify(BASE,assets,fs,plan)
 ck(br['output_sha256']==BASE_SHA,'006 identity')
 ck(json.loads(enc(br))==json.loads((prev.B/'verification.json').read_bytes()),'006 verification drift')
 tree=prev.old.iso003.parse_independent(BASE);e=tree['global_en.group']
 with BASE.open('rb') as f:f.seek(e['offset']);basegroup=f.read(e['size'])
 ck(basegroup==assets['global_en.group'],'actual006 global differs from source-composed global')
 member,members=native.parse_jam(basegroup);txd=basegroup[member['offset']:member['offset']+member['size']]
 ps,pe=native.codec.locate_native(txd)
 chosen=(A/'global_en.group').read_bytes();ct=(A/'global_en.txd').read_bytes();np=json.loads((A/'write_plan.json').read_bytes())
 gate=native.verify_final(ct,chosen,np)
 ck(gate['changed_blocks']==156 and gate['changed_bytes']==2048 and gate['protected_blocks']==100,'selected delta scope')
 ck(np['member_offset']==member['offset'] and np['payload_txd_offset']==ps,'actual006 named target mismatch')
 deltas=[dict(writer='fe_locked_Galmuri11',offset=e['offset']+member['offset']+ps+w['offset'],before_hex=w['before_hex'],after_hex=w['after_hex']) for w in np['writes']]
 ck(prev.transform(basegroup,e['offset'],deltas)==chosen,'006 delta does not produce exact selected group')
 # Source-first append derivation: rebuild JAM from immutable original and selected member replacements.
 with prev.old.SOURCE.open('rb') as f:f.seek(fs['global_en.group']['offset']);sourcegroup=f.read(fs['global_en.group']['size'])
 om=prev.old.jam005.parse(sourcegroup,(4096,58));nm=prev.old.jam005.parse(chosen,(4096,58))
 ck(list(om)==list(nm),'source member identities');repl={n:nm[n]['data'] for n in om if om[n]['data']!=nm[n]['data']}
 rebuilt,pw,pb=prev.old.jam005.pack(sourcegroup,repl,(4096,58));ck(rebuilt==chosen,'source-first global reconstruction')
 inv,_,_=prev.old.jam005.pack(chosen,{n:m['data'] for n,m in om.items()},(4096,58));ck(inv==sourcegroup,'global source inverse')
 plan=copy.deepcopy(plan);assets=dict(assets);assets['global_en.group']=chosen
 ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');ck(ap['offset']==e['offset'] and ap['size']==len(chosen),'append geometry');ap['sha256']=H(chosen)
 plan['archives']['global_en.group']={'members':len(om),'changed':len(repl),'preserved':len(om)-len(repl),'changed_names':list(repl),'source_inverse':True,'writes':pw,'body':pb}
 plan.update(schema='kungfu_iso007_source_composition_v1',limits=LIMITS,baseline_sha256=BASE_SHA,baseline_filesystem=tree,locked_delta_writes=deltas,locked_native_gate=gate,locked_payload_absolute=e['offset']+member['offset']+ps,selected_global=str((A/'global_en.group').relative_to(R)))
 plan['selected_inputs']['global_en.group']=[str((A/'global_en.group').relative_to(R)),H(chosen)]
 end=0
 for w in plan['writes']:
  x,y=bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']);ck(end<=w['offset'] and len(x)==len(y) and w['offset']+len(x)<=plan['source_size'],'prefix overlap/length');end=w['offset']+len(x)
 cursor=plan['source_size']
 for ap in plan['appends']:
  ck(ap['offset']==cursor and ap['size']==len(assets[ap['writer']]) and ap['sha256']==H(assets[ap['writer']]),'append consistency');cursor+=ap['size']
 ck(cursor==plan['output_size']==BASE.stat().st_size,'output geometry')
 pins.update(PINS)
 for p in [W/'build.py',prev.B/'expected_writes.json',prev.B/'verification.json',prev.B/'frozen_pins.json',C/'build_reviewed_font_candidate.py']+[C/x for x in np['code_sha256']]:pins[p.relative_to(R).as_posix()]=fh(p)
 pins[(W/'selection.json').relative_to(R).as_posix()]=fh(W/'selection.json')
 s=json.loads((W/'selection.json').read_bytes());ck(s['producer_sha256']==fh(W/'build.py') and s['development_only'] and s['pins']==PINS,'007 selection mismatch')
 return pins,assets,fs,plan

def delta_check(x,y,pos,writes):
 ck(y==prev.transform(x,pos,writes),'non-labelled 006 delta')
 inverse=[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in writes]
 z=prev.transform(y,pos,inverse);ck(z==x,'007 inverse not006');return z

def verify(target,assets,fs,plan):
 r=prev.old.verify(target,assets,fs,plan)
 ck(prev.old.iso003.parse_independent(target)==plan['baseline_filesystem'],'006 directory metadata changed')
 hs=hashlib.sha256();hi=hashlib.sha256();pos=changed=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));z=delta_check(x,y,pos,plan['locked_delta_writes']);hs.update(x);hi.update(z)
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   pos+=len(x)
  ck(not b.read(1),'extra output tail')
 ck(hs.hexdigest()==hi.hexdigest()==BASE_SHA and pos==plan['output_size'] and changed==2048,'full delta/inverse identity')
 r.update(unchanged_files=396,limits=LIMITS,runtime_verification='NOT_RUN',baseline_sha256=BASE_SHA,baseline_filesystem_unchanged=True,actual_changed_bytes_from_006=changed,changed_files_from_006=['global_en.group'],inverse_007_to_006_sha256=hi.hexdigest(),all_final_bytes_verified_against_006_plus_locked_blocks=True,locked_native_gate=plan['locked_native_gate'],locked_payload_absolute=plan['locked_payload_absolute'])
 return r

def fault_tests(plan):
 txd,jam,member,members,ps,pe=native.baseline();np=json.loads((A/'write_plan.json').read_bytes());ct=(A/'global_en.txd').read_bytes();cg=(A/'global_en.group').read_bytes();rejects=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError):rejects.append(name)
  else:raise ValueError('Accepted corruption '+name)
 def flip(b,p):return b[:p]+bytes([b[p]^1])+b[p+1:]
 native.verify_final(ct,cg,np)
 for name,p in [('protected_block',ps),('texture_header',ps-8),('sibling_texture',1000)]:
  t=flip(ct,p);j=cg[:member['offset']]+t+cg[member['offset']+len(t):];reject(name,lambda:native.verify_final(t,j,np))
 reject('length',lambda:native.verify_final(ct,cg[:-1],np))
 bad=copy.deepcopy(np);bad['writes'].append(bad['writes'][0]);reject('overlapping_writes',lambda:native.verify_final(ct,cg,bad))
 bad2=copy.deepcopy(np);bad2['writes'][0]['before_hex']='ff'*16;reject('stale_source',lambda:native.verify_final(ct,cg,bad2))
 reject('nonlabel_iso_delta',lambda:delta_check(bytes(32),bytes(31)+b'\1',0,plan['locked_delta_writes']))
 return dict(status='PASS',accepted_valid_candidate=True,rejected=rejects,in_memory_only=True)

def main():
 pins,assets,fs,plan=prepare();print('SOURCE_FIRST_PREPARED',plan['locked_payload_absolute'],flush=True)
 if '--verify' in sys.argv:
  r=verify(TARGET,assets,fs,plan);ck(json.loads(enc(r))==json.loads((B/'verification.json').read_bytes()),'report drift');print(r['output_sha256']);return
 ck(not B.exists(),'build directory collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'space')
 tests=fault_tests(plan);B.mkdir();put(B/'expected_writes.json',enc(plan));put(B/'frozen_pins.json',enc(pins));put(B/'fault_tests.json',enc(tests));put(B/'NON_DISTRIBUTABLE.txt',('\n'.join(LIMITS)+'\n').encode())
 partial=TARGET.with_suffix('.iso.partial');pos=0;hs=hashlib.sha256()
 with prev.old.SOURCE.open('rb') as src,partial.open('xb') as dst:
  while x:=src.read(8*1024*1024):hs.update(x);dst.write(prev.transform(x,pos,plan['writes']));pos+=len(x)
  ck(pos==plan['source_size'] and hs.hexdigest()==plan['source_sha256'],'source hash while copy')
  for ap in plan['appends']:ck(dst.tell()==ap['offset'],'append placement');dst.write(assets[ap['writer']])
  dst.flush();os.fsync(dst.fileno())
 print('VERIFYING_COMPLETE_IMAGE',flush=True);r=verify(partial,assets,fs,plan)
 for p,h in pins.items():ck(fh(R/p)==h,'postbuild pin drift '+p)
 put(B/'verification.json',enc(r));ck(not TARGET.exists(),'target collision');partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=r['output_sha256'],bytes=r['output_size'],verification_sha256=fh(B/'verification.json'),expected_writes_sha256=fh(B/'expected_writes.json'),frozen_pins_sha256=fh(B/'frozen_pins.json'),fault_tests_sha256=fh(B/'fault_tests.json'),runtime='NOT_RUN',independent_final_review='pending',limits=LIMITS)))
 print('PASS_STATIC_DEVELOPMENT_ONLY '+r['output_sha256'],flush=True)
if __name__=='__main__':main()
