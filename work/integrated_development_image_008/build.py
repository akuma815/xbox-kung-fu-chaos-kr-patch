"""Create-only ISO008 source-first integration. --verify is strictly read-only."""
import sys,pathlib,json,hashlib,copy,os,shutil,importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('frozen007',R/'work/integrated_development_image_007/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core=prev.prev.old;transform=prev.prev.transform
BASE=prev.TARGET;BASE_SHA='3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f'
B=R/'build/poc_integrated_1010_008';TARGET=B/'KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'
LITERALS=dict(zip(['hud_lights','hud_camera','hud_action','hud_cut','hud_that_a_wrap','hud_1st','hud_2nd','hud_3rd','hud_4th','hud_time_penalty','hud_double_penalty'],['라이트!','카메라!','액션!','컷!','촬영 끝!','1위','2위','3위','4위','벌칙 +3초','벌칙 +6초']))
PINS={
'work/film_banner_native_002_lights_revision/candidate_001/global_en.txd':'077885e5e2b54eefa7af271f9ffa71423e6a199290b2c85dc0cc32ee263ea524',
'work/film_banner_native_002_lights_revision/candidate_001/global_en.group':'38a67b1fa9da219b8632d5cf577602cc8a9821e812bf30c5146f71eab09b85fb',
'work/rank_penalty_native_001/candidate_001/global_en.txd':'ac2c015acfb4b143f1c0a42b06ebdaf041c5c6a742ad714838d43a9d727a9f75',
'work/rank_penalty_native_001/candidate_001/global_en.group':'52b2a684501ce06333e11a382b6c47677e4d2ec23ce3db046fd4e90114f6b280',
'work/film_banner_font_002_lights_revision/development_selection_001.json':'744f3cfc4c72f45661e955f9624d9ecc605b010c6a9030d8dfe9205281b220e1',
'work/rank_penalty_font_001/development_selection_001.json':'6ae63f77af88a847654c221bac3f324c017630e79d2f7713984800f392873001',
'work/rank_penalty_independent_verify_001/verification.json':'d79f64ed66314bfab0b0acb935375a7cefa63737f3bc113da5f17d300caa931e',
'workspace/text/reports/graphics_wording_worklist_008.json':'934294a5cd1ba98411e31dfbb4b020a137513d282ead389e4c511da6e6d37790'}
LIMITS=['Development candidate only; no release or runtime claim.','Runtime NOT_RUN. Independent final ISO review pending.','Film5 and rank/penalty6 visual/codec selections are inherited by exact identity, not newly approved.','Human wording approval covers exactly 라이트! only; no general artwork approval.','Inherited 1010 conditional strings, extended fonts, XBE changes, loading logo and 잠김 remain.','22 unknown routes and105 retained primary strings and all other existing unfinished scopes remain. No transfer/emulator/GUI operations.']
def validate_writes(base,writes,allowed):
 end=0
 for w in sorted(writes,key=lambda w:w['offset']):
  o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex'])
  ck(o>=end and len(a)==len(b)==16 and o+16<=len(base),'overlap/length');ck(o in allowed and allowed[o]==w['writer'],'protected or unregistered write');ck(base[o:o+16]==a and a!=b,'stale source');end=o+16
 return transform(base,0,writes)
def compose(base,mods):
 t,j,m,ms,_=mods[0].baseline();ck(base==j,'actual007 JAM differs');ns=mods[0].natives(t);writes=[];allowed={};gates=[];selected={};pins={};payloads={}
 for mod in mods:
  d=mod.O/'candidate_001';p=json.loads((d/'write_plan.json').read_bytes());ct=(d/'global_en.txd').read_bytes();cg=(d/'global_en.group').read_bytes();out,jam=mod.apply(p);ck(out==ct and jam==cg,'candidate exact replay');gates.append(mod.verify(p,ct,cg));_,j2,m2,ms2,aa=mod.baseline();ck(j2==j and m2==m and ms2==ms,'shared baseline')
  for name,a in aa.items():
   ck(name not in selected,'overlapping asset identity');selected[name]=[a['s'],a['e']];payloads[name]=ct[a['s']:a['e']]
   for n in a['edit']:allowed[m['offset']+a['s']+92+n*16]=name
  for w in p['writes']:
   s,e=ns[w['writer']];o=m['offset']+s+92+w['block']*16;ck(o==w['jam_offset'] and o-m['offset']==w['txd_offset'],'parsed coordinate mismatch');writes.append(dict(writer=w['writer'],offset=o,before_hex=w['before_hex'],after_hex=w['after_hex']))
  for path,h in p['code_sha256'].items():pins[path]=h
  for path in [d/'write_plan.json',mod.P,mod.O/'pipeline.py',d/'verification.json']:pins[path.relative_to(R).as_posix()]=fh(path)
  for rec in p['selection']['assets'].values():pins[rec['path']]=rec['sha256']
 ck(set(selected)==set(LITERALS),'exact eleven names');writes.sort(key=lambda w:w['offset']);combined=validate_writes(base,writes,allowed)
 inv=[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in writes];ck(transform(combined,0,inv)==base,'combined full inverse')
 nt=combined[m['offset']:m['offset']+len(t)];ck(mods[0].natives(nt)==ns and mods[0].parse_jam(combined)==(m,ms),'metadata')
 for name,(s,e) in ns.items():ck(nt[s:e]==(payloads[name] if name in payloads else t[s:e]),'native identity '+name)
 changed=sum(a!=b for a,b in zip(base,combined));ck(len(writes)==4757 and changed==65976 and [g['changed_blocks'] for g in gates]==[3530,1227] and [g['changed_bytes'] for g in gates]==[49297,16679],'verified counts')
 return combined,nt,writes,allowed,pins,dict(blocks=len(writes),changed_bytes=changed,overlap=0,members=len(ms),textures=len(ns),selected_native_sha256={n:H(v) for n,v in payloads.items()},full_inverse_sha256=H(base),gates=gates,all_other_bytes_exact=True)
def prepare():
 for p,h in PINS.items():ck(fh(R/p)==h,'input pin '+p)
 ix=json.loads((R/'workspace/text/reports/graphics_wording_worklist_008.json').read_bytes())
 for name,text in LITERALS.items():
  rows=[x for x in ix['entries'] if x['id'].split(':')[-1]==name];ck(len(rows)==1 and rows[0]['draft_text']==text,'current literal '+name)
 for sp in ['work/film_banner_font_002_lights_revision/development_selection_001.json','work/rank_penalty_font_001/development_selection_001.json']:
  sel=json.loads((R/sp).read_bytes());ck(not sel['human_approval'] and not sel['distribution_eligible'],'development selection');
  for a in sel['selected_artworks']:ck(a.get('text',a.get('literal'))==LITERALS[a['name']],'art selected literal')
 pins,assets,fs,plan=prev.prepare();ck(json.loads(enc(plan))==json.loads((prev.B/'expected_writes.json').read_bytes()),'inherited plan drift');br=prev.verify(BASE,assets,fs,plan);ck(br['output_sha256']==BASE_SHA,'baseline full verify');ck(json.loads(enc(br))==json.loads((prev.B/'verification.json').read_bytes()),'baseline report drift')
 tree=core.iso003.parse_independent(BASE);e=tree['global_en.group']
 with BASE.open('rb') as f:f.seek(e['offset']);base=f.read(e['size'])
 mods=[load('film008',R/'work/film_banner_native_002_lights_revision/pipeline.py'),load('rank008',R/'work/rank_penalty_native_001/pipeline.py')]
 combined,txd,writes,allowed,extra,gate=compose(base,mods)
 print('COMPOSITION_PASS '+str(gate['blocks'])+' blocks '+str(gate['changed_bytes'])+' bytes',flush=True)
 with core.SOURCE.open('rb') as f:f.seek(fs['global_en.group']['offset']);orig=f.read(fs['global_en.group']['size'])
 om=core.jam005.parse(orig,(4096,58));nm=core.jam005.parse(combined,(4096,58));ck(list(om)==list(nm),'58 member identities');repl={n:nm[n]['data'] for n in om if om[n]['data']!=nm[n]['data']};reb,pw,pb=core.jam005.pack(orig,repl,(4096,58));ck(reb==combined,'original source rebuild');inverse,_,_=core.jam005.pack(combined,{n:m['data'] for n,m in om.items()},(4096,58));ck(inverse==orig,'original JAM inverse')
 plan=copy.deepcopy(plan);assets=dict(assets);assets['global_en.group']=combined;ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');ck(ap['offset']==e['offset'] and ap['size']==len(combined),'append geometry');ap['sha256']=H(combined)
 plan.update(schema='kungfu_iso008_source_composition_v1',limits=LIMITS,baseline_sha256=BASE_SHA,baseline_filesystem=tree,hud11_delta_writes=[dict(w,offset=e['offset']+w['offset']) for w in writes],hud11_gate=gate,selected_literals=LITERALS)
 plan['archives']['global_en.group']=dict(members=58,changed=len(repl),preserved=58-len(repl),changed_names=list(repl),source_inverse=True,writes=pw,body=pb)
 plan['selected_inputs']['global_en.group']=['work/integrated_development_image_008/global_en.group',H(combined)]
 end=0
 for w in plan['writes']:
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(end<=w['offset'] and len(a)==len(b) and w['offset']+len(a)<=plan['source_size'],'prefix bounds');end=w['offset']+len(a)
 cursor=plan['source_size']
 for ap in plan['appends']:ck(ap['offset']==cursor and ap['size']==len(assets[ap['writer']]) and ap['sha256']==H(assets[ap['writer']]),'append coverage');cursor+=ap['size']
 ck(cursor==plan['output_size']==3482644480,'whole image size')
 pins.update(PINS);pins.update(extra)
 for p in [W/'build.py',prev.B/'expected_writes.json',prev.B/'verification.json',prev.B/'frozen_pins.json',R/'work/film_banner_independent_verify_002_lights_revision/REPORT.md',R/'work/rank_penalty_independent_verify_001/REPORT.md',R/'work/integrated_image_independent_verify_007/FINAL_REPORT.md']:pins[p.relative_to(R).as_posix()]=fh(p)
 pins[BASE.relative_to(R).as_posix()]=BASE_SHA
 for p,h in pins.items():ck(fh(R/p)==h,'full pin drift '+p)
 return pins,assets,fs,plan,base,combined,txd,writes,allowed

def delta(x,y,pos,writes):
 ck(y==transform(x,pos,writes),'unregistered current delta');z=transform(y,pos,[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in writes]);ck(z==x,'inverse chunk');return z

def verify(target,assets,fs,plan):
 r=core.verify(target,assets,fs,plan);ck(core.iso003.parse_independent(target)==plan['baseline_filesystem'],'baseline metadata');hs=hashlib.sha256();hi=hashlib.sha256();pos=changed=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));z=delta(x,y,pos,plan['hud11_delta_writes']);hs.update(x);hi.update(z)
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   pos+=len(x)
  ck(not b.read(1),'extra tail')
 ck(hs.hexdigest()==hi.hexdigest()==BASE_SHA and pos==plan['output_size'] and changed==65976,'whole inverse identity')
 r.update(unchanged_files=396,limits=LIMITS,runtime_verification='NOT_RUN',baseline_sha256=BASE_SHA,baseline_filesystem_unchanged=True,actual_changed_bytes_from_007=changed,changed_files_from_007=['global_en.group'],inverse_008_to_007_sha256=hi.hexdigest(),all_final_bytes_verified_against_007_plus_hud11_blocks=True,hud11_gate=plan['hud11_gate'])
 return r

