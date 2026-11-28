"""Independent read-only artifact audit. Does not import any project builders."""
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
# Derive compact header changes independently. No producer plan is needed.
allowed=set(range(8,12)); expected=bytearray(source[:U(source,4)]);struct.pack_into('<I',expected,8,len(out)-U(source,4));cursor=U(source,4);append=[]
for old,new in zip(sm,om):
 p=old['record']+8;allowed.update(range(p,p+8));struct.pack_into('<II',expected,p,cursor//2048,len(new['data']));check(new['start']==cursor,'compact directory position');cursor+=len(new['data']);pad=(-cursor)%2048;check(out[cursor:cursor+pad]==bytes(pad),'compact zero padding');append.append(dict(name=new['name'],offset=new['start'],size=len(new['data']),padding=pad));cursor+=pad
check(cursor==len(out),'compact exact EOF');check(out[:U(source,4)]==expected,'all header metadata/identity/type/relative names preserved');actual=[i for i,(a,b) in enumerate(zip(source[:U(source,4)],out)) if a!=b];check(set(actual)<=allowed,'only authorized header fields')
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
# Parse both actual INF streams independently of extraction offsets.
import re
def inf_records(data):
 check(data[:2]==b'\xff\xfe' and len(data)%2==0,'INF BOM/alignment')
 text=data[2:].decode('utf-16le'); parsed=[]
 for line in text.splitlines(keepends=True):
  match=re.fullmatch(r'([A-Za-z0-9_]+)([ \t]*=[ \t]*")(.*)("[ \t]*\r\n)',line)
  if match: parsed.append((match[1],match[3],line))
 return parsed
source_inf=inf_records(S['strings.inf']['data']); final_inf=inf_records(O['strings.inf']['data'])
check(len(source_inf)==len(final_inf)==1115,'independent INF record count')
check([x[0] for x in source_inf]==[r['key'] for r in records],'independent source INF identities')
for old,new in zip(source_inf,final_inf):
 key='global_en:'+old[0];check(new[0]==old[0],'actual INF ordering');check(new[1]==selected.get(key,old[1]),'actual INF exact wording');check(key in selected or new[2]==old[2],'actual INF unselected raw line')
raw=S['strings.inf']['data'];expectedinf=bytearray();pos=0;changed=0
for r in records:
 a=r['line_offset'];z=a+r['line_size'];check(a>=pos and raw[a:z]==bytes.fromhex(r['raw_line_hex']),'baseline raw line binding');expectedinf+=raw[pos:a]
 line=(r['prefix']+selected[r['id']]+r['suffix']).encode('utf-16le') if r['id'] in selected else raw[a:z];changed+=line!=raw[a:z];expectedinf+=line;pos=z
expectedinf+=raw[pos:];check(bytes(expectedinf)==O['strings.inf']['data'],'all INF bytes, order, framing, and 1052 raw records');check(changed==63 and len(records)==1115,'expected 63 changes')
fonts={};oldtex=dict(oldtextures);newtex=dict(newtextures)
for family in ('ornate','simple'):
 name='fe_font_'+family;abc=O[name+'.abc']['data'];oldabc=S[name+'.abc']['data'];native=newtex[name];oldnative=oldtex[name];check(abc==(R/f'work/font_menu_candidates_002/{family}/{name}.abc').read_bytes(),'ABC pinned artifact bytes');check(native==(R/f'work/font_menu_candidates_002/{family}/{name}.native_texture.bin').read_bytes(),'native artifact bytes');historic=(R/f'work/font_menu_candidates_001/{family}/{name}.abc').read_bytes(); permitted={28+i*24+off+j for i in range(225) for off in (4,12) for j in range(4)}; check(len(abc)==len(historic) and all(x==y or i in permitted for i,(x,y) in enumerate(zip(abc,historic))),'only old V bytes differ from 001'); check(native==(R/f'work/font_menu_candidates_001/{family}/{name}.native_texture.bin').read_bytes(),'001 native unchanged'); check(abc[:12]==oldabc[:12] and abc[16:22]==oldabc[16:22],'original header metrics'); n=U(abc,24);check(len(abc)==28+24*n,'ABC length');rows=[abc[28+i*24:52+i*24] for i in range(n)];codes=[int.from_bytes(x[22:24],'little') for x in rows[1:]];needed={ord(c) for x in demand['entries'] if 'FONT_'+family.upper() in x['required_font_families'] for c in selected[x['id']]};check(codes==sorted(set(codes)) and set(codes)==set(range(32,256))|needed,'actual exact font coverage');check(needed=={int(c[2:],16) for c in demand['per_font_requirements']['FONT_'+family.upper()]['codepoints']},'demand set')
 w,h=struct.unpack_from('<HH',native,104);check((w,h)==(U(abc,8),U(abc,12)),'ABC/native dimensions');data_size=U(native,112);check(data_size==w*h and len(native)==128+data_size and U(native,4)==116+data_size and U(native,16)==92+data_size,'native length and BC3 geometry');check(U(native,24)==5 and native[108:112]==bytes([32,1,4,15]),'native platform/format');check(native[-12:]==oldnative[-12:],'native extension');oldbytes=U(oldnative,112);check(native[116:116+oldbytes]==oldnative[116:116+oldbytes],'original compressed pixels');im=Image.frombytes('RGBA',(w,h),native[116:116+data_size],'bcn',3);oldh=U(oldabc,12);oldim=Image.frombytes('RGBA',(w,oldh),oldnative[116:116+oldbytes],'bcn',3)
 def rect(row,height):
  a,b,c,d=struct.unpack_from('<4f',row);return (round(a*(w-1)),round(b*(height-1)),round(c*(w-1))+1,round(d*(height-1))+1)
 for i,row in enumerate(rows):
  box=rect(row,h);check(0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h,'glyph UV bounds')
  if i<225:
   oldrow=oldabc[28+24*i:52+24*i];check(row[:4]+row[8:12]+row[16:]==oldrow[:4]+oldrow[8:12]+oldrow[16:],'old glyph metrics/U/code');check(h==2*oldh,'doubled height'); check(im.crop((0,0,w,oldh)).tobytes()==oldim.tobytes(),'complete old decoded pixels');
   for off in (4,12):
    ov=struct.unpack_from('<f',oldrow,off)[0]; nv=struct.unpack_from('<f',row,off)[0]; check(row[off:off+4]==struct.pack('<f',ov/2),'stored float32 half'); check(h*nv==oldh*ov and struct.pack('<f',h*nv)==struct.pack('<f',oldh*ov),'exact normalized sample equality')
  else:check(im.crop(box).getchannel('A').getbbox() is not None,'compressed glyph nonempty')
 fonts[family]=dict(records=n,required=len(needed),added=len(set(codes)-set(range(32,256))),dimensions=[w,h],original_glyph_metrics_preserved=225,old_normalized_endpoints_preserved=450,original_decoded_upper_half_preserved=True,added_glyphs_nonempty=n-225)
# Build externally expected bytes from original members, external drafts and font002.
# Sequential simulation deliberately NEVER uses directory sectors to locate reads.
def expected_members(font_version):
 values={x['name']:(R/'extracted/jam/global_en'/x['name']).read_bytes() for x in sm}
 values['strings.inf']=bytes(expectedinf)
 for family in ('ornate','simple'):
  name='fe_font_'+family
  values[name+'.abc']=(R/f'work/font_menu_candidates_{font_version}/{family}/{name}.abc').read_bytes()
 body=b''.join((R/f'work/font_menu_candidates_{font_version}/{a[32:64].split(bytes([0]))[0].decode().removeprefix("fe_font_")}/{a[32:64].split(bytes([0]))[0].decode()}.native_texture.bin').read_bytes() if typ==21 and a[32:64].split(bytes([0]))[0] in (b'fe_font_ornate',b'fe_font_simple') else a for typ,v,a in oldchildren)
 values['global_en.txd']=struct.pack('<III',22,len(body),U(S['global_en.txd']['data'],8))+body
 return values
ext=expected_members('002')
check(all(O[k]['data']==v for k,v in ext.items()),'all members independently sourced')
def sequential(blob,expected):
 check(U(blob,540)==0,'group type0');cursor=(U(blob,4)+2047)//2048*2048;rows=[]
 for i,old in enumerate(sm):
  p=556+28*i;n=U(blob,p+12);rounded=(n+2047)//2048*2048;data=blob[cursor:cursor+n];want=expected[old['name']]
  rows.append(dict(index=i,name=old['name'],sequential_start=cursor,logical_size=n,rounded_size=rounded,expected_sha256=H(want),actual_sha256=H(data),content_matches=(data==want),sector_agrees=(U(blob,p+8)*2048==cursor),padding_zero=blob[cursor+n:cursor+rounded]==bytes(rounded-n)))
  cursor+=rounded
 return dict(rows=rows,matches=sum(x['content_matches'] for x in rows),sector_matches=sum(x['sector_agrees'] for x in rows),final_position=cursor,file_size=len(blob),exact_eof=cursor==len(blob))
simulations={
 'original':sequential(source,{x['name']:(R/'extracted/jam/global_en'/x['name']).read_bytes() for x in sm}),
 'append_only001':sequential((R/'work/menu_resource_candidate_001/global_en.group').read_bytes(),expected_members('001')),
 'append_only002':sequential((R/'work/menu_resource_candidate_002/global_en.group').read_bytes(),ext),
 'compact003':sequential(out,ext)}
for label in ('original','compact003'):
 q=simulations[label];check(q['matches']==q['sector_matches']==58 and q['exact_eof'] and all(r['padding_zero'] for r in q['rows']),'sequential pass '+label)
for label in ('append_only001','append_only002'):
 q=simulations[label];check(q['matches']<58 and not q['exact_eof'],'known incompatible control '+label)
check(H(out)=='5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb','candidate pin')
result=dict(status='PASS_STATIC_ONLY',timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),independent_builder_imports=False,source_sha256=before,source_iso_sha256=isohash,candidate_sha256=H(out),source_bytes=len(source),candidate_bytes=len(out),growth=len(out)-len(source),authorized_header_bytes=len(allowed),actual_changed_header_bytes=len(actual),members=58,preserved_members=54,selected_records=63,preserved_records=1052,draft_counts=draftcounts,textures=73,preserved_textures=71,fonts=fonts,layout=append,sequential_simulations=simulations,limits=['Static simulation of identified normal-group reader, not actual loader execution','Runtime, allocation/residency, upload, filtering, layout, interactions and guest appended-sector access unverified','Font design and63 draft wordings unapproved; no release claim'])
resource_result=result
if '--resource-only' in sys.argv:
 (R/'qa/logs/menu_003_resource_independent.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('PASS resource and sequential controls',flush=True);sys.exit(0)
print('PASS independently reparsed JAM/TXD/INF/ABC and 900 normalized endpoints',flush=True)

"""Independent read-only actual-image verifier. No builder imports or runtime use."""
import hashlib
import json
import struct
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
OUT = ROOT / 'build/poc_menu_003/KungFuChaos_UI63_Dev_003.iso'
OLD = ROOT / 'build/poc_hangul_001/KungFuChaos_HangulGlyph_PoC_001.iso'
RESOURCE = ROOT / 'work/menu_resource_candidate_003/global_en.group'
N, M, FIELD, S = 3478323200, 3480836096, 547200, 2048
SOURCE_HASH = '3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
OUTPUT_HASH = 'e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf'
RESOURCE_HASH = '5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb'
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def parse(path):
    """Traverse each on-disc binary directory tree from raw bounded bytes."""
    total = path.stat().st_size
    entries, extents, tables = {}, [], set()
    with path.open('rb') as f:
        f.seek(65536)
        descriptor = f.read(2048)
        assert descriptor[:20] == b'MICROSOFT*XBOX*MEDIA'
        assert descriptor[-20:] == b'MICROSOFT*XBOX*MEDIA'
        root_sector, root_size = struct.unpack_from('<II', descriptor, 20)
        assert (root_sector, root_size) == (264, 10308)
        todo = [('', root_sector, root_size)]
        while todo:
            parent, sector, length = todo.pop()
            start = sector * S
            assert length > 0 and start + length <= total
            assert (sector, length) not in tables
            tables.add((sector, length))
            extents.append((start, start + length, parent or '<root>'))
            f.seek(start)
            data = f.read(length)
            pending, seen, records = [0], set(), []
            while pending:
                p = pending.pop()
                assert p not in seen and p + 14 <= length
                seen.add(p)
                left, right, sec, size, attr, namelen = struct.unpack_from('<HHIIBB', data, p)
                assert namelen and p + 14 + namelen <= length
                records.append((p, p + 14 + namelen))
                rawname = data[p+14:p+14+namelen]
                name = rawname.decode('ascii')
                assert '/' not in name and '\\' not in name and name not in ('.', '..')
                key = parent + '/' + name if parent else name
                assert key not in entries
                assert sec * S + size <= total
                item = dict(sector=sec, size=size, attributes=attr, entry_offset=start+p,
                            directory=bool(attr & 16), name_hex=rawname.hex())
                entries[key] = item
                if attr & 16:
                    todo.append((key, sec, size))
                elif size:
                    extents.append((sec*S, sec*S+size, key))
                pending.extend(q*4 for q in (left, right) if q)
            records.sort()
            assert all(a[1] <= b[0] for a,b in zip(records, records[1:]))
    extents.sort()
    assert all(a[1] <= b[0] for a,b in zip(extents, extents[1:])), 'overlapping extents'
    return entries

def main():
    assert SRC.stat().st_size == N and OUT.stat().st_size == M
    resource = RESOURCE.read_bytes()
    assert len(resource) == M-N and hashlib.sha256(resource).hexdigest() == RESOURCE_HASH
    before, after = bytes.fromhex('e3b6010000482000'), bytes.fromhex('60ea190000582600')
    source_sha, output_sha = hashlib.sha256(), hashlib.sha256()
    changes = []
    with SRC.open('rb') as a, OUT.open('rb') as b:
        pos = 0
        while pos < N:
            x = a.read(min(8*1024*1024, N-pos)); y = b.read(len(x))
            assert x and len(x) == len(y)
            source_sha.update(x); output_sha.update(y)
            if x != y:
                for i, (u,v) in enumerate(zip(x,y)):
                    if u != v:
                        changes.append(dict(offset=pos+i, before=u, after=v))
                        assert FIELD <= pos+i < FIELD+8
            pos += len(x)
        tail = b.read()
        assert tail == resource
        output_sha.update(tail)
        a.seek(FIELD); b.seek(FIELD)
        assert a.read(8) == before and b.read(8) == after
    assert source_sha.hexdigest() == SOURCE_HASH and (OUTPUT_HASH is None or output_sha.hexdigest() == OUTPUT_HASH)
    assert len(changes)==5
    print('PASS complete prefix and append; source/output full hashes', flush=True)
    src, dst = parse(SRC), parse(OUT)
    assert src.keys() == dst.keys()
    assert sum(not v['directory'] for v in src.values()) == 400
    assert sum(v['directory'] for v in src.values()) == 23
    target = 'global_en.group'
    assert src[target]['entry_offset'] == 547196
    assert (src[target]['sector'], src[target]['size']) == (112355, 2115584)
    assert (dst[target]['sector'], dst[target]['size']) == (1698400, 2512896)
    files = []
    with SRC.open('rb') as a, OUT.open('rb') as b:
        for key, item in sorted(src.items()):
            if key == target:
                assert all(item[k] == dst[key][k] for k in item if k not in ('sector','size'))
                continue
            assert item == dst[key], key
            if item['directory']:
                continue
            a.seek(item['sector']*S); b.seek(dst[key]['sector']*S)
            remaining = item['size']; h1 = hashlib.sha256(); h2 = hashlib.sha256()
            while remaining:
                x = a.read(min(8*1024*1024,remaining)); y = b.read(len(x))
                assert x and x == y, key
                remaining -= len(x); h1.update(x); h2.update(y)
            assert h1.digest() == h2.digest()
            files.append(dict(path=key,size=item['size'],source_sha256=h1.hexdigest(),output_sha256=h2.hexdigest()))
        a.seek(src[target]['sector']*S)
        old_group_hash = hashlib.sha256(a.read(src[target]['size'])).hexdigest()
    assert len(files) == 399
    assert old_group_hash == 'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8'
    print('PASS independent XDVDFS parse and 399 complete unchanged files', flush=True)
    previous_hash = sha(ROOT/'build/poc_menu_001/KungFuChaos_UI63_Dev_001.iso')
    assert previous_hash == '26d8ab0d0c92551fc89bbc9628a0051e9108918a041ae48dadb7631252e69f7a'
    previous002_hash=sha(ROOT/'build/poc_menu_002/KungFuChaos_UI63_Dev_002.iso')
    assert previous002_hash=='a15ea526d00d4466c3ef39278321b8742517322d9adb4df0dc0faf42ab12cd0d'
    old_hash = sha(OLD)
    assert old_hash == '193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd'
    with OUT.open('rb') as f:
        f.seek(32768); pvd = f.read(2048)
    assert pvd[:7] == b'\x01CD001\x01'
    le = struct.unpack_from('<I',pvd,80)[0]; be = struct.unpack_from('>I',pvd,84)[0]
    assert le == be == 1698400 and pvd[156:190] == bytes(34)
    writes = json.loads((ROOT/'build/poc_menu_003/expected_writes.json').read_text())
    assert writes['source_size'] == N and writes['output_size'] == M and writes['sector_size'] == S
    assert len(writes['writes']) == len(writes['appends']) == 1
    w, ap = writes['writes'][0], writes['appends'][0]
    assert (w['offset'],w['size'],w['before_hex'],w['after_hex']) == (FIELD,8,before.hex(),after.hex())
    assert (ap['offset'],ap['size'],ap['sha256'],ap['padding']) == (N,M-N,RESOURCE_HASH,0)
    assert writes['protected_ranges'] == [[0,FIELD],[FIELD+8,N]]
    marker = (ROOT/'build/poc_menu_003/NON_DISTRIBUTABLE.txt').read_text()
    assert 'DO NOT DISTRIBUTE ISO' in marker and '63 unapproved' in marker and 'NO RUNTIME PASS' in marker
    assert not [p for p in (ROOT/'dist').rglob('*') if p.is_file() and p.name not in ('README.md','.gitkeep')]
    report = dict(status='PASS_STATIC_ONLY_NON_DISTRIBUTABLE',timestamp_utc=datetime.now(timezone.utc).isoformat(),
        independent_builder_imports=False,verifier_sha256=sha(Path(__file__)),source_sha256=source_sha.hexdigest(),
        output_sha256=output_sha.hexdigest(),old_poc_sha256=old_hash,source_bytes=N,output_bytes=M,
        prefix_compared_bytes=N,append_compared_bytes=len(resource),actual_prefix_changes=changes,
        field_before_hex=before.hex(),field_after_hex=after.hex(),source_group_sha256=old_group_hash,
        append_sha256=RESOURCE_HASH,source_group=src[target],output_group=dst[target],files=400,directories=23,
        unchanged_files=files,expected_writes_exact_coverage=True,non_distribution_marker_present=True,
        dist_payload_files=0,pvd_volume_sectors=le,physical_sectors=M//S,pvd_root_record_zero=True,
        geometry_acceptance='Host raw backend uses physical file length per iso_media_capacity_001; guest appended-sector access and runtime UNVERIFIED',
        runtime_verified=False,release_eligible=False,
        limits=['63 unapproved drafts; no semantic/human approval inferred',
                'No UI, emulator, window, focus, input, or ISO boot performed',
                'Loader acceptance, JAM relocation/references, allocation/residency unverified',
                'Font upload/texture sizes/rendering, SIMPLE lock-key route, clipping and interaction unverified',
                'Storage warnings and Korean title video excluded'])
    report['resource_audit']=resource_result
    report['previous_ui63_001_sha256']=previous_hash
    report['previous_ui63_002_sha256']=previous002_hash
    report['old_normalized_endpoints_preserved']=900
    report['new_glyph_sampling_design_verified']=False
    report['actual_gpu_state_verified']=False
    dest = ROOT/'qa/logs/menu_003_independent.json'
    with dest.open('w',encoding='utf-8') as f: json.dump(report,f,indent=2)
    print('PASS all independent static checks; NOT runtime verified',flush=True)

if __name__ == '__main__': main()
