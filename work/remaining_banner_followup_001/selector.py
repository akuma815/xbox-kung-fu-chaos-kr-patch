import pathlib,json,hashlib,struct,ast,mmap
O=pathlib.Path(__file__).parent;P=O.parents[1]
def h(b):return hashlib.sha256(b).hexdigest()
def ck(v,s):
 if not v:raise ValueError(s)
def save(n,d):(O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
old=json.loads((P/'work/extra_text_consumers_001/secondary/machine_evidence.json').read_text())
source=(P/'extracted/disc/default.xbe').read_bytes();assert h(source)==old['source_xbe_sha256']
code=(P/'work/integrated_image_independent_verify_015/verify_v2.py').read_bytes();freeze=json.loads((P/'work/integrated_image_independent_verify_015/PACKAGE_FREEZE.json').read_bytes());assert h(code)==freeze['files']['verify_v2.py']['sha256']
node=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=='filesystem');ns={'ck':ck,'struct':struct};exec(compile(ast.Module(body=[node],type_ignores=[]),'<pinned pure parser>','exec'),ns)
p=P/'build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
 tree,_=ns['filesystem'](b)
 def read(name):e=tree[name];return b[e['sector']*2048:e['sector']*2048+e['size']]
 x=read('default.xbe');out=[]
 for r in old['regions']:
  at=r['file_offset'];raw=bytes.fromhex(r['original_hex']);assert source[at:at+len(raw)]==raw;got=x[at:at+len(raw)];out.append({'name':r['name'],'va':r['va'],'file_offset':at,'bytes':len(raw),'source_sha256':h(raw),'iso017_sha256':h(got),'identical':got==raw})
 assert all(a['identical'] for a in out)
 u=lambda o:struct.unpack_from('<I',source,o)[0];ss=[struct.unpack_from('<9I',source,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v):s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
 data=[]
 for v,n in [(0x174db8,16),(0x34f924,24)]+[(int(v,16),len(s.encode())+1) for v,s in old['strings'].items()]:
  a=off(v);assert source[a:a+n]==x[a:a+n];data.append({'va':hex(v),'file_offset':a,'hex':x[a:a+n].hex(),'identical':True})
 groups=[]
 for name in ['front_end_en.group','front_end_ja.group','global_en.group','global_de.group','global_fr.group']:
  bb=read(name);groups.append({'path':name,'entry':tree[name],'sha256':h(bb),'matches_extracted_original':bb==(P/'extracted/disc'/name).read_bytes()})
 assert 'global_ja.group' not in tree
 ja=read('front_end_ja.group');assert ja==(P/'extracted/disc/front_end_ja.group').read_bytes()
 en=read('front_end_en.group')
 fes=[]
 for lang,g in [('en',en),('ja',ja)]:
  for name in (['devmicrosoft.fes','devjam.fes'] if lang=='en' else ['devjam.fes','japanwarn.fes']):
   raw=(P/'extracted/jam'/('front_end_'+lang)/name).read_bytes();at=g.find(raw);assert at>=0;fes.append({'locale':lang,'name':name,'offset_in_017_group':at,'sha256':h(raw),'text':raw.decode()})
 banner=read('video/jambanner_en.wmv');assert h(banner)=='4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046'
 save('iso017_selector_evidence.json',{'jambanner_sha256_matches_source':h(banner),'iso_path':str(p),'whole_iso_hash_inherited_not_recomputed':'36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4','bytes':len(b),'default_xbe_sha256':h(x),'regions':out,'tables_and_strings':data,'global_ja_absent':True,'groups':groups,'fes':fes})
print('19 source/017 code ranges identical; switch/templates/strings identical; no global_ja; JA group unchanged; EN banner FES unchanged within patched EN group')

