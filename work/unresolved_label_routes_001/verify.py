from pathlib import Path
import json,hashlib,struct
D=Path(__file__).resolve().parent;R=D.parent.parent;j=json.loads((D/'evidence.json').read_text('utf8'));b=(R/'extracted/disc/default.xbe').read_bytes()
assert hashlib.sha256(b).hexdigest()==j['source_xbe_sha256']
base=int.from_bytes(b[0x104:0x108],'little');count=int.from_bytes(b[0x11c:0x120],'little');table=int.from_bytes(b[0x120:0x124],'little')-base
segs=[]
for n in range(count):
 o=table+n*56;segs.append(tuple(int.from_bytes(b[o+k:o+k+4],'little') for k in [4,12,16]))
def offset(v):
 return next(fo+v-va for va,fo,size in segs if va<=v<va+size)
for x in j['ranges']:
 assert offset(x['va'])==x['file_offset'];raw=bytes.fromhex(x['bytes_hex']);assert b[x['file_offset']:x['file_offset']+len(raw)]==raw
for x in j['inherited_ranges']+j['literals']:
 raw=bytes.fromhex(x['bytes_hex']);assert b[x['file_offset']:x['file_offset']+len(raw)]==raw
# Separate polynomial expansion, not the generator's iterative multiply-add.
def poly(k):
 return sum(c*pow(129,len(k)-n-1,2**32) for n,c in enumerate(k.encode('ascii')))%2**32
src=json.loads((R/'workspace/text/source/global_en_strings.json').read_text('utf8'))['records'];inf=(R/'extracted/jam/global_en/strings.inf').read_bytes()
for r in j['entries']:
 h=poly(r['key']);assert h==r['hash_u32'];assert [s['key'] for s in src if poly(s['key'])==h]==[r['key']]
 assert h.to_bytes(4,'little') not in b
 line=bytes.fromhex(r['source_line_hex']);o=r['source_line_offset'];assert inf[o:o+len(line)]==line
# Hand-selected instruction bytes prove the two signed byte / multiply-129 loops.
anchors={0x136850:'0fbe5500',0x136854:'69ff81000000',0x13685a:'03fa',0x136a00:'0fbe16',0x136a03:'69c081000000',0x136a09:'03c2',0x136a2f:'e8acffffff',0x136a49:'8b14c3',0x136ad8:'8b44c204'}
for v,h in anchors.items():
 expected=bytes.fromhex(h);assert b[offset(v):offset(v)+len(expected)]==expected,(hex(v),b[offset(v):offset(v)+len(expected)].hex())
for x in j['relative_call_candidates']['0x136a20']:
 o=offset(x['va']);assert b[o]==0xe8;assert x['va']+5+int.from_bytes(b[o+1:o+5],'little',signed=True)==0x136a20
for p,h in j['inputs'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
# Reject two false fixtures: wrong multiplier and altered byte anchor.
assert all(poly(r['key'])!=sum(c*pow(128,len(r['key'])-n-1,2**32) for n,c in enumerate(r['key'].encode()))%2**32 for r in j['entries'])
assert b[offset(0x136a03):offset(0x136a03)+6]!=bytes.fromhex('69c080000000')
print('PASS: independent offset mapping, polynomial, source and machine bytes; 2 negative fixtures; 0 route promotions.')
