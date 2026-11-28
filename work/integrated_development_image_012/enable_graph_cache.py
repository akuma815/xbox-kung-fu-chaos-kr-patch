import pathlib
W=pathlib.Path(__file__).resolve().parent;p=W/'build.py';s=p.read_text('utf-8');s=s.replace('def prepare():','def prepare_uncached():',1)
new='''def prepare():
 """Reuse the completed primary graph only with every frozen dependency revalidated."""
 pins={};cache=W/'PREPARED_GRAPH_FREEZE.json';pin(pins,cache,'dbbace1310efaf302b6e69c0f892c95b028152693ec774d15a24c39b9904e678');c=js(cache)
 print('REVALIDATE_COMPLETED_SOURCE_GRAPH_CACHE',flush=True)
 for rows in [c['files'],c['input_pins']]:
  for p,h in rows.items():pin(pins,pathlib.Path(p),h)
 for p in [W/'build.py',W/'composition.py',W/'fault_tests.py',W/'RUNTIME_CHECKLIST.md']:pin(pins,p)
 lp=R/'work/lifeup_shared_native_001';dp=R/'work/donkey_feedback_native_001';np=R/'work/character_name_native_001'
 for p,h in js(lp/'input_pins.json').items():pin(pins,pathlib.Path(p),h)
 for p,h in js(np/'candidate_002/verification.json')['source_pins'].items():pin(pins,R/p,h)
 dd=js(dp/'candidate_001/write_plan.json')
 for rows in [dd['code_sha256'],dd['selection']['pins']]:
  for p,h in rows.items():pin(pins,R/p,h)
 font=dd['selection']['font'];pin(pins,pathlib.Path(font['path']),font['sha256'])
 package(pins,R/'work/remaining_hud_components_independent_002','COMPONENT_VERIFICATION_FREEZE.json','ec704222e4fbb2ba5235acaaad91fa38d48e2630a749ecd333cee1bd978918d2','files')
 package(pins,R/'work/character_name_independent_verify_001','frozen_manifest.json','affcfa98cf1b5186623d0e2559c0fac282cda7cf0bcd9aa0fe5ac0e7a28cbdda','map')
 pin(pins,R/'work/character_name_image_scope_001/REPORT.md')
 plan=js(W/'prepared/expected_writes.json');fs=core.iso003.parse_independent(core.SOURCE);tree=core.iso003.parse_independent(BASE);ck(tree==plan['expected_filesystem'],'cache current filesystem');assets={}
 end=0
 with core.SOURCE.open('rb') as f:
  for w in plan['writes']:
   o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(end<=o and len(a)==len(b) and o+len(a)<=plan['source_size'],'cached write bounds/overlap');f.seek(o);ck(f.read(len(a))==a,'cached source applicability');end=o+len(a)
  for name,e in fs.items():
   if e['kind']=='directory':continue
   ap=next((a for a in plan['appends'] if a['writer']==name),None)
   if ap:
    path=W/'prepared'/name if name=='global_en.group' else R/plan['selected_inputs'][name][0]
    pin(pins,path,ap['sha256']);d=path.read_bytes();ck(len(d)==ap['size'],'cached append size');assets[name]=d
   else:
    covered=[w for w in plan['writes'] if w['offset']<e['offset']+e['size'] and w['offset']+len(bytes.fromhex(w['before_hex']))>e['offset']]
    if covered or tree[name]['size']!=e['size']:
     f.seek(e['offset']);raw=f.read(e['size']);d=transform(raw,e['offset'],covered)[:tree[name]['size']];assets[name]=d
 ck(len(plan['delta012_writes'])==c['blocks'] and plan['changed_bytes_from_011']==c['changed_bytes_from_011'],'cached scope totals')
 for archive,info in plan['new_native_results'].items():
  e=fs[archive]
  with core.SOURCE.open('rb') as f:f.seek(e['offset']);source=f.read(e['size'])
  baseline=(R/'work/integrated_development_image_011/global_en.group').read_bytes() if archive=='global_en.group' else source
  selected={'hud_lifeup':(lp/'hud_lifeup.native').read_bytes(),'hud_donkey':(dp/'hud_donkey.native').read_bytes()} if archive=='global_en.group' else {x.stem:x.read_bytes() for x in (np/'candidate_002').glob('bio_name_*.native')}
  ck(len(selected)==(2 if archive=='global_en.group' else 9),'cached selected count')
  member='global_en.txd' if archive=='global_en.group' else DN
  out,actual=comp.compose(source,baseline,member,selected);ck(json.loads(enc(actual))==info and out==assets[archive] and out==(W/'prepared'/archive).read_bytes(),'cached full archive/source reconstruction')
  bm=comp.jam.parse(baseline,comp.profile(baseline))[member];ns=comp.natives(bm['data'])
  for w in info['delta_writes']:
   n=w['writer'];block=(w['offset']-bm['offset']-ns[n][0]-92)//16
   allowed=(2<=block%32<31) if n=='hud_lifeup' else ((14<=block%64<50) if n=='hud_donkey' else 256<=block<768)
   ck(allowed,'cached protected BC3 mask')
 cursor=plan['source_size']
 for a in plan['appends']:ck(a['offset']==cursor and a['size']==len(assets[a['writer']]) and H(assets[a['writer']])==a['sha256'],'cached append geometry');cursor+=a['size']
 ck(cursor==plan['output_size']==3482644480,'cached EOF')
 print('CACHE_REVALIDATED 3899 blocks /50259 bytes; all source applicability and assets pass',flush=True)
 return pins,assets,fs,plan

'''
s=s.replace('def verify(target,assets,fs,plan):',new+'def verify(target,assets,fs,plan):')
p.write_text(s,encoding='utf-8')
print('Pinned completed graph cache enabled')
