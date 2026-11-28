"""Source-first cumulative ISO011. Create-only build; --verify is read-only.
Only five selected native payloads compose on010; final ISO starts from immutable original.
"""
import sys,pathlib,json,hashlib,copy,os,shutil,importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('frozen010',R/'work/integrated_development_image_010/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core=prev.core;transform=prev.transform;v8=prev.v8
BASE=prev.TARGET;BASE_SHA='3f0fe601244c2db9c489871e7330a2c41cfb7671ef7d5cae879cbcf8c7124a8f'
B=R/'build/poc_integrated_1010_011';TARGET=B/'KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
FAMILIES=[('feedback_hud','001',4,'19dd43e876402f2a4e14b138e604ad9869ea8ecd6fd784828a976034a6fc10da','28543fec27b7f8277343eca5bc9081a81fb340e64b070f02ee42f775fa87a0a5'),('lives_label','002',1,'7f183c8dcdaa1d4980286a32f94955488799c1b339a5282e6b003398b89f7f76','4b5da0e95de800ecddd5ee88055ef163cc6c2af59d1db0942841a5ba29094250')]
LIMITS=['NON_DISTRIBUTABLE_DEVELOPMENT. Runtime NOT_RUN; human artwork and release approval PENDING.',
'ISO011 adds only four feedback natives, LIVES candidate002 literal 목숨 in unchanged numeric-first %dl, and fallback PNG.',
'All prior010 font/text/loading/locked/film/grade/outcome/action/life/combo bytes retained; XBE and source int32/8-sprite constraint unchanged.',
'LIFEUP, DONKEY, KO, native load_error remain original. Native load_error active draw is unresolved. No experimental atlas or subtitle code.',
'Video/ending localization remains separate and unfinished. No whole-localization completion claim.',
'Prior conditional strings,105 retained strings,22 unknown routes and other unfinished scope remain. Populated cache is not a clean011 runtime baseline.']

def readjson(p):return json.loads(p.read_bytes())
def pin(pins,p,h=None):
 p=pathlib.Path(p);key=str(p);v=fh(p);ck(h is None or v==h,'input identity '+key)
 if key in pins:ck(pins[key]==v,'conflicting pin '+key)
 pins[key]=v

def prepare():
 print('VERIFY_INHERITED_SOURCE_GRAPH',flush=True)
 fixed=readjson(W/'input_pins.json');pins={}
 gatespec=readjson(W/'review_gates.json')
 for g in gatespec:ck(g['required_status'] in (R/g['report']).read_text('utf8'),'independent final PASS gate '+g['report'])
 for p,h in fixed.items():pin(pins,R/p,h)
 ip,assets,fs,plan,*_=prev.prepare()
 ck(readjson(prev.B/'expected_writes.json')==json.loads(enc(plan)),'010 plan drift')
 br=prev.verify(BASE,assets,fs,plan);ck(br['output_sha256']==BASE_SHA,'010 identity')
 ck(readjson(prev.B/'verification.json')==json.loads(enc(br)),'010 report drift')
 for p,h in ip.items():pin(pins,pathlib.Path(p),h)
 pin(pins,W/'build.py');pin(pins,W/'input_pins.json');pin(pins,W/'review_gates.json')
 base=assets['global_en.group'];writes=[];allowed={};selected={};payloads={};gates={};literals={};mod=None
 for family,candidate,count,th,jh in FAMILIES:
  print('VERIFY_COMPONENT '+family,flush=True)
  M=R/'work'/f'{family}_native_001';d=M/f'candidate_{candidate}'
  pin(pins,M/'final_hashes.json')
  for p,h in readjson(M/'final_hashes.json').items():pin(pins,M/p,h)
  mod=load('iso010_'+family,M/'pipeline.py');p=readjson(d/'write_plan.json');t,j,m,ms,aa=mod.baseline()
  ck(len(aa)==count,'selected count');bm,bms=mod.parse_jam(base);ck(bm==m and bms==ms,'010 metadata agrees component009');bt=base[m['offset']:m['offset']+len(t)]
  tx,cg=mod.apply(p);pin(pins,d/'global_en.txd',th);pin(pins,d/'global_en.group',jh)
  ck(tx==(d/'global_en.txd').read_bytes() and cg==(d/'global_en.group').read_bytes(),'exact replay')
  gates[family]=mod.verify(p,tx,cg)
  for path,h in p['code_sha256'].items():pin(pins,R/path,h)
  sel=p['selection'];mod.check_selection(sel)
  for path,h in sel['pins'].items():pin(pins,R/path,h)
  if 'font' in sel:pin(pins,pathlib.Path(sel['font']['path']),sel['font']['sha256'])
  for n,a in aa.items():
   ck(bt[a['s']:a['e']]==t[a['s']:a['e']],'selected010 native exact009');ck(n not in selected,'overlapping native ownership');selected[n]=[a['s'],a['e']];payloads[n]=tx[a['s']:a['e']];literals[n]=sel['assets'][n]['literal']
   rec=sel['assets'][n];pin(pins,R/rec['path'],rec['sha256'])
   for k in a['edit']:
    o=m['offset']+a['s']+92+k*16;ck(o not in allowed,'overlapping allowlist');allowed[o]=n
  ns=mod.natives(t)
  for w in p['writes']:
   s,e=ns[w['writer']];o=m['offset']+s+92+w['block']*16
   ck(o==w['jam_offset'] and o-m['offset']==w['txd_offset'],'named coordinates')
   writes.append(dict(writer=w['writer'],offset=o,before_hex=w['before_hex'],after_hex=w['after_hex']))
 ck(len(selected)==5,'exact5 scope');writes.sort(key=lambda w:w['offset'])
 combined=v8.validate_writes(base,writes,allowed);txd=combined[m['offset']:m['offset']+len(t)]
 ck(len(combined)==3934208 and len(txd)==3607720,'exact lengths')
 ck(transform(combined,0,[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in writes])==base,'full010 group inverse')
 ck(mod.natives(txd)==ns and mod.parse_jam(combined)==(m,ms),'metadata identity')
 nr={}
 for n,(s,e) in ns.items():
  ck(txd[s:s+92]==bt[s:s+92],'every native header')
  ck(txd[s:e]==(payloads[n] if n in selected else bt[s:e]),'selected/sibling identity '+n)
  nr[n]=dict(selected=n in selected,native_sha256=H(txd[s:e]))
 changed=sum(a!=b for a,b in zip(base,combined))
 ck(len(writes)==1746 and changed==23291,'selected exact block and byte counts')
 ck(literals['hud_lives']=='\uBAA9\uC228','exact approved LIVES literal')
 ck(len(writes)==sum(x['changed_blocks'] for x in gates.values()) and changed==sum(x['changed_bytes'] for x in gates.values()),'disjoint sum')
 tree=core.iso003.parse_independent(BASE);entry=tree['global_en.group']
 with BASE.open('rb') as f:f.seek(entry['offset']);ck(f.read(entry['size'])==base,'actual named010')
 with core.SOURCE.open('rb') as f:f.seek(fs['global_en.group']['offset']);orig=f.read(fs['global_en.group']['size'])
 om=core.jam005.parse(orig,(4096,58));nm=core.jam005.parse(combined,(4096,58));ck(list(om)==list(nm),'JAM member identities')
 repl={n:nm[n]['data'] for n in om if om[n]['data']!=nm[n]['data']}
 reb,pw,pb=core.jam005.pack(orig,repl,(4096,58));ck(reb==combined,'source-first original JAM rebuild')
 inverse,_,_=core.jam005.pack(combined,{n:m['data'] for n,m in om.items()},(4096,58));ck(inverse==orig,'original JAM inverse')
 plan=copy.deepcopy(plan);assets=dict(assets);assets['global_en.group']=combined
 ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');ck(ap['offset']==entry['offset'] and ap['size']==len(combined),'append geometry');ap['sha256']=H(combined)
 plan.update(schema='kungfu_iso011_source_composition_v1',limits=LIMITS,baseline_sha256=BASE_SHA,baseline_filesystem=tree,hud5_delta_writes=[dict(w,offset=entry['offset']+w['offset']) for w in writes],hud5_allowlist=[dict(offset=o,writer=n,size=16) for o,n in sorted(allowed.items())],hud5_native_results=nr,selected_literals=literals,hud5_gates=gates,hud5_changed_bytes=changed)
 plan['archives']['global_en.group']=dict(members=58,changed=len(repl),preserved=58-len(repl),changed_names=list(repl),source_inverse=True,writes=pw,body=pb)
 plan['selected_inputs']['global_en.group']=['work/integrated_development_image_011/global_en.group',H(combined)]
 # PNG source-first prefix and its one directory-size field. No tail normalization.
 pngpath=R/'work/disc_error_png_candidate_001/load_error_en.png';pin(pins,pngpath,'225801bbe6932d4f002469435f32d73bfe5eb939fc9cd3c2e33b251a8ee05ed2')
 png=pngpath.read_bytes();ck(len(png)==1249,'PNG size');pn=next(n for n in fs if n.endswith('load_error_en.png'));pe=fs[pn]
 ck(pe['offset']==1569959936 and pe['size']==6121 and tree[pn]==pe,'named original/010 PNG')
 pw=[]
 with core.SOURCE.open('rb') as src,BASE.open('rb') as old:
  for o,after in [(1569957896,bytes.fromhex('e1040000')),(pe['offset'],png)]:
   src.seek(o);before=src.read(len(after));old.seek(o);ck(old.read(len(after))==before,'PNG before010 exact source')
   if o==1569957896:ck(before.hex()=='e9170000','directory preimage')
   else:ck(H(before)=='26b9026e31a233a8ace5ab3e7d6c20d85e4e9ea9c1832a7f5ba3bb944f2e8a9b','PNG preimage')
   pw.append(dict(writer=pn,offset=o,before_hex=before.hex(),after_hex=after.hex()))
 assets[pn]=png;plan['writes']=sorted(plan['writes']+pw,key=lambda w:w['offset'])
 plan['delta011_writes']=sorted(plan['hud5_delta_writes']+pw,key=lambda w:w['offset'])
 plan['png_path']=pn;plan['png_writes']=pw;plan['png_protected_residual']=[1569961185,1569966080]
 plan['expected_filesystem']=copy.deepcopy(tree);plan['expected_filesystem'][pn]['size']=1249
 plan['changed_bytes_from_010']=changed+sum(sum(a!=b for a,b in zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) for w in pw)
 plan['selected_inputs'][pn]=[str(pngpath.relative_to(R)),H(png)]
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

def verify_original(target,assets,fs,plan):
 hs=hashlib.sha256();ho=hashlib.sha256();pos=changed=0
 with core.SOURCE.open('rb')as a,target.open('rb')as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));expected=transform(x,pos,plan['writes']);ck(y==expected,'unexpected final prefix/protected write')
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   hs.update(x);ho.update(y);pos+=len(x)
  for ap in plan['appends']:
   data=assets[ap['writer']];ck(b.tell()==ap['offset']and b.read(len(data))==data,'append bytes');ho.update(data)
  ck(not b.read(1),'unexplained tail')
 ck(hs.hexdigest()==plan['source_sha256'] and pos==plan['source_size'],'immutable source hash');ck(target.stat().st_size==plan['output_size'],'final length')
 ff=core.iso003.parse_independent(target);ck(ff.keys()==fs.keys(),'full filesystem population');rows=[]
 with core.SOURCE.open('rb')as a,target.open('rb')as b:
  for name,e in sorted(fs.items()):
   expected=dict(e)
   if name in ['global_en.group','front_end_en.group']:
    ap=next(p for p in plan['appends']if p['writer']==name);expected.update(offset=ap['offset'],sector=ap['offset']//2048,size=ap['size'])
   if name==plan['png_path']:expected['size']=1249
   ck(ff[name]==expected,'filesystem metadata '+name)
   if e['kind']=='directory':continue
   a.seek(e['offset']);b.seek(ff[name]['offset']);ha=hashlib.sha256();hb=hashlib.sha256()
   if name in assets:
    x=a.read(e['size']);y=b.read(ff[name]['size']);ck(y==assets[name],'final extracted replacement');ha.update(x);hb.update(y)
   else:
    left=e['size']
    while left:
     x=a.read(min(left,8*1024*1024));y=b.read(len(x));ck(x and x==y,'unchanged file '+name);ha.update(x);hb.update(y);left-=len(x)
   rows.append({'path':name,'source_sha256':ha.hexdigest(),'output_sha256':hb.hexdigest(),'changed':ha.digest()!=hb.digest()})
 ck(len(rows)==400 and {r['path']for r in rows if r['changed']}==set(assets),'exact changed files')
 return {'status':'PASS_STATIC_DEVELOPMENT_ONLY','source_sha256':hs.hexdigest(),'output_sha256':ho.hexdigest(),'output_size':plan['output_size'],'actual_changed_prefix_bytes':changed,'files':400,'directories':23,'unchanged_files':395,'members':rows,'archives':plan['archives'],'primary_INF_records':1115,'selected_primary':1010,'source_retained':105,'unknown_route_retained':22,'XBE_exact_input_and_15_digests':True,'all_final_bytes_verified_against_immutable_source':True,'author_independent':False,'independent_final_product_review':'pending','limits':LIMITS}

def verify(target,assets,fs,plan):
 r=verify_original(target,assets,fs,plan);tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'exact filesystem metadata')
 hs=hashlib.sha256();hi=hashlib.sha256();pos=changed=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));z=v8.delta(x,y,pos,plan['delta011_writes']);hs.update(x);hi.update(z)
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   pos+=len(x)
  ck(not b.read(1),'extra EOF')
 ck(hs.hexdigest()==hi.hexdigest()==BASE_SHA and pos==plan['output_size'] and changed==plan['changed_bytes_from_010'],'whole010 inverse')
 ck(len([x for x in r['members'] if x['changed']])==5 and len(r['members'])==400,'400 files five changed')
 r.update(limits=LIMITS,runtime_verification='NOT_RUN',baseline_sha256=BASE_SHA,actual_changed_bytes_from_010=changed,changed_files_from_010=['global_en.group',plan['png_path']],inverse_011_to_010_sha256=hi.hexdigest(),all_final_bytes_verified_against_010_plus_exact_writes=True,hud5_native_results=plan['hud5_native_results'],unchanged_natives_from_010=68,new_selected_natives=5,hud5_gates=plan['hud5_gates'],XBE_exact010=True,source_int32_8sprite_constraint_unchanged=True,PNG_residual_protected=True)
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
 extra=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError):extra.append(name)
  else:raise ValueError('negative accepted '+name)
 with BASE.open('rb') as f:
  start=1569957888;f.seek(start);chunk=f.read(8200)
 expected=transform(chunk,start,plan['png_writes'])
 for name,o in [('PNG_signature',1569959936),('PNG_IEND',1569959936+1248),('PNG_old_residual',1569961185),('PNG_sector_padding',1569966057),('PNG_directory_size',1569957896),('PNG_sector_pointer',1569957892)]:
  bad=bytearray(expected);bad[o-start]^=1
  reject(name,lambda bad=bad:v8.delta(chunk,bytes(bad),start,plan['png_writes']))
 reject('missing_PNG_size_write',lambda:v8.delta(chunk,expected,start,[plan['png_writes'][1]]))
 reject('whole009_component_overwrites010',lambda:v8.delta(base,(R/'work/lives_label_native_001/candidate_002/global_en.group').read_bytes(),0,writes))
 tests['targeted011_rejected']=extra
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
 put(W/'FINAL_REPORT.md',('# ISO011 static development integration\n\nPASS_STATIC_DEVELOPMENT_ONLY\n\n'+str(TARGET.relative_to(R))+'\nSHA256: '+r['output_sha256']+'\nSize: '+str(r['output_size'])+'\n\nFive selected natives (four feedback plus LIVES candidate002): 1746 blocks /23291 changed bytes. All68 other native structs retained from010. Source-first original JAM rebuild and full original inverse pass. Numeric-first %dl and all XBE bytes remain010. One1249-byte fallback PNG and its4-byte directory length are changed; residual bytes remain exact original. Fresh XDVDFS:400 files /23 directories,5 changed /395 unchanged from original. Full inverse011 to010 and separate source-first reconstruction pass. Persisted read-only recheck and final independent review are separate gates.\n\n'+'\n'.join(LIMITS)+'\n').encode('utf8'))
 print('PASS_STATIC_DEVELOPMENT_ONLY '+r['output_sha256'],flush=True)
if __name__=='__main__':main()
