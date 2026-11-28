"""Independent persisted018 readback; no builder/composer/verifier imported. Read-only inputs."""
import pathlib,json,hashlib,mmap,contextlib,ast,struct,copy,time,sys
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1];CH=4<<20
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def j(p):return json.loads(pathlib.Path(p).read_bytes())
def path(p):
 q=pathlib.Path(p);q=q if q.is_absolute() else R/q
 ck(not any(x in str(q).lower() for x in ('qcow','eeprom','.vhd','xbox_hdd')),'forbidden path')
 return q

def fh(p):
 h=hashlib.sha256()
 with path(p).open('rb') as f:
  for b in iter(lambda:f.read(CH),b''):h.update(b)
 return h.hexdigest()
def main():
 seals={'PLAN.json':'55831a11fb57a12f0a881eaf3a4d85471596dbd0aca8eb6868160bed5d8b6a3d','CHECKS.json':'8202c80398878d90f4188dbff8ac5d49e9671aa868fae16875cd357b93724069','plan.py':'7dd33e4f3f1be98851f738942c2c56231bd0f0f95329a319d660cd5e441d9e71','README.md':'35bbffb28fe4e9a6a628cdf47347021930a5a1094e2ac20f7dee209fa0de6771'}
 pd=R/'work/jambanner_iso_integration_plan_001'
 for n,h in seals.items():ck(fh(pd/n)==h,'plan seal '+n)
 p=j(pd/'PLAN.json');c=j(pd/'CHECKS.json');pins=dict(c['pins']);ck(len(pins)==6008,'historical pins')
 for n,h in seals.items():pins[str(pd/n)]=h
 bd=R/'work/jambanner_iso_builder_001';bs=bd/'PACKAGE_FREEZE.json';ck(fh(bs)=='3ea096f3bfe88cbcb7f538e4a05e8dce2b53c1ed843fbc83d3729e96df326a37','reviewed builder seal');pins[str(bs)]=fh(bs)
 for n,v in j(bs)['files'].items():pins[str(bd/n)]=v['sha256'];ck((bd/n).stat().st_size==v['bytes'],'builder bytes')
 auth=R/'work/jambanner_iso_emission_001/DEVELOPMENT_AUTHORIZATION.json';ck(fh(auth)=='442dd0cda3e5eb8987dfc133f94c394548c924f2c570c065678630ef8f1b78b1','authorization identity');pins[str(auth)]=fh(auth);a=j(auth)
 ck(a['source_message_id']=='Sentinel_fc54ea2a23b881919b3d033f4b24070b','authorization source')
 ck(a['user_authorization_quote']=='\uc790 \uc774\uc81c \ub85c\uceec \uc0ac\uc6a9 \uac00\ub2a5\ud558\ub2c8 \ub2e4\uc2dc \uc9c4\ud589\ud558\uc790','exact supplied user quote')
 ck(a['wording_layout']=='UNAPPROVED' and a['activate'] is False and a['release_eligible'] is False and a['development_only'] is True,'scope not wording approval')
 ck(a['output']==p['proposed_output'] and a['payload_sha256']==p['additional_appends'][0]['sha256'],'exact development scope')
 ck(len(pins)==6020,'full independent pin population')
 target=path(p['proposed_output']);side=j(target.with_suffix('.verification.json'));ck(side['pins_before_and_after']==pins,'sidecar pin map agrees with independently derived pins')
 selection=R/'docs/development_selection_017.json';selection_hash=fh(selection);sel=j(selection);baseline=path('build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso')
 ck(path(sel['artifact'])==baseline and sel['sha256']=='36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4','current017 selection')
 def pincheck(stage):
  for q,h in pins.items():ck(fh(q)==h,stage+' pin '+q)
  ck(fh(selection)==selection_hash,'current selection unchanged')
  ck(len(c['retired_paths'])==15 and all(not path(q).exists() for q in c['retired_paths']),'15 retired remain absent')
  ck(not path('build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso').exists(),'distinct unavailable015 remains absent')
  print(stage+' all6020 pins and selection PASS',flush=True)
 pincheck('PRE')
 graph=j(path(p['base_graph']['path']));ck(fh(p['base_graph']['path'])==p['base_graph']['sha256'],'graph identity')
 writes=sorted(graph['writes']+p['additional_writes'],key=lambda x:x['offset']);ck(len(writes)==5782,'full writes')
 intro=j(path('workspace/text/translation/nc_intro_iso017_development_selection_001.json'));apps=graph['appends']+p['additional_appends'];lineage=[];cursor=p['source']['bytes']
 for ap in apps:
  ck(ap['offset']==cursor,'append ownership');cursor+=ap['size'];n=ap['writer']
  q=None if n.endswith('sector padding') else p['payload_path'] if n==p['target'] else intro['payload']['path'] if n=='video/nc_intro_en.wmv' else graph['selected_inputs'][n][0]
  if q:ck(pins.get(str(path(q)))==ap['sha256'] and fh(q)==ap['sha256'],'exact source-derived append input')
  lineage.append({'writer':n,'path':q,'sha256':ap['sha256'],'bytes':ap['size']})
 ck(cursor==p['output_bytes']==3488116736,'planned EOF')
 parser=path('work/integrated_image_independent_verify_017/verify.py');ck(fh(parser)==pins[str(parser)],'independent parser pin')
 nodes=[n for n in ast.parse(parser.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='fs'];ck(len(nodes)==1,'parser interface');ns={'ck':ck,'struct':struct};exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pinned fs only>','exec'),ns)
 with contextlib.ExitStack() as stack:
  def mapped(q):
   f=stack.enter_context(path(q).open('rb'));return stack.enter_context(mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ))
  s=mapped(p['source']['path']);t=mapped(target);b=mapped(baseline);ss=len(s)
  ck(ss==p['source']['bytes'] and len(t)==p['output_bytes'] and len(b)==3486926848,'actual sizes')
  protected=[(32768,67584),(3472615424,3478065152),tuple(p['original_allocation'])];cursor=0
  for w in writes:
   o=w['offset'];pre=bytes.fromhex(w['before_hex']);post=bytes.fromhex(w['after_hex']);z=o+len(pre)
   ck(cursor<=o<z<=ss and len(pre)==len(post),'single writer');ck(s[o:z]==pre and t[o:z]==post,'actual pre/post bytes');ck(all(z<=lo or o>=hi for lo,hi in protected),'protected writer');cursor=z
  forward=hashlib.sha256();inverse=hashlib.sha256();sourcehash=hashlib.sha256();wi=0
  for start in range(0,ss,CH):
   end=min(start+CH,ss);src=s[start:end];got=t[start:end];expected=bytearray(src);restored=bytearray(got);sourcehash.update(src)
   while wi<len(writes) and writes[wi]['offset']+len(bytes.fromhex(writes[wi]['before_hex']))<=start:wi+=1
   for w in writes[wi:]:
    o=w['offset']
    if o>=end:break
    pre=bytes.fromhex(w['before_hex']);post=bytes.fromhex(w['after_hex']);lo=max(o,start);hi=min(o+len(pre),end)
    expected[lo-start:hi-start]=post[lo-o:hi-o];restored[lo-start:hi-start]=pre[lo-o:hi-o]
   ck(got==expected,'whole source graph/complement');ck(restored==src,'independent inverse chunk');forward.update(got);inverse.update(restored)
  for ap in apps:
   raw=t[ap['offset']:ap['offset']+ap['size']];ck(len(raw)==ap['size'] and H(raw)==ap['sha256'],'persisted appended identity')
   if ap['writer'].endswith('sector padding'):ck(raw==bytes(len(raw)),'exact zero padding')
   forward.update(raw)
  ck(forward.hexdigest()==p['prospective_sha256']=='13944783a12b8dd07b4185a0291ca526a9f6545fe7614ada69fd2fb8ee8cbaeb','actual full output hash');ck(inverse.hexdigest()==sourcehash.hexdigest()==p['source']['sha256'],'full inverse/original hash')
  print('Actual018 full hash, source graph/complement/inverse PASS',flush=True)
  change=p['additional_writes'][0];o=change['offset'];post=bytes.fromhex(change['after_hex']);bh=hashlib.sha256()
  for start in range(0,len(b),CH):
   end=min(start+CH,len(b));raw=b[start:end];bh.update(raw);want=bytearray(raw);lo=max(start,o);hi=min(end,o+len(post))
   if lo<hi:want[lo-start:hi-start]=post[lo-o:hi-o]
   ck(t[start:end]==want,'exact017 prefix except registered8 bytes')
  ck(bh.hexdigest()==pins[str(baseline)],'actual017 hash')
  for lo,hi in protected:ck(t[lo:hi]==s[lo:hi]==b[lo:hi],'original protected allocation')
  tt,ext=ns['fs'](t);bt,bext=ns['fs'](b);expected=copy.deepcopy(bt);expected[p['target']].update(sector=p['additional_appends'][0]['offset']//2048,size=p['additional_appends'][0]['size']);ck(tt==expected and len(tt)==423,'entire metadata tree');ck(all(0<=lo<=hi<=len(t) for lo,hi,n in ext),'rounded extents EOF')
  def memberhash(mm,e):
   h=hashlib.sha256();lo=e['sector']*2048;hi=lo+e['size']
   for off in range(lo,hi,CH):h.update(mm[off:min(off+CH,hi)])
   return h.hexdigest()
  expected_files={x['path']:x['sha256'] for x in c['logical_files']};rows=[]
  for n,e in sorted(tt.items()):
   if e['attr']&16:continue
   got=memberhash(t,e);ck(got==expected_files[n],'logical file '+n)
   if n!=p['target']:ck(got==memberhash(b,bt[n]),'unchanged399 '+n)
   rows.append({'path':n,'sha256':got})
  ck(len(rows)==400,'logical denominator')
  e=tt[p['target']];raw=t[e['sector']*2048:e['sector']*2048+e['size']];audit=j(path('work/jambanner_native_independent_001/result.json'));ck(raw==path(p['payload_path']).read_bytes() and H(raw)==audit['sha256'],'actual reextracted candidate and independent audit binding')
  print('017 prefix,423 entries,400 hashes,399 unchanged and extracted JAM PASS',flush=True)
 pincheck('POST');ck(fh(target)==p['prospective_sha256'],'final target reread')
 report={'status':'PASS_INDEPENDENT_PERSISTED_STATIC_ONLY','output':str(target.relative_to(R)),'bytes':p['output_bytes'],'sha256':p['prospective_sha256'],'source_sha256':sourcehash.hexdigest(),'inverse_sha256':inverse.hexdigest(),'baseline017_sha256':bh.hexdigest(),'registered_writers':len(writes),'full_source_graph_and_complement':True,'exact017_prefix_except_registered8_bytes':True,'protected_allocations_unchanged':True,'append_zero_padding_and_exact_EOF':True,'entries':423,'logical_files':rows,'unchanged_logical_files':399,'actual_extracted_JAM_sha256':H(raw),'lineage':lineage,'input_pins_pre_and_post':pins,'current017_selection_pre_and_post_sha256':selection_hash,'authorization_record_sha256':pins[str(auth)],'authorization_interpretation':'Parent-authorized separate file-only development artifact under continuing task. Supplied user quote and record match; no wording approval inferred.','wording_layout':'UNAPPROVED','selected':False,'runtime':'NOT_RUN','release_eligible':False,'remaining':['Broader loader reference coverage remains unproven.','Exact-image native hold/fade/audio-drain/natural transition/skip/re-entry and nc_intro regression not run.'],'verifier_sha256':fh(__file__)}
 with (W/'VERIFICATION.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2)
 print('FINAL PASS independent persisted readback',flush=True)
if __name__=='__main__':main()
