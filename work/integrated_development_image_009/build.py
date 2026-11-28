"""Create-only source-first ISO009; --verify never writes."""
import sys,pathlib,json,hashlib,copy,os,shutil,importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('frozen008',R/'work/integrated_development_image_008/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core=prev.core;transform=prev.transform
BASE=prev.TARGET;BASE_SHA='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56'
B=R/'build/poc_integrated_1010_009';TARGET=B/'KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso'
M=R/'work/movie_grade_native_001';REVIEW=R/'work/movie_grade_independent_verify_001'
LITERALS=dict(zip(['hud_colossal_hit','hud_sleeper_hit','hud_breakeven','hud_turkey','hud_straight_to_video'],['\ucd08\ub300\ubc15','\ub73b\ubc16\uc758 \ud765\ud589\uc791','\ubcf8\uc804','\ub9dd\uc791','\ube44\ub514\uc624 \uc9c1\ud589']))
LIMITS=['NON_DISTRIBUTABLE_DEVELOPMENT. Runtime NOT_RUN. No artwork, wording, playthrough or release approval.',
'All prior patches preserved. Only exact lights wording was human approved.',
'Five movie grades are provisional Galmuri11 Bold candidates. Sleeper half-size clearance and green RGB error remain runtime/human gates.',
'ISO008 menu/system-warning observation is not ISO009 or movie-grade runtime evidence.',
'Future authorized runtime must use verified clean copied cache baseline; never blindly reuse populated ISO008 caches.',
'Prior 1010 conditional strings,105 retained strings,22 unknown routes and other unfinished scope remain.']
def readjson(p):return json.loads(p.read_bytes())
def pin(pins,p,h=None):
 key=str(p);v=fh(p);ck(h is None or v==h,'input identity '+key)
 if key in pins:ck(pins[key]==v,'conflicting pin '+key)
 pins[key]=v
def prepare():
 print('VERIFY_INHERITED_SOURCE_GRAPH',flush=True)
 pins,assets,fs,plan,*_=prev.prepare()
 ck(readjson(prev.B/'expected_writes.json')==readjson_bytes(enc(plan)),'008 plan drift')
 br=prev.verify(BASE,assets,fs,plan);ck(br['output_sha256']==BASE_SHA,'008 identity')
 ck(readjson(prev.B/'verification.json')==readjson_bytes(enc(br)),'008 report drift')
 pins={str(R/p):h for p,h in pins.items()}
 pin(pins,REVIEW/'FINAL_REPORT.md','37e1178566e9fcc6bbc086b6a2aa80e35ec89b4d39d10bef9cb369b5b36ba952')
 pin(pins,REVIEW/'evidence_hashes.json','22aa7680607f2d903aed1478dbae979f26fa8e11783562dcc7b5c27fe52de08e')
 for p,h in readjson(REVIEW/'evidence_hashes.json').items():pin(pins,REVIEW/p,h)
 for p,h in readjson(REVIEW/'frozen_before.json').items():pin(pins,pathlib.Path(p),h)
 ck(readjson(REVIEW/'frozen_before.json')==readjson(REVIEW/'frozen_after.json'),'review frozen equality')
 for p in [W/'build.py',M/'FINAL_REPORT.md',M/'selection.json',M/'candidate_001/write_plan.json',prev.B/'manifest.json',prev.B/'verification.json',prev.B/'frozen_pins.json',R/'work/integrated_image_independent_verify_008/FINAL_REPORT.md']:pin(pins,p)
 mod=load('movie009',M/'pipeline.py');sel=readjson(M/'selection.json');mod.check_selection(sel)
 ck({n:v['literal'] for n,v in sel['assets'].items()}==LITERALS and not sel['human_wording_art_release_approval'],'literal/development scope')
 t,base,m,ms,aa=mod.baseline();ck(assets['global_en.group']==base,'actual008 group baseline')
 p=readjson(M/'candidate_001/write_plan.json');txd,combined=mod.apply(p)
 pin(pins,M/'candidate_001/global_en.group','73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084')
 pin(pins,M/'candidate_001/global_en.txd','529de22cfe03209067dcba5a9fb0568f838a66850d2f35e160b7ec64e3bca806')
 ck(combined==(M/'candidate_001/global_en.group').read_bytes() and txd==(M/'candidate_001/global_en.txd').read_bytes(),'candidate replay')
 writes=[];allowed={};ns=mod.natives(t)
 for n,a in aa.items():
  for k in a['edit']:allowed[m['offset']+a['s']+92+k*16]=n
 for w in p['writes']:
  s,e=ns[w['writer']];o=m['offset']+s+92+w['block']*16
  ck(o==w['jam_offset'] and o-m['offset']==w['txd_offset'],'named coordinates')
  writes.append(dict(writer=w['writer'],offset=o,before_hex=w['before_hex'],after_hex=w['after_hex']))
 writes.sort(key=lambda w:w['offset'])
 ck(prev.validate_writes(base,writes,allowed)==combined,'complete group replay')
 ck(len(writes)==3070 and sum(a!=b for a,b in zip(base,combined))==42553,'delta counts')
 ck(transform(combined,0,[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in writes])==base,'full group inverse')
 from PIL import Image
 import numpy as np
 native_results={}
 for n,(s,e) in ns.items():
  ck(txd[s:s+92]==t[s:s+92],'header')
  if n not in LITERALS:ck(txd[s:e]==t[s:e],'protected sibling '+n);continue
  a=aa[n];rgba=mod.decode_bc3(txd[s+92:e],a['w'],a['h'])
  im=Image.open(REVIEW/(n+'_decoded.png')).convert('RGBA');ck(rgba==im.tobytes(),'independent selected decode')
  art=Image.open(R/sel['assets'][n]['path']).convert('RGBA');prepared,_,_,_=mod.art_pixels(art,a)
  ck(np.array_equal(np.frombuffer(rgba,np.uint8).reshape(a['h'],a['w'],4)[:,:,3],prepared[:,:,3]),'exact selected alpha')
  native_results[n]=dict(native_sha256=H(txd[s:e]),rgba_sha256=H(rgba),literal=LITERALS[n])
 tree=core.iso003.parse_independent(BASE);entry=tree['global_en.group']
 with BASE.open('rb') as f:f.seek(entry['offset']);ck(f.read(entry['size'])==base,'named actual008')
 with core.SOURCE.open('rb') as f:f.seek(fs['global_en.group']['offset']);orig=f.read(fs['global_en.group']['size'])
 om=core.jam005.parse(orig,(4096,58));nm=core.jam005.parse(combined,(4096,58));ck(list(om)==list(nm),'member identities')
 repl={n:nm[n]['data'] for n in om if om[n]['data']!=nm[n]['data']}
 reb,pw,pb=core.jam005.pack(orig,repl,(4096,58));ck(reb==combined,'source-first original JAM rebuild')
 inverse,_,_=core.jam005.pack(combined,{n:m['data'] for n,m in om.items()},(4096,58));ck(inverse==orig,'original JAM inverse')
 plan=copy.deepcopy(plan);assets=dict(assets);assets['global_en.group']=combined
 ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');ck(ap['offset']==entry['offset'] and ap['size']==len(combined),'append geometry');ap['sha256']=H(combined)
 plan.update(schema='kungfu_iso009_source_composition_v1',limits=LIMITS,baseline_sha256=BASE_SHA,baseline_filesystem=tree,movie_grade_delta_writes=[dict(w,offset=entry['offset']+w['offset']) for w in writes],movie_grade_native_results=native_results,selected_literals=LITERALS)
 plan['archives']['global_en.group']=dict(members=58,changed=len(repl),preserved=58-len(repl),changed_names=list(repl),source_inverse=True,writes=pw,body=pb)
 plan['selected_inputs']['global_en.group']=['work/integrated_development_image_009/global_en.group',H(combined)]
 end=0
 for w in plan['writes']:
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(end<=w['offset'] and len(a)==len(b) and w['offset']+len(a)<=plan['source_size'],'prefix bounds');end=w['offset']+len(a)
 cursor=plan['source_size']
 for ap in plan['appends']:
  ck(ap['offset']==cursor and ap['offset']%2048==0 and ap['size']%2048==0 and ap['size']==len(assets[ap['writer']]) and ap['sha256']==H(assets[ap['writer']]),'append coverage/alignment');cursor+=ap['size']
 ck(cursor==plan['output_size']==3482644480,'exact size')
 pin(pins,BASE,BASE_SHA);pin(pins,core.SOURCE,plan['source_sha256'])
 for path,h in pins.items():ck(fh(pathlib.Path(path))==h,'before pin '+path)
 return pins,assets,fs,plan,base,combined,txd,writes,allowed,mod
def readjson_bytes(b):return json.loads(b)
def verify(target,assets,fs,plan):
 r=core.verify(target,assets,fs,plan);tree=core.iso003.parse_independent(target);ck(tree==plan['baseline_filesystem'],'all filesystem metadata')
 hs=hashlib.sha256();hi=hashlib.sha256();pos=changed=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));z=prev.delta(x,y,pos,plan['movie_grade_delta_writes']);hs.update(x);hi.update(z)
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   pos+=len(x)
  ck(not b.read(1),'extra EOF')
 ck(hs.hexdigest()==hi.hexdigest()==BASE_SHA and pos==plan['output_size'] and changed==42553,'whole008 inverse')
 changedfiles=[x['path'] for x in r['members'] if x['changed']]
 ck(len(changedfiles)==4 and len(r['members'])==400 and sum(e['kind']=='directory' for e in tree.values())==23,'population')
 r.update(unchanged_files=400-len(changedfiles),limits=LIMITS,runtime_verification='NOT_RUN',baseline_sha256=BASE_SHA,baseline_filesystem_unchanged=True,actual_changed_bytes_from_008=changed,changed_files_from_008=['global_en.group'],inverse_009_to_008_sha256=hi.hexdigest(),all_final_bytes_verified_against_008_plus_movie_grade_blocks=True,movie_grade_native_results=plan['movie_grade_native_results'],unchanged_natives_from_008=68,component_independent_review='work/movie_grade_independent_verify_001/FINAL_REPORT.md',baseline_independent_review='work/integrated_image_independent_verify_008/FINAL_REPORT.md')
 return r
