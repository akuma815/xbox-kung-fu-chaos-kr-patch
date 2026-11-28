import pathlib,json
W=pathlib.Path(__file__).resolve().parent
p=W/'build.py';s=p.read_text('utf-8-sig')
s=s.replace("for p in [W/'build.py',W/'composition.py',W/'RUNTIME_CHECKLIST.md']", "for p in [W/'build.py',W/'composition.py',W/'fault_tests.py',W/'RUNTIME_CHECKLIST.md']")
s=s.replace("print('REPLAY_FROZEN011_SOURCE_GRAPH',flush=True)", """package(pins,R/'work/remaining_hud_components_independent_002','COMPONENT_VERIFICATION_FREEZE.json','ec704222e4fbb2ba5235acaaad91fa38d48e2630a749ecd333cee1bd978918d2','files')
 for p,h in js(lp/'input_pins.json').items():pin(pins,pathlib.Path(p),h)
 nd=js(np/'candidate_002/verification.json')
 for p,h in nd['source_pins'].items():pin(pins,R/p,h)
 dd=js(dp/'candidate_001/write_plan.json')
 for rows in [dd['code_sha256'],dd['selection']['pins']]:
  for p,h in rows.items():pin(pins,R/p,h)
 font=dd['selection']['font'];pin(pins,pathlib.Path(font['path']),font['sha256'])
 pin(pins,R/'work/character_name_image_scope_001/REPORT.md')
 print('REPLAY_FROZEN011_SOURCE_GRAPH',flush=True)""")
s=s.replace("result,info=comp.compose(original,baseline,member,selected);results[archive]=info", """result,info=comp.compose(original,baseline,member,selected);results[archive]=info
  bm=comp.jam.parse(baseline,comp.profile(baseline))[member];ns=comp.natives(bm['data'])
  for w in info['delta_writes']:
   native=w['writer'];block=(w['offset']-bm['offset']-ns[native][0]-92)//16
   allowed=(block%32>=2 and block%32<31) if native=='hud_lifeup' else ((block%64>=14 and block%64<50) if native=='hud_donkey' else 256<=block<768)
   ck(allowed,'protected BC3 mask')""")
s=s.replace("hs=hashlib.sha256();ho=hashlib.sha256();pos=0", "hs=hashlib.sha256();ho=hashlib.sha256();hi=hashlib.sha256();pos=0")
s=s.replace("y=b.read(len(x));ck(y==transform(x,pos,plan['writes']),'full source prefix/complement');hs.update(x);ho.update(y);pos+=len(x)", "y=b.read(len(x));z=v8.delta(x,y,pos,plan['writes']);hi.update(z);hs.update(x);ho.update(y);pos+=len(x)")
s=s.replace("ck(hs.hexdigest()==plan['source_sha256'] and pos==plan['source_size'],'source identity')", "ck(hs.hexdigest()==hi.hexdigest()==plan['source_sha256'] and pos==plan['source_size'],'source identity/full inverse')")
s=s.replace("tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'complete filesystem unchanged011');rows=[]", "tree=core.iso003.parse_independent(target);ck(tree==plan['expected_filesystem'],'complete filesystem unchanged011');rows=[];baseline_changes=[]")
s=s.replace("with core.SOURCE.open('rb') as a,target.open('rb') as b:\n  for n,e", "with core.SOURCE.open('rb') as a,target.open('rb') as b,BASE.open('rb') as old:\n  for n,e")
s=s.replace("rows.append(dict(path=n,source_sha256=ha.hexdigest(),output_sha256=hb.hexdigest(),changed=ha.digest()!=hb.digest()))", """old.seek(tree[n]['offset']);hh=hashlib.sha256();left=tree[n]['size']
   while left:
    x=old.read(min(left,8*1024*1024));ck(x,'011 file read');hh.update(x);left-=len(x)
   if hh.digest()!=hb.digest():baseline_changes.append(n)
   rows.append(dict(path=n,source_sha256=ha.hexdigest(),baseline_sha256=hh.hexdigest(),output_sha256=hb.hexdigest(),changed=ha.digest()!=hb.digest()))""")
