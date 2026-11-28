"""Read-only 002 preflight, adapted from 001 independent audit. No builder imports. Independent post-build review is separate."""
import hashlib,json,struct,datetime,sys
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def J(p):return json.loads((R/p).read_text(encoding='utf-8'))
def U(b,o):return int.from_bytes(b[o:o+4],'little')
def check(v,msg):
 if not v:raise AssertionError(msg)
def jam(b):
 check(b[:4]==b'JAM1','magic');base=U(b,4);n=U(b,544)
 check(base+U(b,8)==len(b) and len(b)%2048==0,'extent')
 result=[]
 for i in range(n):
  p=556+28*i;namepos=p+U(b,p+4);check(556+28*n<=namepos<base,'name range');end=b.index(0,namepos,base);name=b[namepos:end].decode('ascii');a=U(b,p+8)*2048;z=a+U(b,p+12)
  check(base<=a<z<=len(b),'member range');result.append(dict(name=name,record=p,start=a,end=z,data=b[a:z]))
 check(len(set(x['name'] for x in result))==n,'unique member names')
 spans=sorted((x['start'],x['end']) for x in result);check(all(a[1]<=z[0] for a,z in zip(spans,spans[1:])),'member nonoverlap')
 return result
def chunks(b,a,z):
 arr=[]
 while a<z:
  check(a+12<=z,'chunk header');typ,size,version=struct.unpack_from('<III',b,a);end=a+12+size;check(end<=z,'chunk bounds');arr.append((typ,version,b[a:end]));a=end
 check(a==z,'chunk exhaustion');return arr
def txd(b):
 outer=chunks(b,0,len(b));check(len(outer)==1 and outer[0][0]==22,'TXD root');children=chunks(b,12,len(b));textures=[]
 for typ,v,data in children:
  if typ!=21:continue
  inner=chunks(data,12,len(data));check(inner[0][0]==1,'native struct');name=data[32:64].split(b'\0')[0].decode();textures.append((name,data))
 check(len(textures)==int.from_bytes(b[24:26],'little'),'texture count');return children,textures