def main():
 pins,assets,fs,plan,base,combined,txd,writes,allowed,mod=prepare()
 if '--verify' in sys.argv:
  ck(readjson(B/'expected_writes.json')==readjson_bytes(enc(plan)),'plan drift');r=verify(TARGET,assets,fs,plan);ck(readjson(B/'verification.json')==readjson_bytes(enc(r)),'report drift')
  for p,h in pins.items():ck(fh(pathlib.Path(p))==h,'recheck pin')
  print('READ_ONLY_PASS '+r['output_sha256'],flush=True);return
 ck(not B.exists(),'build collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'space')
 tests=prev.faults(base,combined,writes,allowed);rejected=[]
 for n,(s,e) in mod.natives(txd).items():
  if n not in LITERALS and rejected:continue
  for label,o in [('native_header',mod.parse_jam(base)[0]['offset']+s)]:
   bad=combined[:o]+bytes([combined[o]^1])+combined[o+1:]
   try:prev.delta(base,bad,0,writes)
   except ValueError:rejected.append(n+':'+label)
   else:raise ValueError('negative accepted')
 tests['additional_headers_and_sibling_rejected']=rejected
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
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'postbuild frozen drift');put(B/'frozen_after.json',enc(after))
 put(B/'verification.json',enc(r));ck(not TARGET.exists(),'target collision');partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=r['output_sha256'],bytes=r['output_size'],classification='NON_DISTRIBUTABLE_DEVELOPMENT',verification_sha256=fh(B/'verification.json'),expected_writes_sha256=fh(B/'expected_writes.json'),frozen_pins_sha256=fh(B/'frozen_pins.json'),fault_tests_sha256=fh(B/'fault_tests.json'),runtime='NOT_RUN',independent_final_review='PENDING_SEPARATE_REVIEW',component_independent_review='work/movie_grade_independent_verify_001/FINAL_REPORT.md',baseline_independent_review='work/integrated_image_independent_verify_008/FINAL_REPORT.md',limits=LIMITS)))
 put(W/'FINAL_REPORT.md',('# ISO009 static development integration\n\nPASS_STATIC_DEVELOPMENT_ONLY\n\n'+str(TARGET.relative_to(R))+'\nSHA256: '+r['output_sha256']+'\nSize: '+str(r['output_size'])+'\n\nExactly five movie-grade natives; 3070 disjoint BC3 blocks / 42553 changed bytes from exact ISO008. Other 68 natives and complete complement remain byte-exact. Full-image inverse equals ISO008. Original-source prefix and both append extents plus exact EOF pass. 400 files / 23 directories; four changed and396 unchanged from original. Full original JAM reconstruction and inverse pass. All current selected native decodes match separate independent review PNGs; all five selected alpha planes exact. Font/cmap/literals/art/recipe/source pins validated. All frozen inputs fully hashed before and after; exact identities preserved.\n\nIndependent passed component review: work/movie_grade_independent_verify_001/FINAL_REPORT.md. Independent passed baseline review: work/integrated_image_independent_verify_008/FINAL_REPORT.md. Inherited producer pending statuses are not treated as independent evidence. Separate final ISO009 independent review PENDING.\n\n'+'\n'.join(LIMITS)+'\n\nRead-only recheck: python -B work/integrated_development_image_009/build.py --verify\n').encode('utf8'))
 print('PASS_STATIC_DEVELOPMENT_ONLY '+r['output_sha256'],flush=True)
if __name__=='__main__':main()
