from probe import *
import ast
H=lambda b:hashlib.sha256(b).hexdigest()
pin=json.loads((R/'work/movie_grade_native_plan_001/current008_and_consumer.json').read_text('utf8'))['current_ISO'];iso=R/pin['path']
s=(O/'compare008.py').read_text('utf8');tree=ast.parse(s);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='selected_iso');code=ast.unparse(fn).replace("('global_en.group', 'loader_en.group')","('global_en.group', 'loader_en.group', 'default.xbe')").replace('len(out) == 2','len(out) == 3');exec(code)
a,extent=selected_iso()['default.xbe'];ck(H(a)==pin['xbe_sha256'],'pinned actual008 XBE');source=(R/'extracted/disc/default.xbe').read_bytes();evidence=R/'work/english_texture_residency_001/cache_addendum_evidence.json';e=json.loads(evidence.read_text('utf8'));ck(H(source)==e['original_xbe_sha256'],'source XBE identity')
def mapping(b,va,n):
 ck(b[:4]==b'XBEH','XBE signature');base=struct.unpack_from('<I',b,0x104)[0];count,table=struct.unpack_from('<II',b,0x11c);p=table-base;ck(0<count<64 and p+56*count<=len(b),'section table bounds');out=[]
 for i in range(count):
  flags,v,vs,off,sz=struct.unpack_from('<5I',b,p+56*i)
  if v<=va and va+n<=v+sz:out.append(off+va-v)
 ck(len(out)==1,'unique backed section');return out[0]
rows=[]
for kind in ('code','strings'):
 for x in e[kind]:
  raw=bytes.fromhex(x['raw_hex']);va=int(x['va'],16);n=len(raw);so=mapping(source,va,n);ao=mapping(a,va,n);ck(so==x['file_offset'],'original VA mapping');ck(source[so:so+n]==raw,'original evidence bytes');same=a[ao:ao+n]==raw;ck(same,'actual008 bytes differ')
  rows.append(dict(kind=kind,label=x.get('label',x.get('value')),va=x['va'],size=n,original_file_offset=so,actual008_file_offset=ao,sha256=H(raw),byte_identical=same))
out=dict(actual008_xbe_extent=extent,source_xbe_sha256=H(source),evidence_file=str(evidence.relative_to(R)),evidence_sha256=H(evidence.read_bytes()),code_slices=sum(x['kind']=='code' for x in rows),strings=sum(x['kind']=='strings' for x in rows),all_identical=True,ranges=rows)
(O/'cache_code_current008.json').write_text(json.dumps(out,indent=2),'utf8');print(json.dumps({k:v for k,v in out.items() if k!='ranges'},indent=2))
