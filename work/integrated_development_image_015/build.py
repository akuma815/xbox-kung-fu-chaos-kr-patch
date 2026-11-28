"""Create-only ISO015: immutable source graph + approved first-intro relocation. Run python -B build.py --emit|--verify."""
import sys,pathlib,json,hashlib,struct,copy,importlib.util,os,shutil
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('producer014',R/'work/integrated_development_image_014/build.py')
ind=load('independent014parser',R/'work/integrated_image_independent_verify_014/verify.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core,transform=prev.core,prev.transform
B=R/'build/poc_integrated_1014_015';TARGET=B/'KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso'
BASE=prev.TARGET;BASE_SHA='0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307'
VIDEO='video/nc_intro_en.wmv';PAYLOAD=R/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv'
VHASH='0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39'
APPROVAL=R/'workspace/text/translation/nc_intro_user_approval_001.json';AHASH='38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0'
NODE=3292424584;OLD=3472615424;OLDSIZE=5448871

def guard(plan,assets):
 end=0
 with core.SOURCE.open('rb') as f:
  for w in plan['writes']:
   a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);o=w['offset']
   ck(end<=o and len(a)==len(b) and o+len(a)<=plan['source_size'],'write bounds/overlap/length');f.seek(o);ck(f.read(len(a))==a,'original preimage');end=o+len(a)
 cursor=plan['source_size']
 for a in plan['appends']:
  d=assets[a['writer']];ck(a['offset']==cursor and len(d)==a['size'] and H(d)==a['sha256'],'append continuity/content');cursor+=len(d)
 ck(cursor==plan['output_size'] and cursor%2048==0,'EOF alignment')
 v=plan['expected_filesystem'][VIDEO]
 ck(v['offset']%2048==0 and v['sector']==v['offset']//2048 and 0<v['size']<2**32 and v['sector']<2**32,'uint32 placement')
 ck(v['size']==len(assets[VIDEO])==12248429 and H(assets[VIDEO])==VHASH,'payload size/identity')
 ck(v['offset']==3482644480 and v['offset']+((v['size']+2047)//2048)*2048==cursor,'video capacity')
 ck(plan['delta015_writes']==[dict(writer='nc_intro_en XDVDFS sector and logical size',offset=NODE+4,before_hex=struct.pack('<II',1695613,OLDSIZE).hex(),after_hex=struct.pack('<II',v['sector'],v['size']).hex())],'exact reference writes')
 ck(all(not (w['offset']<OLD+5449728 and w['offset']+len(bytes.fromhex(w['before_hex']))>OLD) for w in plan['writes']),'old video/slack protected')
 for n,e in plan['expected_filesystem'].items():
  if n!=VIDEO:ck(e['offset']+e['size']<=v['offset'] or e['offset']>=cursor,'unique new extent')

def prepare():
 pins,assets,fs,plan=prev.prepare();pins=dict(pins);assets=dict(assets);plan=copy.deepcopy(plan)
 for p,h in [(W/'build.py',None),(BASE,BASE_SHA),(APPROVAL,AHASH),(PAYLOAD,VHASH),(R/'work/integrated_development_image_014/PACKAGE_FREEZE.json','774b8eddabaa2b59eeaf4f94fb8903c3c043f87b19d8d8bea0019797ecb08338'),(R/'work/integrated_image_independent_verify_014/PACKAGE_FREEZE.json','052e2889d5fc099b00bafbf8664630843b0747626f281fe92729ab56ddb7674f')]:prev.pin(pins,p,h)
 approval=prev.js(APPROVAL)
 ck(approval['runtime_status']=='NOT_RUN' and approval['release_candidate'] is False and approval['approved_rendering']['final_korean_wording_approved'] is True,'approval boundary')
 for d in approval['frozen_inputs'].values():prev.pin(pins,R/d['path'],d['sha256']);ck((R/d['path']).stat().st_size==d['bytes'],'frozen input bytes')
 ck(fs[VIDEO]==dict(path=VIDEO,kind='file',sector=1695613,offset=OLD,size=OLDSIZE,attributes=32,directory_entry_offset=NODE),'fixed source profile video')
 ck(len(fs)==423 and sum(e['kind']=='directory' for e in fs.values())==23,'population')
 for n,e in fs.items():
  if n!=VIDEO:ck(e['offset']+e['size']<=OLD or e['offset']>=OLD+5449728,'old extent unique ownership')
 st,sa=ind.fsys(core.SOURCE);bt,ba=ind.fsys(BASE);ck(set(st)==set(bt)==set(fs),'independent population')
 for n in fs:ck(st[n]['sector']*2048==fs[n]['offset'] and st[n]['size']==fs[n]['size'],'independent source geometry')
 with core.SOURCE.open('rb') as f:
  f.seek(OLD);ck(H(f.read(OLDSIZE))=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91','source video identity')
  f.seek(32768);desc=f.read(32768);pvd=desc[:2048];ck(pvd[:7]==b'\x01CD001\x01' and pvd[132:190]==bytes(58),'empty ancillary ISO9660 roots/path fields')
  ck(struct.unpack_from('<I',pvd,80)[0]==struct.unpack_from('>I',pvd,84)[0]==plan['source_size']//2048,'original PVD geometry')
 evidence=R/'work/nc_intro_insertion_preflight_001/loader/evidence.json';prev.pin(pins,evidence);ev=prev.js(evidence);xe=fs['default.xbe']
 with core.SOURCE.open('rb') as sf,BASE.open('rb') as bf:
  for r in ev['ranges']:
   o=r['file_offset'];raw=bytes.fromhex(r['raw_hex']);sf.seek(xe['offset']+o);bf.seek(plan['expected_filesystem']['default.xbe']['offset']+o)
   ck(sf.read(len(raw))==bf.read(len(raw))==assets['default.xbe'][o:o+len(raw)]==raw,'loader source/current range '+r['name'])
  for r in ev['kernel_imports']:
   raw=struct.pack('<I',int(r['raw'],16));o=r['file_offset'];ck(assets['default.xbe'][o:o+4]==raw,'loader import')
 data=PAYLOAD.read_bytes();off=plan['output_size'];pad=(-len(data))%2048
 ck(off==3482644480 and off%2048==0,'inherited EOF')
 w=dict(writer='nc_intro_en XDVDFS sector and logical size',offset=NODE+4,before_hex=struct.pack('<II',1695613,OLDSIZE).hex(),after_hex=struct.pack('<II',off//2048,len(data)).hex())
 plan['writes'].append(w);plan['writes'].sort(key=lambda x:x['offset']);assets[VIDEO]=data;assets['nc_intro sector padding']=bytes(pad)
 plan['appends'] += [dict(writer=VIDEO,offset=off,size=len(data),sha256=H(data)),dict(writer='nc_intro sector padding',offset=off+len(data),size=pad,sha256=H(bytes(pad)))]
 plan['expected_filesystem'][VIDEO].update(sector=off//2048,offset=off,size=len(data))
 plan.update(schema='kungfu_iso015_source_composition_v1',baseline_sha256=BASE_SHA,delta015_writes=[w],output_size=off+len(data)+pad,translation_count=1014,runtime='NOT_RUN',release_candidate=False,release_eligible=False,human_final_approval=False)
 plan['intro015']=dict(approval_sha256=AHASH,payload_sha256=VHASH,logical_bytes=len(data),sector=off//2048,offset=off,padding_bytes=pad,display_cards=9,source_groups=8,old_allocation_untouched=True,loader_ranges_verified=len(ev['ranges']),ancillary_pvd_sha256=H(desc),pvd_sectors=plan['source_size']//2048,consumer='Bounded XDVDFS filename/open/dynamic-size/file-handle read path only; ancillary ISO9660 not normalized; runtime decoder/residency/throughput untested')
 guard(plan,assets)
 tests=prev.prev.negatives(assets,plan)+plan['inf014']['negative_tests']
 def reject(n,p,a=assets):
  try:guard(p,a)
  except (ValueError,KeyError,struct.error):tests.append(n);return
  raise ValueError('negative accepted '+n)
 for label,change in [('duplicate_writer',lambda p:p['writes'].append(p['writes'][-1])),('wrong_reference',lambda p:p['delta015_writes'][0].update(after_hex='00'*8)),('truncated_EOF',lambda p:p.update(output_size=p['output_size']-1)),('bad_append_offset',lambda p:p['appends'][-2].update(offset=off+1))]:
  bad=copy.deepcopy(plan);change(bad);reject(label,bad)
 bad=dict(assets);bad[VIDEO]=data[:-1];reject('truncated_video',plan,bad)
 bad=dict(assets);bad['nc_intro sector padding']=b'X'*pad;reject('nonzero_padding',plan,bad)
 ck(transform(b'noop',0,[])==b'noop','noop');tests.append('no_op_exact')
 return pins,assets,fs,plan,tests

def verify(target,assets,fs,plan):
 guard(plan,assets);hs=hashlib.sha256();ho=hashlib.sha256();inv=hashlib.sha256();bi=hashlib.sha256();pos=0
 with core.SOURCE.open('rb') as sf,target.open('rb') as f,BASE.open('rb') as bf:
  while x:=sf.read(8388608):
   y=f.read(len(x));z=bf.read(len(x));ck(y==transform(x,pos,plan['writes']),'full source complement')
   ck(y==transform(z,pos,plan['delta015_writes']),'full014 complement')
   hs.update(x);ho.update(y);inv.update(prev.prev.prev.v8.delta(x,y,pos,plan['writes']));bi.update(prev.prev.prev.v8.delta(z,y,pos,plan['delta015_writes']));pos+=len(x)
  for a in plan['appends']:
   d=assets[a['writer']];ck(f.tell()==a['offset'] and f.read(a['size'])==d,'exact append/padding');ho.update(d)
   if a['offset']<3482644480:ck(bf.read(len(d))==d,'inherited append014');bi.update(d)
  ck(not f.read(1) and not bf.read(1) and target.stat().st_size==plan['output_size'],'all exact EOF')
 ck(hs.hexdigest()==inv.hexdigest()==plan['source_sha256'] and bi.hexdigest()==BASE_SHA,'full source/014 inverse')
 tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'complete expected filesystem');it,ia=ind.fsys(target);st,sa=ind.fsys(core.SOURCE);bt,ba=ind.fsys(BASE)
 ck(len(it)==423 and sum(bool(x['attr']&16) for x in it.values())==23 and set(it)==set(st)==set(bt),'independent400/23 population')
 rows=[];changed=[]
 with core.SOURCE.open('rb') as sf,target.open('rb') as f,BASE.open('rb') as bf:
  for n,e in sorted(fs.items()):
   t=tree[n];ck(it[n]['sector']*2048==t['offset'] and it[n]['size']==t['size'],'independent geometry')
   if n!=VIDEO:ck(it[n]==bt[n],'all other metadata unchanged')
   if e['kind']=='directory':continue
   hs1=hashlib.sha256();hb=hashlib.sha256();hn=hashlib.sha256();sf.seek(e['offset']);bf.seek(bt[n]['sector']*2048);f.seek(t['offset'])
   for stream,size,h in [(sf,e['size'],hs1),(bf,bt[n]['size'],hb),(f,t['size'],hn)]:
    left=size
    while left:raw=stream.read(min(left,8388608));ck(raw,'asset EOF');h.update(raw);left-=len(raw)
   if n in assets:ck(hn.hexdigest()==H(assets[n]),'reextracted selected asset '+n)
   else:ck(hs1.digest()==hn.digest(),'unchanged source asset '+n)
   if hb.digest()!=hn.digest():changed.append(n)
   rows.append(dict(path=n,source_sha256=hs1.hexdigest(),baseline014_sha256=hb.hexdigest(),output_sha256=hn.hexdigest()))
  ck(changed==[VIDEO] and len(rows)==400,'only additional video file changed')
  f.seek(OLD);sf.seek(OLD);ck(f.read(5449728)==sf.read(5449728),'old allocation preserved')
  f.seek(32768);sf.seek(32768);ck(f.read(32768)==sf.read(32768),'ancillary descriptor untouched')
 return dict(status='PASS_STATIC_DEVELOPMENT_ONLY',output_sha256=ho.hexdigest(),bytes=plan['output_size'],source_sha256=hs.hexdigest(),source_inverse_sha256=inv.hexdigest(),inverse_to014_sha256=bi.hexdigest(),files=400,directories=23,members=rows,changed_from014=changed,full_complement=True,source_first=True,translation_count=1014,intro=plan['intro015'],runtime='NOT_RUN',release_candidate=False,release_eligible=False,human_final_approval=False,independent_final_review='PENDING')

def main():
 ck(len(sys.argv)==2 and sys.argv[1] in ['--emit','--verify'],'explicit mode');pins,assets,fs,plan,tests=prepare();print('PREPARED015',plan['intro015'],flush=True)
 if sys.argv[1]=='--verify':
  ck(prev.js(B/'expected_writes.json')==json.loads(enc(plan)),'plan replay');v=verify(TARGET,assets,fs,plan);ck(prev.js(B/'verification.json')==v,'verification replay');print('READ_ONLY_PASS',v['output_sha256']);return
 ck(not B.exists(),'output collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+200000000,'disk space');B.mkdir()
 for n,o in [('expected_writes.json',plan),('frozen_before.json',pins),('negative_tests.json',tests)]:put(B/n,enc(o))
 partial=TARGET.with_suffix('.iso.partial');pos=0
 with core.SOURCE.open('rb') as sf,partial.open('xb') as f:
  while raw:=sf.read(8388608):f.write(transform(raw,pos,plan['writes']));pos+=len(raw)
  for a in plan['appends']:ck(f.tell()==a['offset'],'append placement');f.write(assets[a['writer']])
  f.flush();os.fsync(f.fileno())
 print('WRITTEN_VERIFYING',flush=True);v=verify(partial,assets,fs,plan)
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'frozen inputs drift');put(B/'frozen_after.json',enc(after));put(B/'verification.json',enc(v));partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=v['output_sha256'],bytes=plan['output_size'],runtime='NOT_RUN',release_candidate=False,distribution=False)))
 print('CREATED',v['output_sha256'],flush=True)
if __name__=='__main__':main()
