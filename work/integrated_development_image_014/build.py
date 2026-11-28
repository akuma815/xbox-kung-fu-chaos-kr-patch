"""ISO014 source-first four reviewed combat descriptions; create-only outputs."""
import sys,pathlib,json,hashlib,struct,copy,importlib.util,os,shutil,re,ast
sys.dont_write_bytecode=True
if sys.flags.optimize:raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
prev=load('previous013',R/'work/integrated_development_image_013/build.py')
ck,H,fh,enc,put=prev.ck,prev.H,prev.fh,prev.enc,prev.put
core,comp,transform=prev.core,prev.comp,prev.transform
B=R/'build/poc_integrated_1014_014';TARGET=B/'KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_Dev_014.iso'
BASE=prev.TARGET;BASE_SHA='14006435e69fc6d7c171b49171d7665bae2b7feba50e2a302a31cde483518416'
js=prev.js;pin=prev.pin
ALLOW={'global_en:LOCK_COMBAT_'+s for s in ['KILLS','MOJO','WOODEN_MAN','POINTS']}
def parse_inf(b):
 ck(b[:2]==b'\xff\xfe','INF BOM');s=b[2:].decode('utf-16le');header='[strings]\r\n';ck(s.startswith(header),'INF header');offset=2+len(header.encode('utf-16le'));rows=[]
 for line in s[len(header):].splitlines(keepends=True):
  m=re.fullmatch(r'([A-Za-z0-9_]+)( += ")(.*)("\r\n)',line);ck(m is not None,'INF line grammar');raw=line.encode('utf-16le');rows.append(dict(id='global_en:'+m[1],key=m[1],text=m[3],prefix=m[1]+m[2],suffix=m[4],line_offset=offset,line_size=len(raw),raw=raw));offset+=len(raw)
 ck(offset==len(b) and len(rows)==len({r['id'] for r in rows})==1115,'INF denominator');return rows

def selection_guard(entries,smap,glyphs):
 ck(len(entries)==4 and {e['id'] for e in entries}==ALLOW,'exact four supported selection')
 for e in entries:
  r=smap[e['id']];t=e['draft_text'];ck(e['source_text']==r['text'] and e['source_line_sha256']==H(r['raw']),'source binding');ck(re.findall(r'\\.',t)==re.findall(r'\\.',r['text']) and '"' not in t and '\r' not in t and '\n' not in t,'controls');ck(all(ord(c) in glyphs for c in t),'missing glyph');ck(e['draft_text_utf8_sha256']==H(t.encode()),'wording identity');ck(e['selected_for_development_build'] is True and e['selected_for_release_build'] is False and e['runtime']=='NOT_RUN' and e['human_approval']=='not_received','development boundary')

