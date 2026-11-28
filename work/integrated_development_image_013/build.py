"""Cumulative source-first ISO013. No runtime/UI operations. Create-only output."""
import sys,pathlib,json,hashlib,struct,copy,importlib.util,os,shutil
sys.dont_write_bytecode=True
if sys.flags.optimize:raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('previous012',R/'work/integrated_development_image_012/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core,comp,transform=prev.core,prev.comp,prev.transform
B=R/'build/poc_integrated_1010_013';TARGET=B/'KungFuChaos_Integrated1010_HUD64_BioNames9_Exit2_Dev_013.iso'
BASE=prev.TARGET;BASE_SHA='dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4'
def js(p):return json.loads(p.read_bytes())
def pin(pins,p,h=None):prev.pin(pins,p,h)
def package(pins,d,file,h,root_relative=False):
 p=R/'work'/d/file;pin(pins,p,h);v=js(p)
 for name,row in v['files'].items():pin(pins,(R if root_relative else p.parent)/name,row['sha256'] if isinstance(row,dict) else row)
 return v

def apply(raw,ws):
 out=bytearray(raw);end=0
 for w in sorted(ws,key=lambda x:x['offset']):
  o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(end<=o and len(a)==len(b) and o+len(a)<=len(raw),'write bounds/overlap');ck(raw[o:o+len(a)]==a,'write preimage');out[o:o+len(a)]=b;end=o+len(a)
 return bytes(out)
def diff(a,b,writer,base=0):
 ck(len(a)==len(b),'delta length');out=[];i=0
 while i<len(a):
  if a[i]==b[i]:i+=1;continue
  s=i
  while i<len(a) and a[i]!=b[i]:i+=1
  out.append(dict(writer=writer,offset=base+s,before_hex=a[s:i].hex(),after_hex=b[s:i].hex()))
 return out

def prepare():
 pins,assets,fs,plan=prev.prepare();pins=dict(pins);assets=dict(assets);plan=copy.deepcopy(plan)
 pin(pins,W/'build.py');pin(pins,BASE,BASE_SHA)
 package(pins,'integrated_development_image_012','PACKAGE_FREEZE.json','a0277eee03634aa534b9b420dd5e52925425efecc2bb0264e1276ff6419d617c',True)
 pin(pins,R/'work/integrated_image_independent_verify_012/PACKAGE_FREEZE.json','41c61bb02c8687a1b4a80cf08bc5a2477b498044d5bf7c14e155fa6194f1c10f')
 package(pins,'exit_door_native_001','frozen_manifest.json','d55bc5484c40f746b8d68964b3351f3a67ba4228487612b80e394d3e90d2980b')
 pin(pins,R/'work/exit_door_independent_verify_001/manifest.json','71b477efff59436de1bbc4a372dfa473b435a746d249facb02618eda6229b1f5')
 pin(pins,R/'workspace/graphics/translated/exit_sign_development_selection_001.json','e5b9513ebc564aeeb88932ecd2b036118363f104f6a579564ef6643454c2b8b0')
 package(pins,'lifeup_term_revision_review_002','PACKAGE_FREEZE.json','f1c837073440e1f558250cf00c3ccdd961cfbe4ded78059b40e42b485afe68fa')
 package(pins,'lifeup_added_glyph_001','PACKAGE_FREEZE.json','edb71e94f232db5c1c18d11541a39464d0597cf865a16467f501b1525792cc0b')
 pin(pins,R/'workspace/text/translation/lifeup_term_revision_draft_001.json','1732a2d90b39ca9a91f7289a72ea82c03030f6560ece71faa4bc0efbb6dc7c66')
 oldglobal=assets['global_en.group'];e=fs['global_en.group']
 with core.SOURCE.open('rb') as f:f.seek(e['offset']);source=f.read(e['size'])
 pr=comp.profile(source);orig=comp.jam.parse(source,pr);old=comp.jam.parse(oldglobal,pr)
 repl={n:m['data'] for n,m in old.items() if m['data']!=orig[n]['data']}
 inf=(R/'work/lifeup_term_revision_review_002/strings.inf').read_bytes();ck(len(inf)==120332 and H(inf)=='1ed5b87b59763353371f8aa2f4742640e26c390e7be3ea122a3185d48e884a6a','INF identity');ck(sum(a!=b for a,b in zip(inf,old['strings.inf']['data']))==20,'two-ID INF delta');repl['strings.inf']=inf
 txd=old['global_en.txd']['data'];ns=comp.natives(txd);out=bytearray(txd);fontrows=[]
 for family,count in [('simple',998),('ornate',612)]:
  name='fe_font_'+family;p=R/'work/lifeup_added_glyph_001/assets'/family;abc=(p/(name+'.abc')).read_bytes();native=(p/(name+'.native_texture.bin')).read_bytes();s,z=ns[name]
  ck(native[24:-12][:92]==txd[s:s+92] and len(native[24:-12])==z-s,'font native fixed header/length');out[s:z]=native[24:-12];repl[name+'.abc']=abc
  oldabc=old[name+'.abc']['data'];ck(len(abc)==len(oldabc)+24 and struct.unpack_from('<I',abc,24)[0]==count,'ABC growth/count')
  oldrecords={int.from_bytes(oldabc[i+22:i+24],'little'):oldabc[i:i+24] for i in range(52,len(oldabc),24)};newrecords={int.from_bytes(abc[i+22:i+24],'little'):abc[i:i+24] for i in range(52,len(abc),24)}
  ck(set(newrecords)-set(oldrecords)=={0xc99d} and all(newrecords[k]==v for k,v in oldrecords.items()) and abc[:24]==oldabc[:24] and abc[28:52]==oldabc[28:52],'inherited ABC records')
  fontrows.append(dict(name=name,old_bytes=len(oldabc),new_bytes=len(abc),count=count,native_sha256=H(native),abc_sha256=H(abc)))
 repl['global_en.txd']=bytes(out)
 no,_,_=comp.jam.pack(source,{},pr);ck(no==source,'JAM source no-op')
 result,jw,jb=comp.jam.pack(source,repl,pr);new=comp.jam.parse(result,pr)
 ck(len(result)==len(oldglobal),'STOP substantive archive growth requires new plan')
 for n in old:ck(new[n]['offset']==old[n]['offset'],'STOP member relocation requires new plan')
 expected_changed={'strings.inf','global_en.txd','fe_font_simple.abc','fe_font_ornate.abc'}
 ck({n for n in old if old[n]['data']!=new[n]['data']}==expected_changed,'global exact changed members')
 for n in ns:
  a,z=ns[n];ck(bytes(out[a:z])==(R/'work/lifeup_added_glyph_001/assets'/n.removeprefix('fe_font_')/(n+'.native_texture.bin')).read_bytes()[24:-12] if n in ['fe_font_simple','fe_font_ornate'] else bytes(out[a:z])==txd[a:z],'TXD sibling '+n)
 inv,_,_=comp.jam.pack(result,{n:m['data'] for n,m in orig.items()},pr);ck(inv==source,'source JAM inverse')
 inv12,_,_=comp.jam.pack(result,{n:m['data'] for n,m in old.items()},pr);ck(inv12==oldglobal,'012 JAM inverse')
 assets['global_en.group']=result
 for ap in plan['appends']:
  if ap['writer']=='global_en.group':ap['sha256']=H(result)
 plan['selected_inputs']['global_en.group']=[str((W/'global_en.group').relative_to(R)),H(result)]
 plan['archives']['global_en.group']=dict(source_first=True,source_inverse=True,members=len(orig),writes=jw,body=jb)
 delta=diff(oldglobal,result,'global_en.group recomposition',plan['expected_filesystem']['global_en.group']['offset']);exits=[]
 for name,arc in [('sci_exit','scifi.level'),('scics_exit','scifi_closing_scene.level')]:
  path=R/'work/exit_door_native_001/candidate';wp=js(path/(name+'_write_plan.json'));e=fs[arc]
  with core.SOURCE.open('rb') as f:f.seek(e['offset']);raw=f.read(e['size'])
  ck(H(raw)==wp['source_sha256'] and arc not in assets,'exit original applicability')
  ws=[dict(writer=name,offset=w['offset'],before_hex=w['before'],after_hex=w['after']) for w in wp['writes']]
  newraw=apply(raw,ws);ck(newraw==(path/arc).read_bytes() and len(ws)==43 and sum(a!=b for a,b in zip(raw,newraw))==334,'exit exact 43 blocks/334 bytes')
  ck(apply(newraw,[dict(w,before_hex=w['after_hex'],after_hex=w['before_hex']) for w in ws])==raw,'exit inverse')
  assets[arc]=newraw;absolute=[dict(w,offset=e['offset']+w['offset']) for w in ws];plan['writes'].extend(absolute);delta.extend(absolute);exits.append(dict(archive=arc,native=name,sha256=H(newraw),blocks=43,changed_bytes=334))
 plan['writes'].sort(key=lambda w:w['offset']);delta.sort(key=lambda w:w['offset']);end=0
 with core.SOURCE.open('rb') as f:
  for w in plan['writes']:
   o=w['offset'];a=bytes.fromhex(w['before_hex']);ck(end<=o and o+len(a)<=plan['source_size'],'final ownership bounds');f.seek(o);ck(f.read(len(a))==a,'final original preimage');end=o+len(a)
 plan.update(schema='kungfu_iso013_source_composition_v1',baseline_sha256=BASE_SHA,delta013_writes=delta,fonts013=fontrows,exits013=exits,runtime='NOT_RUN',release_candidate=False,human_artwork_approval=False)
 return pins,assets,fs,plan

def verify(target,assets,fs,plan):
 sourcehash=hashlib.sha256();outHash=hashlib.sha256();inverse=hashlib.sha256();pos=0
 with core.SOURCE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));ck(y==transform(x,pos,plan['writes']),'full original reconstruction/complement');sourcehash.update(x);outHash.update(y);inverse.update(prev.v8.delta(x,y,pos,plan['writes']));pos+=len(x)
  for ap in plan['appends']:
   d=assets[ap['writer']];ck(b.tell()==ap['offset'] and b.read(ap['size'])==d,'append ownership');outHash.update(d)
  ck(not b.read(1) and target.stat().st_size==plan['output_size'],'EOF')
 ck(sourcehash.hexdigest()==inverse.hexdigest()==plan['source_sha256'],'full source inverse')
 tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'filesystem exact012');rows=[];changed=[]
 with core.SOURCE.open('rb') as a,target.open('rb') as b,BASE.open('rb') as c:
  for n,e in sorted(fs.items()):
   if e['kind']=='directory':continue
   t=tree[n];a.seek(e['offset']);b.seek(t['offset']);c.seek(t['offset']);hs=hashlib.sha256();ho=hashlib.sha256();hc=hashlib.sha256()
   if n in assets:
    x=a.read(e['size']);y=b.read(t['size']);z=c.read(t['size']);ck(y==assets[n],'persisted selected '+n);hs.update(x);ho.update(y);hc.update(z)
   else:
    left=e['size']
    while left:
     x=a.read(min(left,8*1024*1024));y=b.read(len(x));z=c.read(len(x));ck(x==y==z and x,'unchanged file '+n);hs.update(x);ho.update(y);hc.update(z);left-=len(x)
   if ho.digest()!=hc.digest():changed.append(n)
   rows.append(dict(path=n,source_sha256=hs.hexdigest(),baseline_sha256=hc.hexdigest(),output_sha256=ho.hexdigest()))
 ck(len(rows)==400 and set(changed)=={'global_en.group','scifi.level','scifi_closing_scene.level'},'exact changed files012')
 ih=hashlib.sha256();bh=hashlib.sha256();pos=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));ih.update(prev.v8.delta(x,y,pos,plan['delta013_writes']));bh.update(x);pos+=len(x)
  ck(not b.read(1),'baseline EOF')
 ck(ih.hexdigest()==bh.hexdigest()==BASE_SHA,'full012 inverse/complement')
 e=tree['global_en.group']
 with target.open('rb') as f:f.seek(e['offset']);g=f.read(e['size'])
 members=comp.jam.parse(g,comp.profile(g));native=comp.natives(members['global_en.txd']['data'])
 for row in plan['fonts013']:
  name=row['name'];ck(H(members[name+'.abc']['data'])==row['abc_sha256'],'persisted ABC');s,z=native[name];t=members['global_en.txd']['data'];ck(t[s:z]==(R/'work/lifeup_added_glyph_001/assets'/name.removeprefix('fe_font_')/(name+'.native_texture.bin')).read_bytes()[24:-12],'persisted native')
 return dict(status='PASS_STATIC_DEVELOPMENT_ONLY',output_sha256=outHash.hexdigest(),output_size=plan['output_size'],source_sha256=sourcehash.hexdigest(),source_inverse_sha256=inverse.hexdigest(),inverse013_to012_sha256=ih.hexdigest(),source_first=True,complete_complement_verified=True,files=400,members=rows,changed_files_from012=changed,filesystem_exact012=True,XBE_exact012=True,movies_exact012=True,SYSTEM_exact012=True,fonts=plan['fonts013'],exits=plan['exits013'],translation_count=1010,runtime='NOT_RUN',release_candidate=False,human_artwork_approval=False,independent_final_review='PENDING')