def faults(base,combined,writes,allowed):
 rejects=[]
 def reject(n,f):
  try:f()
  except (ValueError,KeyError):rejects.append(n)
  else:raise ValueError('accepted '+n)
 validate_writes(base,writes,allowed)
 reject('overlap',lambda:validate_writes(base,writes+[writes[0]],allowed))
 bad=copy.deepcopy(writes);bad[0]['before_hex']='ff'*16;reject('stale',lambda:validate_writes(base,bad,allowed))
 for n,o in [('header',0),('protected',next(i for i in range(0,len(base)-16,16) if i not in allowed))]:
  w=dict(writer=writes[0]['writer'],offset=o,before_hex=base[o:o+16].hex(),after_hex='ff'*16);reject(n,lambda:validate_writes(base,[w],allowed))
 reject('unregistered',lambda:delta(base,bytes([combined[0]^1])+combined[1:],0,writes))
 reject('length',lambda:delta(base,combined[:-1],0,writes))
 reject('EOF',lambda:delta(base,combined+b'\0',0,writes))
 return dict(status='PASS',valid_accepted=True,rejected=rejects,in_memory_only=True)

def main():
 pins,assets,fs,plan,base,combined,txd,writes,allowed=prepare()
 if '--verify' in sys.argv:
  ck(json.loads((B/'expected_writes.json').read_bytes())==json.loads(enc(plan)),'plan drift');r=verify(TARGET,assets,fs,plan);ck(json.loads((B/'verification.json').read_bytes())==json.loads(enc(r)),'report drift');print('READ_ONLY_PASS '+r['output_sha256']);return
 ck(not B.exists(),'build collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'space');tests=faults(base,combined,writes,allowed)
 put(W/'global_en.group',combined);put(W/'global_en.txd',txd);put(W/'composition_plan.json',enc(dict(writes=writes,gate=plan['hud11_gate'],selected_literals=LITERALS)));B.mkdir()
 for name,obj in [('expected_writes.json',plan),('frozen_pins.json',pins),('fault_tests.json',tests)]:put(B/name,enc(obj))
 put(B/'NON_DISTRIBUTABLE.txt',('\n'.join(LIMITS)+'\n').encode('utf8'));partial=TARGET.with_suffix('.iso.partial');pos=0;hs=hashlib.sha256()
 print('COPY_IMMUTABLE_ORIGINAL',flush=True)
 with core.SOURCE.open('rb') as src,partial.open('xb') as dst:
  while x:=src.read(8*1024*1024):hs.update(x);dst.write(transform(x,pos,plan['writes']));pos+=len(x)
  ck(pos==plan['source_size'] and hs.hexdigest()==plan['source_sha256'],'source copy identity')
  for ap in plan['appends']:ck(dst.tell()==ap['offset'],'append');dst.write(assets[ap['writer']])
  dst.flush();os.fsync(dst.fileno())
 print('VERIFY_COMPLETE_FINAL_IMAGE',flush=True);r=verify(partial,assets,fs,plan)
 for p,h in pins.items():ck(fh(R/p)==h,'postbuild pin drift '+p)
 put(B/'verification.json',enc(r));ck(not TARGET.exists(),'target collision');partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=r['output_sha256'],bytes=r['output_size'],verification_sha256=fh(B/'verification.json'),expected_writes_sha256=fh(B/'expected_writes.json'),frozen_pins_sha256=fh(B/'frozen_pins.json'),fault_tests_sha256=fh(B/'fault_tests.json'),runtime='NOT_RUN',independent_final_review='pending',limits=LIMITS)))
 put(W/'FINAL_REPORT.md',('# ISO008 static development integration\n\nPASS. '+TARGET.name+'\n\nSHA256: '+r['output_sha256']+'\nSize: '+str(r['output_size'])+'\n\nExactly11 selected HUD native payloads;4757 disjoint blocks /65976 changed bytes from ISO007. Every other byte unchanged, full inverse equals ISO007 SHA256. All58 JAM members and all native headers/metadata accounted for. Original-source full prefix/append/slack/EOF verification passed;4 changed files and396 unchanged from original. Source-first original JAM rebuild and inverse passed. Loading logo, locked label, fonts, strings, frontend, XBE/digests retained. All pinned old artifacts/scripts checked before and after. Seven in-memory corruption controls rejected.\n\nCurrent exact literals: '+', '.join(LITERALS.values())+'\n\nIndividual visual and codec reviews inherited by pinned identities; no new art approval. Human approval is exact 라이트! wording only.\n\nRuntime NOT_RUN. Independent final ISO review PENDING. Non-distributable development candidate.\n\nRecheck read-only: python -B work/integrated_development_image_008/build.py --verify\n').encode('utf8'))
 print('PASS_STATIC_DEVELOPMENT_ONLY '+r['output_sha256'],flush=True)
if __name__=='__main__':main()
