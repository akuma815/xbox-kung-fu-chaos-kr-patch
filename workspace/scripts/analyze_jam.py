"""Read-only JAM1 survey; extracts immutable source members, never builds a patch."""
import hashlib,json,re,struct
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def u32(b,o):return struct.unpack_from('<I',b,o)[0]
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  if p.read_bytes()!=b:raise ValueError('Refuse different existing asset '+str(p))
 else:
  with p.open('xb') as f:f.write(b)
 if p.read_bytes()!=b:raise ValueError('Readback failed')
def txd(b):
 def chunks(start,end):
  out=[];o=start
  while o<end:
   assert o+12<=end
   t,n,v=struct.unpack_from('<III',b,o);assert o+12+n<=end
   out.append((o,t,n,v));o+=12+n
  assert o==end
  return out
 root=chunks(0,len(b));assert len(root)==1 and root[0][1]==22
 inner=chunks(12,len(b));assert inner[0][1:3]==(1,4)
 count=struct.unpack_from('<H',b,inner[0][0]+12)[0];textures=[]
 for off,typ,n,v in inner[1:]:
  if typ!=21:continue
  cs=chunks(off+12,off+12+n);s=cs[0];assert s[1]==1
  a=s[0]+12;name=b[a+8:a+40].split(b'\0')[0].decode('ascii')
  textures.append(dict(name=name,offset=off,size=n+12,struct_offset=a,struct_size=s[2],platform=u32(b,a),header_hex=b[a:a+100].hex()))
 assert len(textures)==count
 return dict(texture_count=count,textures=textures,chunk_bounds_valid=True)
def abc(b):
 n=u32(b,24);assert len(b)==28+n*24
 rec=[struct.unpack_from('<4f3hH',b,28+24*i) for i in range(n)]
 return dict(header_words=struct.unpack_from('<7I',b),record_count=n,record_stride=24,code_units=[x[-1] for x in rec],record_layout_hypothesis='4 float UV coordinates, 3 signed int16 metrics, uint16 character code; consumer unverified',size_equation_valid=True)
def main():
 manifest=json.loads((ROOT/'work/analysis/extraction_manifest.json').read_text(encoding='utf-8'));hashes={x['member']:x['sha256'] for x in manifest['files']}
 reports=[];assets=[]
 for f in sorted((ROOT/'extracted/disc').glob('*.group')):
  b=f.read_bytes();assert sha(b)==hashes[f.name];assert b[:4]==b'JAM1'
  start,length=struct.unpack_from('<II',b,4);assert start+length==len(b) and start%2048==0
  count=u32(b,0x220);assert 0x22c+28*count<=start
  entries=[];segments=[];cursor=0;rebuilt=bytearray();exts=Counter()
  for i in range(count):
   o=0x22c+28*i;v=struct.unpack_from('<7I',b,o);ns=o+v[1];assert o+28<=ns<start
   ne=b.index(0,ns,start);name=b[ns:ne].decode('ascii');assert Path(name).name==name and ':' not in name and name not in ('.','..')
   pos=v[2]*2048;size=v[3];assert start<=pos<=len(b) and pos+size<=len(b)
   data=b[pos:pos+size];dest=ROOT/'extracted/jam'/f.stem/name;save(dest,data)
   entries.append(dict(index=i,name=name,record_offset=o,raw_fields=v,name_offset=ns,offset=pos,size=size,sha256=sha(data),extracted_path=str(dest.relative_to(ROOT))))
   segments.append((pos,pos+size,dest));exts[Path(name).suffix]+=1
   info=dict(container=f.name,name=name,size=size,sha256=sha(data))
   if name.endswith('.txd'):info['txd']=txd(data)
   elif name.endswith('.abc'):info['abc']=abc(data)
   elif name.endswith(('.str','.inf')):
    info['prefix_hex']=data[:64].hex();info['utf16_bom']=data.startswith(b'\xff\xfe')
    if info['utf16_bom']:
     s=data.decode('utf-16');assert s.encode('utf-16-le')==data[2:];info['unicode_roundtrip']=True;info['decoded_characters']=len(s)
     if name=='strings.inf':
      lines=s.splitlines(keepends=True);assert lines[0].strip()=='[strings]'
      pat=re.compile(r'^([A-Za-z0-9_]+)\s*=\s*"(.*)"\s*$')
      records=[];bytepos=2+len(lines[0].encode('utf-16-le'))
      for line in lines[1:]:
       m=pat.fullmatch(line.rstrip('\r\n'));assert m is not None
       records.append(dict(key=m[1],line_offset=bytepos,line_bytes=len(line.encode('utf-16-le')),value_code_units=len(m[2].encode('utf-16-le'))//2))
       bytepos+=len(line.encode('utf-16-le'))
      assert bytepos==len(data)
      info['string_table']=dict(record_count=len(records),unique_keys=len(set(r['key'] for r in records)),records=records,lexical_line_coverage='All lines accounted for; quoting/control semantics and runtime consumers unverified')
   elif name.endswith('.fes') or name=='fontstyle.txt':
    info['ascii_only']=all(x<128 for x in data)
    info['ids_references']=sorted(set(x.decode() for x in re.findall(rb'IDS_[A-Za-z0-9_]+',data)))
    if any(k in name for k in ('attracttitle','mainmenu','title')):info['source_text_latin1']=data.decode('latin1')
   if len(info)>4:assets.append(info)
  gaps=[]
  for a,z,dest in sorted(segments):
   assert a>=cursor
   gaps.append(dict(offset=cursor,size=a-cursor,sha256=sha(b[cursor:a])))
   rebuilt.extend(b[cursor:a]);rebuilt.extend(dest.read_bytes());cursor=z
  gaps.append(dict(offset=cursor,size=len(b)-cursor,sha256=sha(b[cursor:])))
  rebuilt.extend(b[cursor:]);assert bytes(rebuilt)==b
  reports.append(dict(container=f.name,sha256=sha(b),size=len(b),payload_start=start,payload_length=length,member_count=count,extension_counts=dict(exts),members=entries,preserved_ranges=gaps,unchanged_roundtrip_byte_equal=True,roundtrip_sha256=sha(rebuilt)))
 out=ROOT/'work/analysis'
 (out/'jam_containers.json').write_text(json.dumps(dict(scope='Only listed extracted group files; no whole-game completeness claim',runtime_verified=False,format_evidence='Static structure corroborated by member signatures, lengths, bounded nonoverlapping extents and complete unchanged reconstruction; header unknown fields retained',containers=reports),indent=2)+'\n',encoding='utf-8')
 (out/'jam_assets.json').write_text(json.dumps(dict(runtime_verified=False,assets=assets),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps([dict(container=r['container'],count=r['member_count'],extensions=r['extension_counts'],roundtrip=r['unchanged_roundtrip_byte_equal']) for r in reports],indent=2))
if __name__=='__main__':main()