s=s.replace("inverse=hashlib.sha256();bh=hashlib.sha256();changed=pos=0", "ck(set(baseline_changes)=={'global_en.group',DOJO},'exact two changed011 files');inverse=hashlib.sha256();bh=hashlib.sha256();changed=pos=0")
s=s.replace("source_reconstruction_complete=True,files=400,directories=23,changed_files_from_source=len(assets)", "source_reconstruction_complete=True,inverse_source_prefix_sha256=hi.hexdigest(),original_append_removal_bytes=plan['output_size']-plan['source_size'],files=len(rows),directories=sum(e['kind']=='directory' for e in tree.values()),changed_files_from_source=sum(r['changed'] for r in rows),unchanged_files_from_source=sum(not r['changed'] for r in rows),changed_files_from_011=baseline_changes")
s=s.replace("pins,assets,fs,plan=prepare()", "pins,assets,fs,plan=prepare();fault=load('faults012',W/'fault_tests.py');tests=fault.run(sys.modules[__name__],assets,fs,plan)")
s=s.replace("('input_pins.json',pins)]", "('input_pins.json',pins),('fault_tests.json',tests)]")
s=s.replace("ck(js(B/'expected_writes.json')==json.loads(enc(plan)),'persisted plan');r=verify", "ck(js(B/'expected_writes.json')==json.loads(enc(plan)),'persisted plan');ck(js(B/'fault_tests.json')==tests,'persisted fault tests');r=verify")
s=s.replace("('frozen_before.json',pins)]", "('frozen_before.json',pins),('fault_tests.json',tests)]")
p.write_text(s,encoding='utf-8')
p=W/'RUNTIME_CHECKLIST.md';s=p.read_text('utf-8-sig');s+='''
## Exact static route evidence and first runtime priorities

Source: work/character_name_image_scope_001/REPORT.md, consumer proof items1-7. specialfeatures.fes -> specialcastmenu.fes uses START_GAME_BIO;0x14af03..0x14af44 calls0x1495a0 to set mode6. Each specialcasttext*.fes active A action is IDS_BUTTON_PLAY_FILM with nextscreen=bioload.fes; the synthetic loader is handled at0x147ae4/0x147bde. The selected-player suffix table at0x36cb38 chooses bio_name_*;0x16b340 performs drawable lookup. Update chain0x5cad0->0x5cdd0->0x5cfd0 schedules the animated overlay only below2.2 program units, with thresholds0.4/1.8. These units are not asserted to be seconds.

Actual localized UI labels, unlock/entry conditions and every intermediate loader state remain unknown until observed. Do not invent an on-screen navigation instruction. A representative long name (bio_name_lam or bio_name_nin), ampersand name (bio_name_cho) and short name (bio_name_chi) are initial shared-renderer tests; static product checks cover all nine. These samples cannot alone establish all nine actual runtime routes. Film entry, early overlay, return/re-entry and source/cache identity must be recorded; regular character-selection names or biography prose are insufficient.
''';p.write_text(s,encoding='utf-8')
g=dict(approved_to_emit=True,scope='HUD2_BioNames9',runtime='NOT_RUN',human_artwork_approval=False,authority='Parent explicit emission authorization after all component gates passed',independent_name_review={'work/character_name_independent_verify_001/REPORT.md':'c2ea0ceba06ec30cf8139986b595a042950f8b0c4b56b6327833c3c9a62830d8','work/character_name_independent_verify_001/evidence.json':'cac8c22bf12652db42d234538ffb18d1af48844de275a7c35e6db7c8caecdcf5','work/character_name_independent_verify_001/frozen_manifest.json':'affcfa98cf1b5186623d0e2559c0fac282cda7cf0bcd9aa0fe5ac0e7a28cbdda'})
with (W/'emission_gate.json').open('x',encoding='utf-8') as f:json.dump(g,f,indent=2)
print('Final refinements applied; no image emitted')