def prepare():
 pins,assets,fs,plan=prev.prepare();pins=dict(pins);assets=dict(assets);plan=copy.deepcopy(plan)
 pin(pins,W/'build.py');pin(pins,BASE,BASE_SHA)
 prev.package(pins,'integrated_development_image_013','PACKAGE_FREEZE.json','9d6ea9d3ef95e3610ab641a30749d8aed90a617763679fe2a388a35ae002c27c',True)
 pin(pins,R/'work/integrated_image_independent_verify_013/PACKAGE_FREEZE.json','07a9719c4355ede548f0e70eb133063401b5f37921c7a781c76363e50ce7b1a2')
 p=R/'workspace/text/translation/combat_lock_development_selection_001.json';pin(pins,p,'daabe2d4c4d26ab7e9f983367a17c911d266481bb7f9f3b385f15464dc9bbead');sel=js(p)
 for k in ['baseline','review','review_freeze']:pin(pins,R/sel[k],sel[k+'_sha256'])
 for p in ['docs/jam_loading_constraints_001.md','work/analysis/jam_loading_constraints_001.json']:pin(pins,R/p)
 cp=R/'workspace/text/reports/draft_worklist_017.json';ap=R/'work/analysis/ui_font_requirements_018.json';pin(pins,cp,'85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8');pin(pins,ap,'a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55');catalog=js(cp);audit=js(ap);routes={e['id']:e for e in audit['entries']}
 e=fs['global_en.group']
 with core.SOURCE.open('rb') as f:f.seek(e['offset']);source=f.read(e['size'])
 oldglobal=assets['global_en.group'];pr=comp.profile(source);orig=comp.jam.parse(source,pr);old=comp.jam.parse(oldglobal,pr);raw=orig['strings.inf']['data'];sr=parse_inf(raw);sm={r['id']:r for r in sr};cr=parse_inf(old['strings.inf']['data']);cm={r['id']:r for r in cr}
 chosen={}
 for e in catalog['records']:
  r=sm[e['id']];ck(e['source_text']==r['text'] and e['source_line_sha256']==H(r['raw']) and e['draft_text']==routes[e['id']]['draft_text'],'catalog source binding')
  pin(pins,R/e['draft_path'],e['draft_sha256']);matches=[x for x in js(R/e['draft_path'])['entries'] if x['id']==e['id']];ck(len(matches)==1 and matches[0]['draft_text']==e['draft_text'],'authored draft')
  if routes[e['id']]['required_font_families']:ck(not routes[e['id']]['unknown_route'],'known route');chosen[e['id']]=e['draft_text']
 ck(len(chosen)==1010,'base selected')
 overrides=js(R/'work/lifeup_term_revision_review_002/development_overrides.json')['entries']
 for e in overrides:ck(chosen[e['id']]==e['old_exact_text'],'override old');chosen[e['id']]=e['new_exact_text']
 generator=load('inf014',R/'work/expanded_text_resources_006/build.py');pin(pins,R/'work/expanded_text_resources_006/build.py')
 baseline,_=generator.recompose(raw,sr,chosen);ck(baseline==old['strings.inf']['data'],'1010 source-first exact013');noop,_=generator.recompose(raw,sr,{});ck(noop==raw,'source no-op')
 abc=old['fe_font_simple.abc']['data'];glyphs={int.from_bytes(abc[i+22:i+24],'little') for i in range(52,len(abc),24)};selection_guard(sel['entries'],sm,glyphs)
 for e in sel['entries']:
  ck(e['id'] not in chosen,'addition only');pin(pins,R/e['draft_path'],e['draft_sha256']);match=next(x for x in catalog['records'] if x['id']==e['id']);ck(all(match[k]==e[k] for k in ['draft_text','wording_id','source_line_sha256']),'unchanged selected draft');chosen[e['id']]=e['draft_text']
 ck(len(chosen)==1014,'1014 selected');held=set(sm)-set(chosen);ck(len(held)==101,'101 held')
 inf,spans=generator.recompose(raw,sr,chosen);ind=raw[:sr[0]['line_offset']]+b''.join((r['prefix']+chosen[r['id']]+r['suffix']).encode('utf-16le') if r['id'] in chosen else r['raw'] for r in sr);ck(ind==inf,'second serializer');nr=parse_inf(inf);nm={r['id']:r for r in nr}
 ck({k for k in sm if nm[k]['raw']!=cm[k]['raw']}==ALLOW,'exact four record delta');ck(all(nm[k]['raw']==sm[k]['raw'] for k in held),'held source exact');ck(all(nm[k]['prefix']==sm[k]['prefix'] and nm[k]['suffix']==sm[k]['suffix'] for k in sm),'protected delimiters');ck(raw[:sr[0]['line_offset']]+b''.join(sm[r['id']]['raw'] for r in nr)==raw,'INF inverse');ck(len(inf)==120158,'INF expected size')
 repl={n:m['data'] for n,m in old.items() if m['data']!=orig[n]['data']};repl['strings.inf']=inf
 result,jw,jb=comp.jam.pack(source,repl,pr);new=comp.jam.parse(result,pr);ck(len(result)==len(oldglobal)==3934208,'no archive growth');ck(all(new[n]['offset']==old[n]['offset'] for n in old),'no member relocation');ck({n for n in old if new[n]['data']!=old[n]['data']}=={'strings.inf'},'all inherited members exact');ck(comp.jam.pack(result,{n:m['data'] for n,m in orig.items()},pr)[0]==source,'source JAM inverse');ck(comp.jam.pack(result,{n:m['data'] for n,m in old.items()},pr)[0]==oldglobal,'013 JAM inverse')
 assets['global_en.group']=result
 for a in plan['appends']:
  if a['writer']=='global_en.group':a['sha256']=H(result)
 plan['selected_inputs']['global_en.group']=[str((W/'global_en.group').relative_to(R)),H(result)];plan['archives']['global_en.group']=dict(source_first=True,source_inverse=True,members=58,writes=jw,body=jb)
 delta=prev.diff(oldglobal,result,'four selected INF records and logical-size/padding',plan['expected_filesystem']['global_en.group']['offset'])
 derived=dict(schema='additive_route_authority_014',base_audit=str(ap.relative_to(R)),base_sha256=fh(ap),selection=sel,selected_ids=sorted(chosen),held_ids=sorted(held),selected_count=1014,held_count=101,drafted_known=1014,drafted_unknown=18,release_eligible=False,human_final_approval=False,runtime='NOT_RUN')
 tests=[]
 def reject(n,es,gg=glyphs):
  try:selection_guard(es,sm,gg)
  except (ValueError,KeyError):tests.append(n);return
  raise ValueError('accepted negative '+n)
 for label,key,val in [('source','source_text','x'),('control','draft_text',sel['entries'][0]['draft_text']+r'\n'),('wording','draft_text_utf8_sha256','0'*64),('release','selected_for_release_build',True)]:
  es=copy.deepcopy(sel['entries']);es[0][key]=val;reject(label,es)
 reject('missingglyph',sel['entries'],set());reject('missing selection',sel['entries'][:-1]);reject('extra selection',sel['entries']+sel['entries'][:1]);es=copy.deepcopy(sel['entries']);es[0]['id']='global_en:UNSUPPORTED';reject('unsupported selection',es)
 layout=dict(old_inf_bytes=120332,new_inf_bytes=len(inf),allocation_bytes=59*2048,old_padding=59*2048-120332,new_padding=59*2048-len(inf),member_offset=new['strings.inf']['offset'],size_field=new['strings.inf']['record']+12,all_member_positions_unchanged=True,archive_bytes=len(result),iso_bytes=plan['output_size'],loader='type0 sequential rounded read; type7 exact logical-size copy; unchanged 59-sector staging; runtime NOT_RUN')
 plan.update(schema='kungfu_iso014_source_composition_v1',baseline_sha256=BASE_SHA,delta014_writes=delta,selection014=derived,layout014=layout,translation_count=1014,held_count=101,human_final_approval=False,release_eligible=False,runtime='NOT_RUN',release_candidate=False)
 plan['inf014']=dict(sha256=H(inf),source_sha256=H(raw),unchanged_records_from013=1111,held_exact_source=101,second_serializer=True,source_inverse=True,negative_tests=tests)
 return pins,assets,fs,plan

