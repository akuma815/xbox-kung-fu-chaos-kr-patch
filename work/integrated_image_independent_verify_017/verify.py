import pathlib,json,hashlib,struct,mmap,copy,re,sys,contextlib
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent; R=W.parents[1]
H=lambda x:hashlib.sha256(x).hexdigest()
SS=3478323200; BS=3482644480; NODE=3292424584; V='video/nc_intro_en.wmv'
SH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
BH='bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c'
VH='04a0962b2f8f3140b26b32fb86de6f195a070863fcdcc5324a7e17511689e4fc'
P15=R/'build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso'
B16='9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf'
def ck(x,m):
 if not x:raise ValueError(m)
def j(p):return json.loads(pathlib.Path(p).read_bytes())
def put(n,x):
 with (W/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def fh(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
pins={}
def pin(p,h):
 p=pathlib.Path(p);p=p if p.is_absolute() else R/p
 ck(not any(z in str(p).lower() for z in ['qcow','eeprom','.vhd','xbox_hdd']),'forbidden device')
 if str(p) in pins:ck(pins[str(p)]==h,'pin conflict');return
 ck(fh(p)==h,'pin mismatch '+str(p));pins[str(p)]=h
def freeze(rel,h):
 p=R/rel;pin(p,h)
 entries=j(p)['files'];entries=entries.items() if isinstance(entries,dict) else ((x['path'] if 'path' in x else x['name'],x) for x in entries)
 for n,d in entries:
  q=p.parent/n
  if not q.exists():q=R/n
  pin(q,d['sha256']);ck(q.stat().st_size==d['bytes'],'freeze size')
def fs(m):
 # New iterative parser. No frozen or producer functions imported/executed.
 ck(m[65536:65556]==m[67564:67584]==b'MICROSOFT*XBOX*MEDIA','signature')
 root,sz=struct.unpack('<II',m[65556:65564]);todo=[('',root,sz)];dirs=set();out={};ext=[(65536,67584,'descriptor'),(root*2048,root*2048+(sz+2047)//2048*2048,'root')]
 while todo:
  parent,sec,size=todo.pop();ck((sec,size) not in dirs,'directory cycle');dirs.add((sec,size));base=sec*2048;ck(base+size<=len(m),'directory EOF')
  stack=[(0,None,None)] if size else [];seen=set();nodes=[]
  while stack:
   off,lo,hi=stack.pop();ck(off%4==0 and off not in seen and off+14<=size,'node bounds/cycle');seen.add(off)
   l,r,s,n,a,nl=struct.unpack('<HHIIBB',m[base+off:base+off+14]);ck(nl and off+14+nl<=size,'name bounds');name=m[base+off+14:base+off+14+nl].decode('ascii');key=name.upper()
   ck('/' not in name and '\\' not in name and '\x00' not in name,'name');ck((lo is None or lo<key) and (hi is None or key<hi),'ordering')
   path=parent+'/'+name if parent else name;ck(path not in out,'path duplicate');ck(s*2048+n<=len(m),'file EOF')
   out[path]=dict(sector=s,size=n,attr=a,entry=base+off,left=l,right=r,name=name);nodes.append((off,(off+14+nl+3)//4*4))
   if n:ext.append((s*2048,s*2048+(n+2047)//2048*2048,path))
   if a&16:todo.append((path,s,n))
   if l:stack.append((l*4,lo,key))
   if r:stack.append((r*4,key,hi))
  nodes.sort();ck(all(a[1]<=b[0] for a,b in zip(nodes,nodes[1:])),'node overlap')
 ext.sort();ck(all(a[1]<=b[0] for a,b in zip(ext,ext[1:])),'allocation overlap');return out,ext
def filehash(m,e):
 h=hashlib.sha256();a=e['sector']*2048;z=a+e['size']
 for p in range(a,z,8<<20):h.update(m[p:min(p+(8<<20),z)])
 return h.hexdigest()
def filebytes(m,e):return m[e['sector']*2048:e['sector']*2048+e['size']]
def composition(s,t,ws,apps):
 # Compare every gap and write directly, then inverse-hash each original interval.
 cursor=0;forward=hashlib.sha256();inverse=hashlib.sha256()
 def gap(a,z):
  for p in range(a,z,8<<20):
   e=min(z,p+(8<<20));raw=s[p:e];got=t[p:e];ck(raw==got,'complement');forward.update(got);inverse.update(got)
 for w in ws:
  o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(cursor<=o and a and len(a)==len(b) and o+len(a)<=SS,'write ownership/bounds')
  ck(not(o<3478065152 and o+len(a)>3472615424),'old movie write');ck(not(o<67584 and o+len(a)>32768),'descriptor write')
  gap(cursor,o);ck(s[o:o+len(a)]==a and t[o:o+len(b)]==b,'write bytes');forward.update(b);inverse.update(a);cursor=o+len(a)
 gap(cursor,SS);cursor=SS
 for o,b in apps:
  ck(o==cursor and t[o:o+len(b)]==b,'append bytes/continuity');forward.update(b);cursor+=len(b)
 ck(cursor==len(t),'exact EOF');ck(inverse.hexdigest()==SH,'full inverse source');return forward.hexdigest()

def historical_pin(p,h):
 p=pathlib.Path(p)
 if p.resolve()==P15.resolve():
  ck(h==BH,'historical015 wrong hash')
  if not p.exists():return 'UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN'
 pin(p,h)
 return 'PINNED'

def reconstruct015(s,p):
 # Independent streamed concatenation of immutable-source spans and frozen writer bytes.
 h=hashlib.sha256();cursor=0
 for w in p['writes']:
  o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex'])
  ck(cursor<=o and a and len(a)==len(b) and o+len(a)<=SS,'015 writer overlap/bounds')
  ck(s[o:o+len(a)]==a,'015 original preimage')
  for pos in range(cursor,o,8<<20):h.update(s[pos:min(o,pos+(8<<20))])
  h.update(b);cursor=o+len(a)
 for pos in range(cursor,SS,8<<20):h.update(s[pos:min(SS,pos+(8<<20))])
 cursor=SS
 approval=j(R/'workspace/text/translation/nc_intro_user_approval_001.json')
 for app in p['appends']:
  writer=app['writer']
  if writer=='nc_intro sector padding':raw=bytes(app['size'])
  elif writer==V:raw=(R/approval['development_test_selection']['payload']['path']).read_bytes()
  else:raw=(R/p['selected_inputs'][writer][0]).read_bytes()
  ck(app['offset']==cursor and len(raw)==app['size'] and H(raw)==app['sha256'],'015 append')
  h.update(raw);cursor+=len(raw)
 ck(cursor==p['output_size']==3494893568,'015 reconstructed EOF')
 return h.hexdigest()

def main():
 identity=j(W/'completed_identity.json');target=R/identity['path'];pin(target,identity['sha256']);pin(identity['plan'],identity['plan_sha256']);ck(target.stat().st_size==identity['bytes'],'completed size')
 freeze('work/next_video_source_rebuild_001/PACKAGE_FREEZE.json','a4f556734e72d007e523973e6aaba3c92ed9b2c29e2d841092a7baffb01c8e28')
 freeze('work/integrated_image_independent_verify_015/PACKAGE_FREEZE.json','06eda82a95bd574eab45a45f4ba1834149dd6528f38ecf2bb4b403e8612af208')
 policy=j(R/'work/next_video_source_rebuild_001/RETENTION_POLICY.json')
 for p,h in policy['records'].items():pin(p,h)
 retired=set(policy['retired_paths']);ck(retired==set(j(R/'docs/build_retention_001.json')['deleted_files']) and len(retired)==15,'retention set')
 ck(str(P15) not in retired and not P15.exists(),'unavailable015 distinct from authorized retirement')
 for p,h in j(R/'work/integrated_image_independent_verify_015/pins_before.json').items():
  if p in retired:ck(not pathlib.Path(p).exists(),'retired restored')
  else:historical_pin(p,h)
 freeze('work/integrated_image_independent_verify_016/PACKAGE_FREEZE.json','b7e4fdcddbdd692d013c5eca23d4d49945b402be9303b364a5fdac0d806cc705')
 for p,h in j(R/'work/integrated_image_independent_verify_016/pins_before.json').items():
  if p in retired:ck(not pathlib.Path(p).exists(),'retired restored')
  else:historical_pin(p,h)
 approval=identity['approval'];pin(approval,identity['approval_sha256']);sel=j(R/approval)
 for p,h in sel['independent_evidence'].items():pin(p,h)
 freeze(identity['media_seal'],identity['media_seal_sha256'])
 freeze('work/nc_intro_asf_compatibility_001/PACKAGE_FREEZE.json','29fcc3c415b75b74aece3a2165a6406cf6ece39a455ea00c0302dda714c3d2a3')
 freeze(identity['producer_seal'],identity['producer_seal_sha256'])
 freeze('work/integrated_development_image_017/PREPARATION_v2_FREEZE.json','8250c86bba0c28d07a649032e57a85c4c87e366f509aeb3899bb5b1999ad2c7c')
 pin(sel['payload']['path'],VH);payload=(R/sel['payload']['path']).read_bytes();ck(len(payload)==4281505,'payload length')
 p15=j(R/'build/poc_integrated_1014_015/expected_writes.json');old=j(R/'work/integrated_image_independent_verify_015/verification.json');ws=copy.deepcopy(p15['writes'])
 w=next(x for x in ws if x['offset']==NODE+4);ck(w['before_hex']==struct.pack('<II',1695613,5448871).hex(),'source movie reference');w['after_hex']=struct.pack('<II',BS//2048,len(payload)).hex()
 apps=[]
 for a in p15['appends'][:2]:
  p,h=p15['selected_inputs'][a['writer']];pin(p,h);raw=(R/p).read_bytes();ck(H(raw)==a['sha256'] and len(raw)==a['size'],'adopted append');apps.append((a['offset'],raw))
 apps.extend([(BS,payload),(BS+len(payload),bytes((-len(payload))%2048))]);expected_size=BS+(len(payload)+2047)//2048*2048
 plan=j(R/identity['plan']);ck(len(plan['appends'])==4,'exact append population');ck(plan['writes']==ws and plan['appends'][:2]==p15['appends'][:2] and plan['output_size']==expected_size,'producer plan independently derived agreement')
 for o,raw in apps:ck(any(a['offset']==o and a['size']==len(raw) and a['sha256']==H(raw) for a in plan['appends']),'append metadata')
 source=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';baseline=R/'build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso';pin(source,SH);pin(baseline,B16)
 put('pins_before.json',pins);print('PINS_PASS',len(pins),flush=True)
 with contextlib.ExitStack() as stack:
  maps=[]
  for p in [source,baseline,target]:
   f=stack.enter_context(p.open('rb'));maps.append(stack.enter_context(mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)))
  s,b,t=maps;ck(len(s)==SS and len(b)==3486906368 and len(t)==expected_size,'image lengths')
  for aa,zz in [(0,NODE+4),(NODE+12,BS)]:
   for pos in range(aa,zz,8<<20):ck(t[pos:min(pos+(8<<20),zz)]==b[pos:min(pos+(8<<20),zz)],'016 full prefix complement')
  reconstructed=reconstruct015(s,p15);ck(reconstructed==BH,'full historical015 source reconstruction')
  sha=composition(s,t,ws,apps);ck(sha==identity['sha256'],'independent composition hash');print('COMPOSITION_INVERSE_PASS',flush=True)
  st,se=fs(s);bt,be=fs(b);tt,te=fs(t);expected=copy.deepcopy(bt);expected[V].update(sector=BS//2048,size=len(payload))
  ck(st==old['trees']['source'] and bt==j(R/'work/integrated_image_independent_verify_016/verification.json')['trees']['final016'] and tt==expected,'fresh complete metadata trees');ck(len(tt)==423 and sum(bool(e['attr']&16) for e in tt.values())==23,'tree denominator')
  ck(st[V]['entry']==NODE and st[V]['sector']*2048==3472615424,'source movie geometry')
  ck(s[3472615424:3478065152]==t[3472615424:3478065152],'old movie allocation/slack');ck(s[32768:67584]==t[32768:67584],'descriptors')
  pv=t[32768:34816];ck(pv[:7]==b'\x01CD001\x01' and pv[132:190]==bytes(58) and struct.unpack_from('<I',pv,80)[0]==struct.unpack_from('>I',pv,84)[0]==SS//2048,'ancillary PVD')
  rows=[]
  for n,e in sorted(tt.items()):
   if e['attr']&16:continue
   hs,hb,ht=filehash(s,st[n]),filehash(b,bt[n]),filehash(t,e);ck(ht==(VH if n==V else hb),'all file preserved '+n);rows.append(dict(path=n,source=hs,baseline016=hb,final017=ht))
  ck(len(rows)==400,'400 files');ck(sum(r['source']!=r['final017'] for r in rows)==9,'source changed population')
  ck(filebytes(t,tt[V])==payload,'media audit binding')
  ck(all(a>=0 and z<=len(t) for a,z,n in te),'rounded extent EOF')
  with (W/'reextracted_nc_intro_en.wmv').open('xb') as f:f.write(filebytes(t,tt[V]))
  def inf(m,e):
   raw=filebytes(m,e);ck(raw[:4]==b'JAM1','JAM');count=struct.unpack_from('<I',raw,544)[0]
   for i in range(count):
    o=556+28*i;v=struct.unpack_from('<7I',raw,o);a=o+v[1];name=raw[a:raw.index(0,a)].decode('ascii')
    if name=='strings.inf':return raw[v[2]*2048:v[2]*2048+v[3]]
   raise ValueError('strings missing')
  si=inf(s,st['global_en.group']);bi=inf(b,bt['global_en.group']);ti=inf(t,tt['global_en.group']);ck(bi==ti,'all exact string bytes unchanged')
  parse=lambda raw:dict(re.findall(r'^([A-Za-z0-9_]+)\s*=\s*"(.*)"\r?$',raw[2:].decode('utf-16le'),re.M));ss,ts=parse(si),parse(ti);ck(ss.keys()==ts.keys() and len(ss)==1115 and sum(ss[k]!=ts[k] for k in ss)==1014,'1014 strings')
  put('verification.json',dict(status='PASS_STATIC_DEVELOPMENT_ONLY',sha256=sha,bytes=len(t),source_inverse_sha256=SH,write_count=len(ws),members=rows,trees={'source':st,'baseline016':bt,'final017':tt},extents=te,translation_count=1014,held_count=101,reextracted_video_sha256=VH,media_audit_manifest_sha256=identity['media_seal_sha256'],historical015_reconstruction_sha256=reconstructed,unavailable015='UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN; reason unknown; not authorized retirement',parser='independent iterative XDVDFS parser reused from independent016 review; no producer/frozen parser executed',source_graph='original plus frozen independently verified015 graph with independently derived video reference/payload/pad only',retired_comparisons='15 NOT_RERUN; not regenerated',runtime='NOT_RUN',release_candidate=False,corruption_fix_proven=False))
 print('FILES_STRINGS_MEDIA_PASS; rechecking pins',flush=True)
 for p,h in pins.items():ck(fh(p)==h,'postcheck drift '+p)
 for p in retired:ck(not pathlib.Path(p).exists(),'retired restored after')
 ck(not P15.exists(),'unavailable015 restored');put('pins_after.json',pins);print('ALL_PASS',flush=True)
if __name__=='__main__':main()
