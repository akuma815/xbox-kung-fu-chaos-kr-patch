"""Read-only evidence checker; --write creates missing evidence once. No game execution."""
from pathlib import Path
import argparse,hashlib,json,re,struct
import capstone
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
KEY=b'IDS_FC_SAVE_NAME'
SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
def sha(b):return hashlib.sha256(b).hexdigest()
def hashkey(b):
 h=0
 for x in b:h=(h*129+(x if x<128 else x-256))&0xffffffff
 return h

def build():
 inputs={}
 def read(p):
  b=(ROOT/p).read_bytes();inputs[p]={'size':len(b),'sha256':sha(b)};return b
 b=read('extracted/disc/default.xbe');assert sha(b)==SHA
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 secs=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v,n=1):
  s=[s for s in secs if s[1]<=v and v+n<=s[1]+s[4]];assert len(s)==1,(hex(v),n)
  return s[0][3]+v-s[0][1]
 def va(o):
  s=[s for s in secs if s[3]<=o<s[3]+s[4]]
  return hex(s[0][1]+o-s[0][3]) if len(s)==1 else None
 def raw(v,n):return b[off(v,n):off(v,n)+n]
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 def region(label,start,end):
  bb=raw(start,end-start);isns=list(md.disasm(bb,start));assert sum(i.size for i in isns)==len(bb),(label,'gap')
  assert all(i.address==start+sum(j.size for j in isns[:n]) for n,i in enumerate(isns))
  return dict(id=label,start=hex(start),end=hex(end),file_offset=off(start),raw_hex=bb.hex(),sha256=sha(bb),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in isns])
 regions=[region(*r) for r in [
 ('lookup_hash_full_key',0x1369e0,0x136a14),('lookup_hash_only_binary_search',0x136a20,0x136ae2),
 ('SAVE_factory_branch',0x14da50,0x14db20),('SAVE_constructor',0x13a390,0x13a3e4),
 ('SAVE_attribute_forwarder',0x13a510,0x13a542),('SAVE_complete_creation_method',0x13a550,0x13ae51),
 ('SAVE_draw_method',0x13b000,0x13b0d2)]]
 sources=[];table_keys={}
 for lang in ['en','fr','de']:
  path=f'extracted/jam/global_{lang}/strings.inf';bb=read(path);assert bb[:2]==b'\xff\xfe';o=2;ks=[]
  for line in bb[2:].decode('utf-16le').splitlines(keepends=True):
   rb=line.encode('utf-16le');m=re.fullmatch(r'([A-Za-z0-9_]+)\s*=\s*"(.*)"\s*',line)
   if m:
    ks.append(m[1])
    if m[1]==KEY.decode():sources.append(dict(id=f'global_{lang}:{m[1]}',path=path,offset=o,raw_hex=rb.hex(),sha256=sha(rb),value=m[2],value_utf16le_hex=m[2].encode('utf-16le').hex(),codepoints=[f'U+{ord(c):04X}' for c in m[2]]))
   o+=len(rb)
  assert o==len(bb);table_keys[lang]=ks
 assert len(sources)==3 and sources[0]['value']=='Final Cut '
 target=hashkey(KEY);assert target==0x62394dd6
 key_collisions={l:[k for k in ks if hashkey(k.encode('ascii'))==target] for l,ks in table_keys.items()}
 # Every suffix in printable ASCII NUL runs, not just the starts or IDS-prefixed runs.
 runs=list(re.finditer(rb'[\x20-\x7e]+\x00',b));suffix_count=0;collisions=[];formats=[]
 for m in runs:
  rb=m[0][:-1]
  for i in range(len(rb)):
   suffix_count+=1
   if hashkey(rb[i:])==target:collisions.append(dict(file_offset=m.start()+i,va=va(m.start()+i),raw_hex=rb[i:].hex()))
  if b'%' in rb and any(t in rb for t in [b'IDS',b'SAVE',b'FC']):formats.append(dict(file_offset=m.start(),va=va(m.start()),raw_hex=m[0].hex(),text=rb.decode('ascii')))
 patterns={}
 for label,needle in [('ascii_key',KEY+b'\0'),('utf16_key',KEY.decode().encode('utf-16le')+b'\0\0'),('hash_uint32_le',struct.pack('<I',target)),('ascii_value',b'Final Cut \0'),('utf16_value','Final Cut '.encode('utf-16le')+b'\0\0')]:
  patterns[label]=[dict(file_offset=m.start(),va=va(m.start())) for m in re.finditer(re.escape(needle),b)]
 files=[];hits=[];attrs=[];screens=[]
 for p in sorted((ROOT/'extracted').rglob('*')):
  if p.suffix.lower() not in ['.fes','.txt','.inf']:continue
  path=p.relative_to(ROOT).as_posix();bb=read(path);files.append(path)
  enc='utf-16le' if bb[:2]==b'\xff\xfe' else 'latin1';text=bb[2:].decode(enc) if enc=='utf-16le' else bb.decode(enc)
  for m in re.finditer(KEY.decode(),text):hits.append(dict(path=path,character_offset=m.start(),byte_offset=(2+m.start()*2 if enc=='utf-16le' else m.start())))
  if p.suffix.lower()=='.fes':
   for m in re.finditer(r'"([^"\r\n]*)"',text):
    try:rb=m[1].encode('ascii')
    except UnicodeEncodeError:continue
    if hashkey(rb)==target:attrs.append(dict(path=path,value=m[1],offset=m.start(1)))
  if p.name in ['finalcutsave.fes','finalcutoptions.fes','specialfinalcutsmenu.fes','finalcutsmenudelete.fes']:
   screens.append(dict(path=path,raw_hex=bb.hex(),sha256=sha(bb),text=text))
 inherited=[]
 for path in ['work/analysis/finalcut_consumers_001.json','work/analysis/level_save_alias_context_002.json']:
  d=json.loads(read(path))
  for r in d['evidence']:
   start=int(r['start'],16);hx=r.get('bytes_hex',r.get('raw_hex'));assert hx is not None,r.keys()
   bb=bytes.fromhex(hx);assert raw(start,len(bb))==bb
   inherited.append(dict(source=path,region=r))
 for path in ['work/remaining_frontend_context_001/findings.md','work/remaining_source_units_context_001/report.md','work/remaining_text_population_001/REPORT.md','work/save_alias_compatibility_design_002/DESIGN.md'] :read(path)
 return dict(id='final_cut_prefix_context_001',xbe_sha256=SHA,capstone_version=capstone.__version__,inputs=inputs,source_records=sources,key_hash=hex(target),source_key_hash_equivalents=key_collisions,xbe_search=patterns,ascii_nul_suffix_hash_audit=dict(runs=len(runs),suffixes=suffix_count,matches=collisions,domain='Printable ASCII bytes 0x20..0x7e ending NUL, every interior suffix; no non-ASCII/computed/decompressed keys'),format_literals=formats,text_scan=dict(files=files,exact_key_hits=hits,quoted_fes_hash_equivalents=attrs,limits='Quoted single-line FES values only for hash audit; exact-key scan uses complete decoded files'),screens=screens,code_regions=regions,data_regions=[dict(va=hex(v),file_offset=off(v),raw_hex=raw(v,n).hex()) for v,n in [(0x2eeb7c,44),(0x2eb558,5),(0x35de88,160),(0x2eed00,26)]],inherited_verified_regions=inherited)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');args=ap.parse_args();d=build();bb=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8');p=HERE/'evidence.json'
 if args.write:
  with p.open('xb') as f:f.write(bb)
 else:assert p.read_bytes()==bb,'evidence differs'
 print(json.dumps(dict(status='PASS',evidence_sha256=sha(bb),inputs=len(d['inputs']),regions=len(d['code_regions']),suffix_audit=d['ascii_nul_suffix_hash_audit'],hash_equivalents=d['source_key_hash_equivalents'],text_files=len(d['text_scan']['files']),key_hits=d['text_scan']['exact_key_hits']),indent=2))
if __name__=='__main__':main()