def negatives(assets,plan):
 tests=[]
 def reject(n,fn):
  try:fn()
  except (ValueError,struct.error):tests.append(n);return
  raise ValueError('negative accepted '+n)
 raw=b'01234567';w=dict(offset=2,before_hex=b'23'.hex(),after_hex=b'AB'.hex(),writer='test')
 reject('overlap',lambda:apply(raw,[w,w]));reject('preimage',lambda:apply(b'00234567',[dict(w,offset=0)]));reject('overflow',lambda:apply(raw,[dict(w,offset=8)]));reject('length_change',lambda:apply(raw,[dict(w,after_hex='41')]))
 g=assets['global_en.group'];pr=comp.profile(g)
 for n,o in [('JAM_protected_profile',0),('JAM_member_sector',564),('JAM_total_length',8)]:
  bad=bytearray(g);bad[o]^=1;reject(n,lambda b=bytes(bad):comp.jam.parse(b,pr))
 reject('JAM_truncation',lambda:comp.jam.parse(g[:-1],pr));reject('JAM_unknown_member',lambda:comp.jam.pack(g,{'unowned':b'x'},pr))
 # Full image difference verifier must reject an undeclared mutation.
 reject('outside_write_set',lambda:prev.v8.delta(b'abc',b'axc',0,[]))
 return tests

