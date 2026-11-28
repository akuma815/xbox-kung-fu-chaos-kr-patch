"""Source-first cumulative ISO010. Create-only build; --verify is read-only.
Only selected native payloads compose on009; final ISO always starts from immutable original.
"""
import sys,pathlib,json,hashlib,copy,os,shutil,importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('frozen009',R/'work/integrated_development_image_009/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core=prev.core;transform=prev.transform;v8=prev.prev
BASE=prev.TARGET;BASE_SHA='d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd'
B=R/'build/poc_integrated_1010_010';TARGET=B/'KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'
FAMILIES=[('action_hud','001',14,'999f21d10a5fde4cc90ff35516c21442ff12f256a3119a123ee42fd6062b4dcf','088b0d3422e14c39ee401318a89c3e0f1f1be27d0d64fa33a97f3088ad09df10','FINAL_REPORT.md'),('outcome_hud','003',11,'66d3929c9f3eb055393a759704643ccdac00997a5b2016020b8864ae579c0a59','2c397779e04b144a10fe9bf407277ed8a63023f9be998566d613d1fabc6dd048','REPORT.md'),('life_hud','001',10,'c2742184f2c56c98b1287612c6e0ff023da3a831433a2dc81427d6a7542dbae8','8a0aa945bfe4cb0de05f519c2a5e5d096d341fd2b015c68eec762609a46a0fe2','REPORT.md'),('combo_score','001',6,'e1af0b257281bf2c435e319949f6644c8ee232914c340e3f8aa9c1e0e79c6159','de612a31057a82028bc101cfb926b0eaa0b34c05f63206ed7e0f4e16e6c24c69','REPORT.md')]
LIMITS=prev.LIMITS+['ISO010 DEVELOPMENT ONLY. Runtime NOT_RUN; human presentation and release approval PENDING.','Adds action14, outcome11 candidate003, life10, combo6. Does not select LIVES, LIFE UP, DONKEY, praise4, KO, paused title/video or experimental branches/atlases.','All existing009 XBE/text/font/loading/locked/film/grade bytes retained. No new XBE modifications.','Unknown consumers and conditional overlaps remain; static decoded identity is not gameplay evidence. Existing populated HDD cache is not a clean ISO010 baseline.']
def readjson(p):return json.loads(p.read_bytes())
def pin(pins,p,h=None):
 p=pathlib.Path(p);key=str(p);v=fh(p);ck(h is None or v==h,'input identity '+key)
 if key in pins:ck(pins[key]==v,'conflicting pin '+key)
 pins[key]=v

def prepare():
 print('VERIFY_INHERITED_SOURCE_GRAPH',flush=True)
 fixed=readjson(W/'input_pins.json');pins={}
 for p,h in fixed.items():pin(pins,R/p,h)
 ip,assets,fs,plan,*_=prev.prepare()
 ck(readjson(prev.B/'expected_writes.json')==json.loads(enc(plan)),'009 plan drift')
 br=prev.verify(BASE,assets,fs,plan);ck(br['output_sha256']==BASE_SHA,'009 identity')
 ck(readjson(prev.B/'verification.json')==json.loads(enc(br)),'009 report drift')
 for p,h in ip.items():pin(pins,pathlib.Path(p),h)
 pin(pins,W/'build.py');pin(pins,W/'input_pins.json')
 base=assets['global_en.group'];writes=[];allowed={};selected={};payloads={};gates={};literals={};mod=None
 for family,candidate,count,th,jh,report in FAMILIES:
  print('VERIFY_COMPONENT '+family,flush=True)
  M=R/'work'/f'{family}_native_001';d=M/f'candidate_{candidate}';review=R/'work'/f'{family}_independent_verify_001'
  ck('PASS' in (review/report).read_text('utf8'),'independent PASS required')
  pin(pins,M/'final_hashes.json')
  for p,h in readjson(M/'final_hashes.json').items():pin(pins,M/p,h)
  for p in review.rglob('*'):
   if p.is_file():pin(pins,p)
  mod=load('iso010_'+family,M/'pipeline.py');p=readjson(d/'write_plan.json');t,j,m,ms,aa=mod.baseline()
  ck(j==base and len(aa)==count,'shared actual009 baseline/count')
  tx,cg=mod.apply(p);pin(pins,d/'global_en.txd',th);pin(pins,d/'global_en.group',jh)
  ck(tx==(d/'global_en.txd').read_bytes() and cg==(d/'global_en.group').read_bytes(),'exact replay')
  gates[family]=mod.verify(p,tx,cg)
  for path,h in p['code_sha256'].items():pin(pins,R/path,h)
  sel=p['selection'];mod.check_selection(sel)
  for path,h in sel['pins'].items():pin(pins,R/path,h)
  if 'font' in sel:pin(pins,pathlib.Path(sel['font']['path']),sel['font']['sha256'])
  for n,a in aa.items():
   ck(n not in selected,'overlapping native ownership');selected[n]=[a['s'],a['e']];payloads[n]=tx[a['s']:a['e']];literals[n]=sel['assets'][n]['literal']
   rec=sel['assets'][n];pin(pins,R/rec['path'],rec['sha256'])
   for k in a['edit']:
    o=m['offset']+a['s']+92+k*16;ck(o not in allowed,'overlapping allowlist');allowed[o]=n
  ns=mod.natives(t)
  for w in p['writes']:
   s,e=ns[w['writer']];o=m['offset']+s+92+w['block']*16
   ck(o==w['jam_offset'] and o-m['offset']==w['txd_offset'],'named coordinates')
   writes.append(dict(writer=w['writer'],offset=o,before_hex=w['before_hex'],after_hex=w['after_hex']))
 ck(len(selected)==41,'exact41 scope');writes.sort(key=lambda w:w['offset'])
 combined=v8.validate_writes(base,writes,allowed);txd=combined[m['offset']:m['offset']+len(t)]
 ck(len(combined)==3934208 and len(txd)==3607720,'exact lengths')
 ck(transform(combined,0,[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in writes])==base,'full009 group inverse')
 ck(mod.natives(txd)==ns and mod.parse_jam(combined)==(m,ms),'metadata identity')
 nr={}
 for n,(s,e) in ns.items():
  ck(txd[s:s+92]==t[s:s+92],'every native header')
  ck(txd[s:e]==(payloads[n] if n in selected else t[s:e]),'selected/sibling identity '+n)
  nr[n]=dict(selected=n in selected,native_sha256=H(txd[s:e]))
 changed=sum(a!=b for a,b in zip(base,combined))
 ck(len(writes)==sum(x['changed_blocks'] for x in gates.values()) and changed==sum(x['changed_bytes'] for x in gates.values()),'disjoint sum')
 tree=core.iso003.parse_independent(BASE);entry=tree['global_en.group']
 with BASE.open('rb') as f:f.seek(entry['offset']);ck(f.read(entry['size'])==base,'actual named009')
 with core.SOURCE.open('rb') as f:f.seek(fs['global_en.group']['offset']);orig=f.read(fs['global_en.group']['size'])
 om=core.jam005.parse(orig,(4096,58));nm=core.jam005.parse(combined,(4096,58));ck(list(om)==list(nm),'JAM member identities')
 repl={n:nm[n]['data'] for n in om if om[n]['data']!=nm[n]['data']}
 reb,pw,pb=core.jam005.pack(orig,repl,(4096,58));ck(reb==combined,'source-first original JAM rebuild')
 inverse,_,_=core.jam005.pack(combined,{n:m['data'] for n,m in om.items()},(4096,58));ck(inverse==orig,'original JAM inverse')
 plan=copy.deepcopy(plan);assets=dict(assets);assets['global_en.group']=combined
 ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');ck(ap['offset']==entry['offset'] and ap['size']==len(combined),'append geometry');ap['sha256']=H(combined)
 plan.update(schema='kungfu_iso010_source_composition_v1',limits=LIMITS,baseline_sha256=BASE_SHA,baseline_filesystem=tree,hud41_delta_writes=[dict(w,offset=entry['offset']+w['offset']) for w in writes],hud41_allowlist=[dict(offset=o,writer=n,size=16) for o,n in sorted(allowed.items())],hud41_native_results=nr,selected_literals=literals,hud41_gates=gates,hud41_changed_bytes=changed)
 plan['archives']['global_en.group']=dict(members=58,changed=len(repl),preserved=58-len(repl),changed_names=list(repl),source_inverse=True,writes=pw,body=pb)
 plan['selected_inputs']['global_en.group']=['work/integrated_development_image_010/global_en.group',H(combined)]
 end=0
 for w in plan['writes']:
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(end<=w['offset'] and len(a)==len(b) and w['offset']+len(a)<=plan['source_size'],'prefix bounds');end=w['offset']+len(a)
 cursor=plan['source_size']
 for ap in plan['appends']:
  ck(ap['offset']==cursor and ap['offset']%2048==0 and ap['size']%2048==0 and ap['size']==len(assets[ap['writer']]) and ap['sha256']==H(assets[ap['writer']]),'append coverage');cursor+=ap['size']
 ck(cursor==plan['output_size']==3482644480,'exact EOF')
 pin(pins,BASE,BASE_SHA);pin(pins,core.SOURCE,plan['source_sha256'])
 for p,h in pins.items():ck(fh(pathlib.Path(p))==h,'before pin '+p)
 return pins,assets,fs,plan,base,combined,txd,writes,allowed,mod

def verify(target,assets,fs,plan):
 r=core.verify(target,assets,fs,plan);tree=core.iso003.parse_independent(target);ck(tree==plan['baseline_filesystem'],'all filesystem metadata')
 hs=hashlib.sha256();hi=hashlib.sha256();pos=changed=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));z=v8.delta(x,y,pos,plan['hud41_delta_writes']);hs.update(x);hi.update(z)
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   pos+=len(x)
  ck(not b.read(1),'extra EOF')
 ck(hs.hexdigest()==hi.hexdigest()==BASE_SHA and pos==plan['output_size'] and changed==plan['hud41_changed_bytes'],'whole009 inverse')
 changedfiles=[x['path'] for x in r['members'] if x['changed']]
 ck(len(changedfiles)==4 and len(r['members'])==400 and sum(e['kind']=='directory' for e in tree.values())==23,'population')
 r.update(unchanged_files=396,limits=LIMITS,runtime_verification='NOT_RUN',baseline_sha256=BASE_SHA,baseline_filesystem_unchanged=True,actual_changed_bytes_from_009=changed,changed_files_from_009=['global_en.group'],inverse_010_to_009_sha256=hi.hexdigest(),all_final_bytes_verified_against_009_plus_hud41_blocks=True,hud41_native_results=plan['hud41_native_results'],unchanged_natives_from_009=32,new_selected_natives=41,hud41_gates=plan['hud41_gates'])
 return r