source=(R/'extracted/disc/global_en.group').read_bytes();out=(R/'work/menu_resource_candidate_003/global_en.group').read_bytes();before=H(source);check(before=='eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8','fixed source')
sm=jam(source);om=jam(out);check(len(sm)==len(om)==58,'population');check([x['name'] for x in sm]==[x['name'] for x in om],'member order/identity');S={x['name']:x for x in sm};O={x['name']:x for x in om}
changes={k for k in S if S[k]['data']!=O[k]['data']};check(changes=={'strings.inf','global_en.txd','fe_font_ornate.abc','fe_font_simple.abc'},'exact four replacements')
# Independently derive all permissible writes, rather than accepting the producer plan.
header=U(source,4);allowed=set(range(8,12));expected=bytearray(source[:header]);struct.pack_into('<I',expected,8,len(out)-header);cursor=header;append=[]
for old,new in zip(sm,om):
 name=old['name'];check(new['start']==cursor,'sequential order/alignment');p=old['record']+8;allowed.update(range(p,p+8));struct.pack_into('<II',expected,p,cursor//2048,len(new['data']));cursor=new['end'];pad=(-cursor)%2048;check(out[cursor:cursor+pad]==bytes(pad),'zero padding');append.append(dict(name=name,offset=new['start'],size=len(new['data']),padding=pad));cursor+=pad
check(cursor==len(out),'full packed coverage');check(out[:header]==expected,'complete protected header');actual=[i for i,(a,b) in enumerate(zip(source[:header],out[:header])) if a!=b];check(set(actual)<=allowed,'only authorized header fields')
from verify_jam_sequential_003 import simulate,regression
sequential=simulate(out,{name:H(x['data']) for name,x in O.items()});check(sequential['pass'],'sequential loader');regressions=regression(out)
manifest=J('work/analysis/extraction_manifest.json');m=next(x for x in manifest['files'] if x['member']=='global_en.group');check(m['size']==len(source) and m['sha256']==H(source),'extraction manifest');iso=R/J('workspace/config/paths.local.json')['source_image']
with iso.open('rb') as f:
 isohash=hashlib.file_digest(f,'sha256').hexdigest();check(isohash==manifest['source_sha256']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','full ISO hash');check(iso.stat().st_size==3478323200,'ISO size');f.seek(m['source_offset']);check(f.read(m['size'])==source,'ISO group slice')
 for member in sm:
  f.seek(m['source_offset']+member['start']);check(f.read(len(member['data']))==member['data']==(R/'extracted/jam/global_en'/member['name']).read_bytes(),'ISO/extracted member '+member['name'])
oldchildren,oldtextures=txd(S['global_en.txd']['data']);newchildren,newtextures=txd(O['global_en.txd']['data']);check(len(oldtextures)==len(newtextures)==73,'73 texture population');check([x[0] for x in oldtextures]==[x[0] for x in newtextures],'texture order');check({n for (n,a),(_,b) in zip(oldtextures,newtextures) if a!=b}=={'fe_font_ornate','fe_font_simple'},'two texture changes');check(len(oldchildren)==len(newchildren),'child count')
for (typ,v,a),(typ2,v2,b) in zip(oldchildren,newchildren):
 check((typ,v)==(typ2,v2),'child type/version');
 if typ!=21 or a[32:64].split(b'\0')[0] not in (b'fe_font_ornate',b'fe_font_simple'):check(a==b,'protected TXD child')
check(S['global_en.txd']['data'][:4]+S['global_en.txd']['data'][8:12]==O['global_en.txd']['data'][:4]+O['global_en.txd']['data'][8:12],'root identity/version')
demand=J('work/analysis/ui_font_requirements_002.json');check(H((R/'work/analysis/ui_font_requirements_002.json').read_bytes())=='83a62694f72e5395aa652baf129bd074e1782f88d868ea8c9b17be236f4f6b2c','demand pin');baseline=J('workspace/text/source/global_en_strings.json');check(H((R/'workspace/text/source/global_en_strings.json').read_bytes())=='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149','source baseline pin');records=baseline['records'];selected={};bindings=[];draftcounts=[]
for p,meta in demand['drafts'].items():
 b=(R/p).read_bytes();check(H(b)==meta['sha256'],'draft pin');d=json.loads(b);draftcounts.append(len(d['entries']));check(len(d['entries'])==meta['count'],'draft count')
 for e in d['entries']:
  check(e['id'] not in selected,'unique selected ID');selected[e['id']]=e['draft_text'];bindings.append((d['draft_id']+':'+e['id'],e['draft_text']))
  for field,value in [('selected_for_build',False),('distribution_eligible',False),('human_approval','not_received')]:check(e.get(field,d.get(field))==value,'unapproved policy')
check(sorted(draftcounts)==[14,21,28] and len(selected)==63,'63 exact selection');check(sorted(bindings)==sorted((x['wording_id'],x['draft_text']) for x in demand['entries']),'wording identities')
raw=S['strings.inf']['data'];expectedinf=bytearray();pos=0;changed=0
for r in records:
 a=r['line_offset'];z=a+r['line_size'];check(a>=pos and raw[a:z]==bytes.fromhex(r['raw_line_hex']),'baseline raw line binding');expectedinf+=raw[pos:a]
 line=(r['prefix']+selected[r['id']]+r['suffix']).encode('utf-16le') if r['id'] in selected else raw[a:z];changed+=line!=raw[a:z];expectedinf+=line;pos=z
expectedinf+=raw[pos:];check(bytes(expectedinf)==O['strings.inf']['data'],'all INF bytes, order, framing, and 1052 raw records');check(changed==63 and len(records)==1115,'expected 63 changes')
fonts={};oldtex=dict(oldtextures);newtex=dict(newtextures)
for family in ('ornate','simple'):
 name='fe_font_'+family;abc=O[name+'.abc']['data'];oldabc=S[name+'.abc']['data'];native=newtex[name];oldnative=oldtex[name];check(abc==(R/f'work/font_menu_candidates_002/{family}/{name}.abc').read_bytes(),'ABC pinned artifact bytes');check(native==(R/f'work/font_menu_candidates_002/{family}/{name}.native_texture.bin').read_bytes(),'native artifact bytes');n=U(abc,24);check(len(abc)==28+24*n,'ABC length');rows=[abc[28+i*24:52+i*24] for i in range(n)];codes=[int.from_bytes(x[22:24],'little') for x in rows[1:]];needed={ord(c) for x in demand['entries'] if 'FONT_'+family.upper() in x['required_font_families'] for c in selected[x['id']]};check(codes==sorted(set(codes)) and set(codes)==set(range(32,256))|needed,'actual exact font coverage');check(needed=={int(c[2:],16) for c in demand['per_font_requirements']['FONT_'+family.upper()]['codepoints']},'demand set')
 w,h=struct.unpack_from('<HH',native,104);check((w,h)==(U(abc,8),U(abc,12)),'ABC/native dimensions');data_size=U(native,112);check(data_size==w*h and len(native)==128+data_size and U(native,4)==116+data_size and U(native,16)==92+data_size,'native length and BC3 geometry');check(U(native,24)==5 and native[108:112]==bytes([32,1,4,15]),'native platform/format');check(native[-12:]==oldnative[-12:],'native extension');oldbytes=U(oldnative,112);check(native[116:116+oldbytes]==oldnative[116:116+oldbytes],'original compressed pixels');im=Image.frombytes('RGBA',(w,h),native[116:116+data_size],'bcn',3);oldh=U(oldabc,12);oldim=Image.frombytes('RGBA',(w,oldh),oldnative[116:116+oldbytes],'bcn',3)
 def rect(row,height):
  a,b,c,d=struct.unpack_from('<4f',row);return (round(a*(w-1)),round(b*(height-1)),round(c*(w-1))+1,round(d*(height-1))+1)
 for i,row in enumerate(rows):
  box=rect(row,h);check(0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h,'glyph UV bounds')
  if i<225:
   oldrow=oldabc[28+24*i:52+24*i];check(row[:4]+row[8:12]+row[16:]==oldrow[:4]+oldrow[8:12]+oldrow[16:],'old glyph metrics/U/code');check(h==2*oldh,'doubled height');check(all(row[v:v+4]==struct.pack('<f',struct.unpack_from('<f',oldrow,v)[0]/2) and h*struct.unpack_from('<f',row,v)[0]==oldh*struct.unpack_from('<f',oldrow,v)[0] for v in (4,12)),'exact old normalized samples');check(im.crop((0,0,w,oldh)).tobytes()==oldim.tobytes(),'original decoded upper atlas')
  else:check(im.crop(box).getchannel('A').getbbox() is not None,'compressed glyph nonempty')
 fonts[family]=dict(records=n,required=len(needed),added=len(set(codes)-set(range(32,256))),dimensions=[w,h],original_glyph_normalized_endpoints_preserved=450,added_glyphs_nonempty=n-225)
# Independently compare the producer manifest with observed writes, append spans and pinned inputs.
report=J('work/menu_resource_candidate_003/verification.json');planned=set();check(len(report['writes'])==59,'59 header field writes')
for x in report['writes']:
 a=x['offset'];b=bytes.fromhex(x['before_hex']);v=bytes.fromhex(x['after_hex']);check(not (set(range(a,a+len(b)))&planned),'manifest nonoverlap');planned.update(range(a,a+len(b)));check(source[a:a+len(b)]==b and out[a:a+len(v)]==v,'manifest exact write')
check(planned==allowed,'manifest exact field coverage');p=header
for x in report['appends']:
 check(p==x['offset'] and H(out[p:p+x['size']])==x['sha256'],'manifest append hash/coverage');p+=x['size']
check(p==len(out),'manifest tail coverage')
for p,h in report['inputs'].items():check(H((R/p).read_bytes())==h,'all recorded input hashes')
check(H((R/'extracted/disc/global_en.group').read_bytes())==before,'source unchanged after audit');check(H(out)==report['candidate_sha256']=='5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb','candidate hash')
result=dict(audit_role='producer_side_preflight_adapted_from_001',candidate_version='003',status='PASS_STATIC_ONLY',timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),independent_builder_imports=False,source_sha256=before,source_iso_sha256=isohash,candidate_sha256=H(out),source_bytes=len(source),candidate_bytes=len(out),growth=len(out)-len(source),authorized_prefix_bytes=len(allowed),actual_changed_prefix_bytes=len(actual),members=58,preserved_members=54,selected_records=63,preserved_records=1052,draft_counts=draftcounts,textures=73,preserved_textures=71,fonts=fonts,append=append,checks=['Full ISO hash and direct ISO/extraction-manifest binding','All 58 direct ISO/extracted member identities','Protected header exactly derived from 59 permissible field writes','Sequential directory-order body and zero padding','All member ranges bounded and nonoverlapping','All TXD/native lengths and preserved children/order','All wording IDs, draft hashes and exact 63 selections','Complete INF reconstruction including all 1052 raw unselected records and framing','Actual ABC coverage, UVs, original metrics, normalized endpoints and decoded upper atlas','Every new compressed glyph nonempty','Producer write plan and all recorded input hashes cross-checked'],limits=['No runtime execution or ISO generation','Sequential byte selection proven for identified type0 path; runtime allocation/upload acceptance unproved','Filtering, layout, transitions and gameplay untested','Conditional SIMPLE lock-key route unresolved','Wording and font design unapproved; not a release candidate'])
result['sequential_loader']=sequential;result['loader_regression']=regressions
log=R/'qa/logs/menu_resource_preflight_003.json';check(not log.exists(),'refuse log overwrite');log.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=True,indent=2))