def verify(target,assets,fs,plan):
 sourcehash=hashlib.sha256();outHash=hashlib.sha256();inverse=hashlib.sha256();pos=0
 with core.SOURCE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));ck(y==transform(x,pos,plan['writes']),'full original reconstruction/complement');sourcehash.update(x);outHash.update(y);inverse.update(prev.prev.v8.delta(x,y,pos,plan['writes']));pos+=len(x)
  for ap in plan['appends']:
   d=assets[ap['writer']];ck(b.tell()==ap['offset'] and b.read(ap['size'])==d,'append ownership');outHash.update(d)
  ck(not b.read(1) and target.stat().st_size==plan['output_size'],'EOF')
 ck(sourcehash.hexdigest()==inverse.hexdigest()==plan['source_sha256'],'full source inverse')
 tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'filesystem exact013');rows=[];changed=[]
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
 ck(len(rows)==400 and set(changed)=={'global_en.group'},'exact changed files013')
 ih=hashlib.sha256();bh=hashlib.sha256();pos=0
 with BASE.open('rb') as a,target.open('rb') as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));ih.update(prev.prev.v8.delta(x,y,pos,plan['delta014_writes']));bh.update(x);pos+=len(x)
  ck(not b.read(1),'baseline EOF')
 ck(ih.hexdigest()==bh.hexdigest()==BASE_SHA,'full013 inverse/complement')
 e=tree['global_en.group']
 with target.open('rb') as f:f.seek(e['offset']);g=f.read(e['size'])
 members=comp.jam.parse(g,comp.profile(g));ck(H(members['strings.inf']['data'])==plan['inf014']['sha256'],'persisted exact INF');native=comp.natives(members['global_en.txd']['data'])
 for row in plan['fonts013']:
  name=row['name'];ck(H(members[name+'.abc']['data'])==row['abc_sha256'],'persisted ABC');s,z=native[name];t=members['global_en.txd']['data'];ck(t[s:z]==(R/'work/lifeup_added_glyph_001/assets'/name.removeprefix('fe_font_')/(name+'.native_texture.bin')).read_bytes()[24:-12],'persisted native')
 return dict(status='PASS_STATIC_DEVELOPMENT_ONLY',output_sha256=outHash.hexdigest(),output_size=plan['output_size'],source_sha256=sourcehash.hexdigest(),source_inverse_sha256=inverse.hexdigest(),inverse014_to013_sha256=ih.hexdigest(),source_first=True,complete_complement_verified=True,files=400,members=rows,changed_files_from013=changed,filesystem_exact013=True,XBE_exact013=True,movies_exact013=True,SYSTEM_exact013=True,fonts=plan['fonts013'],exits=plan['exits013'],translation_count=1014,held_count=101,human_final_approval=False,release_eligible=False,inf=plan['inf014'],layout=plan['layout014'],runtime='NOT_RUN',release_candidate=False,human_artwork_approval=False,independent_final_review='PENDING')