def main():
 ck(len(sys.argv)==2 and sys.argv[1] in ['--emit','--verify','--prepare'],'explicit mode');pins,assets,fs,plan=prepare();tests=negatives(assets,plan)
 print('LAYOUT_PASS ABC +24 each within independently parsed sequential sector allocations; all member offsets and image length unchanged',flush=True)
 if sys.argv[1]=='--prepare':
  for n,o in [('expected_writes.json',plan),('input_pins.json',pins),('negative_tests.json',tests)]:put(W/n,enc(o))
  return
 if sys.argv[1]=='--verify':
  ck(js(B/'expected_writes.json')==json.loads(enc(plan)),'persisted plan');v=verify(TARGET,assets,fs,plan);ck(js(B/'verification.json')==v,'report replay');print('READ_ONLY_PASS '+v['output_sha256']);return
 ck(not B.exists(),'output collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+200000000,'space');B.mkdir()
 for n,o in [('expected_writes.json',plan),('frozen_before.json',pins),('negative_tests.json',tests)]:put(B/n,enc(o))
 put(W/'global_en.group',assets['global_en.group']);partial=TARGET.with_suffix('.iso.partial');pos=0
 with core.SOURCE.open('rb') as src,partial.open('xb') as dst:
  while x:=src.read(8*1024*1024):dst.write(transform(x,pos,plan['writes']));pos+=len(x)
  for ap in plan['appends']:ck(dst.tell()==ap['offset'],'append placement');dst.write(assets[ap['writer']])
  dst.flush();os.fsync(dst.fileno())
 v=verify(partial,assets,fs,plan);rh=prev.prev.replay_hash(assets,plan);ck(rh==v['output_sha256'],'independent segment reconstruction')
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'input drift');put(B/'frozen_after.json',enc(after));put(B/'verification.json',enc(v));put(B/'reconstruction.json',enc(dict(sha256=rh,match=True,method='separate original segment stream')));partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=rh,bytes=plan['output_size'],runtime='NOT_RUN',release_candidate=False,human_artwork_approval=False,independent_final_review='PENDING')))
 print('CREATED '+rh,flush=True)
if __name__=='__main__':main()