def replay_hash(assets,plan):
 # Separate segment-based source-first construction, no transform helper or patched ISO input.
 digest=hashlib.sha256();source_hash=hashlib.sha256();pos=0
 with core.SOURCE.open('rb') as src:
  for w in plan['writes']:
   remain=w['offset']-pos
   while remain:
    b=src.read(min(remain,8*1024*1024));ck(b,'short replay source');source_hash.update(b);digest.update(b);pos+=len(b);remain-=len(b)
   before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);b=src.read(len(before));ck(b==before,'replay expected source');source_hash.update(b);digest.update(after);pos+=len(b)
  while b:=src.read(8*1024*1024):source_hash.update(b);digest.update(b);pos+=len(b)
 ck(pos==plan['source_size'] and source_hash.hexdigest()==plan['source_sha256'],'replay source identity')
 for ap in plan['appends']:ck(pos==ap['offset'],'replay append');digest.update(assets[ap['writer']]);pos+=ap['size']
 ck(pos==plan['output_size'],'replay final length');return digest.hexdigest()

def main():
 pins,assets,fs,plan,base,combined,txd,writes,allowed,mod=prepare()
 if '--verify' in sys.argv:
  ck(readjson(B/'expected_writes.json')==json.loads(enc(plan)),'plan drift');r=verify(TARGET,assets,fs,plan);ck(readjson(B/'verification.json')==json.loads(enc(r)),'report drift')
  ck(replay_hash(assets,plan)==r['output_sha256'],'separate source-first reconstruction')
  for p,h in pins.items():ck(fh(pathlib.Path(p))==h,'recheck pin')
  ck((W/'global_en.group').read_bytes()==combined and (W/'global_en.txd').read_bytes()==txd,'persisted components')
  print('READ_ONLY_PASS '+r['output_sha256'],flush=True);return
 ck(not B.exists(),'build collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'space')
 tests=v8.faults(base,combined,writes,allowed);rejected=[];m,_=mod.parse_jam(base)
 for n,(s,e) in mod.natives(txd).items():
  o=m['offset']+s;bad=combined[:o]+bytes([combined[o]^1])+combined[o+1:]
  try:v8.delta(base,bad,0,writes)
  except ValueError:rejected.append(n+':header_or_sibling')
  else:raise ValueError('negative accepted')
 tests['all73_native_headers_rejected']=rejected
 put(W/'global_en.group',combined);put(W/'global_en.txd',txd);B.mkdir()
 for name,obj in [('expected_writes.json',plan),('frozen_pins.json',pins),('frozen_before.json',pins),('fault_tests.json',tests)]:put(B/name,enc(obj))
 put(B/'NON_DISTRIBUTABLE.txt',('\n'.join(LIMITS)+'\n').encode())
 partial=TARGET.with_suffix('.iso.partial');pos=0;hs=hashlib.sha256()
 print('COPY_IMMUTABLE_ORIGINAL',flush=True)
 with core.SOURCE.open('rb') as src,partial.open('xb') as dst:
  while x:=src.read(8*1024*1024):hs.update(x);dst.write(transform(x,pos,plan['writes']));pos+=len(x)
  ck(pos==plan['source_size'] and hs.hexdigest()==plan['source_sha256'],'source copy identity')
  for ap in plan['appends']:ck(dst.tell()==ap['offset'],'append');dst.write(assets[ap['writer']])
  dst.flush();os.fsync(dst.fileno())
 print('VERIFY_COMPLETE_FINAL_IMAGE',flush=True);r=verify(partial,assets,fs,plan)
 print('SEPARATE_SOURCE_FIRST_RECONSTRUCTION',flush=True);rh=replay_hash(assets,plan);ck(rh==r['output_sha256'],'independent construction equality')
 put(B/'reconstruction.json',enc(dict(method='separate segment-stream source-first reconstruction, not producer transform',sha256=rh,bytes=plan['output_size'],match=True)))
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'postbuild frozen drift');put(B/'frozen_after.json',enc(after))
 put(B/'verification.json',enc(r));ck(not TARGET.exists(),'target collision');partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=r['output_sha256'],bytes=r['output_size'],classification='NON_DISTRIBUTABLE_DEVELOPMENT',verification_sha256=fh(B/'verification.json'),expected_writes_sha256=fh(B/'expected_writes.json'),frozen_pins_sha256=fh(B/'frozen_pins.json'),fault_tests_sha256=fh(B/'fault_tests.json'),runtime='NOT_RUN',independent_final_review='PENDING_SEPARATE_REVIEW',limits=LIMITS)))
 put(W/'FINAL_REPORT.md',('# ISO010 static development integration\n\nPASS_STATIC_DEVELOPMENT_ONLY\n\n'+str(TARGET.relative_to(R))+'\nSHA256: '+r['output_sha256']+'\nSize: '+str(r['output_size'])+'\n\n41 selected natives across four independently passed components. '+str(len(writes))+' disjoint BC3 blocks / '+str(plan['hud41_changed_bytes'])+' changed bytes from exact009. Remaining32 natives and all headers/metadata are exact009. Full-image inverse equals009. Every final byte is explained by the immutable original prefix and two appended extents, with exact EOF.400 files /23 directories; four changed and396 unchanged from original. No XBE difference from009. Complete original JAM rebuild/inverse pass. Separate segment-based source-first reconstruction matches persisted final ISO. All pinned inputs hashed before and after. Component reviews and earlier final009 review are frozen. Separate final010 independent review PENDING.\n\n'+'\n'.join(LIMITS)+'\n\nRead-only recheck: python -B work/integrated_development_image_010/build.py --verify\n').encode('utf8'))
 print('PASS_STATIC_DEVELOPMENT_ONLY '+r['output_sha256'],flush=True)
if __name__=='__main__':main()
