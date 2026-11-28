from pathlib import Path
import sys,json,hashlib,struct,capstone
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'work/video_subtitle_path_001'))
from trace import b,off,u
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[('movie_filename_factory',0x1d0140,0x1d0200),('filename_probe',0x1d5469,0x1d54b4),('decoder_constructor',0x285d81,0x285dbe),('decoder_factory',0x285e81,0x285f11),('reader_open_size',0x285444,0x285486),('file_open_wrapper',0x1d643e,0x1d65c9),('size_query_wrapper',0x1d6cdb,0x1d6d54),('reader_request',0x28553c,0x2855ac),('file_read_wrapper',0x1d68ab,0x1d6998),('decoder_read_dispatch',0x285b21,0x285b4d),('reader_bounds_cache',0x28596e,0x285af4)]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
wp=R/'build/poc_integrated_1010_011/expected_writes.json';writes=json.loads(wp.read_text(encoding="utf-8"))['writes'];rr=[]
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),n
 overlaps=[w['writer'] for w in writes if w['offset']<91541504+off(a)+len(raw) and w['offset']+len(bytes.fromhex(w['after_hex']))>91541504+off(a)]
 assert not overlaps,(n,overlaps)
 rr.append(dict(name=n,va=hex(a),end_va=hex(z),file_offset=off(a),raw_hex=raw.hex(),sha256=sha(raw),expected_011_overlap=overlaps,instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
imports=[dict(va=hex(v),file_offset=off(v),raw=hex(u(off(v))),ordinal=u(off(v))&0x7fffffff) for v in [0x2d2c98,0x2d2cec,0x2d2cf0,0x2d2cc4,0x2d2c9c]]
audit=[]
for n in [5448871,1695613,3472615424]:
 for endian in ['<','>']:
  needle=struct.pack(endian+'I',n);hits=[];p=0
  while (p:=b.find(needle,p))>=0:hits.append(p);p+=1
  audit.append(dict(value=n,endian=endian,file_offsets=hits))
result=dict(source_xbe_sha256=sha(b),source_xbe_size=len(b),ranges=rr,kernel_imports=imports,constant_audit=audit,expected_011_writes_sha256=sha(wp.read_bytes()),scope='Bounded static filename/open/size/read path closure, not decoder compatibility or runtime verification')
raw=(json.dumps(result,indent=2)+'\n').encode()
if '--check' in sys.argv:assert (D/'evidence.json').read_bytes()==raw
else:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
print(sha(raw))