def main():
 ck(len(sys.argv)==2 and sys.argv[1] in ['--emit','--verify','--prepare'],'explicit mode');pins,assets,fs,plan=prepare();tests=prev.negatives(assets,plan)+plan['inf014']['negative_tests']
 print('LAYOUT_PASS INF -174 bytes; unchanged 59 sectors; all member offsets and image length unchanged',flush=True)
 if sys.argv[1]=='--prepare':
  for n,o in [('expected_writes.json',plan),('input_pins.json',pins),('negative_tests.json',tests)]:put(W/n,enc(o))
  return
 if sys.argv[1]=='--verify':
  ck(js(B/'expected_writes.json')==json.loads(enc(plan)),'persisted plan');v=verify(TARGET,assets,fs,plan);ck(js(B/'verification.json')==v,'report replay');print('READ_ONLY_PASS '+v['output_sha256']);return
 ck(not B.exists(),'output collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+200000000,'space');B.mkdir()
 for n,o in [('expected_writes.json',plan),('frozen_before.json',pins),('negative_tests.json',tests)]:put(B/n,enc(o))
 put(W/'global_en.group',assets['global_en.group']);put(W/'additive_route_authority_014.json',enc(plan['selection014']));put(W/'allocation_plan.json',enc(plan['layout014']));put(W/'strings.inf',comp.jam.parse(assets['global_en.group'],comp.profile(assets['global_en.group']))['strings.inf']['data']);partial=TARGET.with_suffix('.iso.partial');pos=0
 with core.SOURCE.open('rb') as src,partial.open('xb') as dst:
  while x:=src.read(8*1024*1024):dst.write(transform(x,pos,plan['writes']));pos+=len(x)
  for ap in plan['appends']:ck(dst.tell()==ap['offset'],'append placement');dst.write(assets[ap['writer']])
  dst.flush();os.fsync(dst.fileno())
 v=verify(partial,assets,fs,plan);rh=prev.prev.prev.replay_hash(assets,plan);ck(rh==v['output_sha256'],'independent segment reconstruction')
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'input drift');put(B/'frozen_after.json',enc(after));put(B/'verification.json',enc(v));put(B/'reconstruction.json',enc(dict(sha256=rh,match=True,method='separate original segment stream')));partial.rename(TARGET)
 put(B/'manifest.json',enc(dict(artifact=TARGET.name,sha256=rh,bytes=plan['output_size'],runtime='NOT_RUN',release_candidate=False,human_artwork_approval=False,independent_final_review='PENDING')))
 print('CREATED '+rh,flush=True)
if __name__=='__main__':main()
