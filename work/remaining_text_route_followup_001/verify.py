from pathlib import Path
import json,struct,hashlib
D=Path(__file__).resolve().parent;R=D.parents[1];e=json.loads((D/'evidence.json').read_text(encoding='utf-8'));b=(R/'extracted/disc/default.xbe').read_bytes()
def vaoff(v):
 base=int.from_bytes(b[0x104:0x108],'little');table=int.from_bytes(b[0x120:0x124],'little')-base;count=int.from_bytes(b[0x11c:0x120],'little')
 for n in range(count):
  p=table+n*56;a=int.from_bytes(b[p+4:p+8],'little');o=int.from_bytes(b[p+12:p+16],'little');length=int.from_bytes(b[p+16:p+20],'little')
  if a<=v<a+length:return o+v-a
 raise AssertionError(hex(v))
def at(v,raw,data=b):assert data[vaoff(v):vaoff(v)+len(bytes.fromhex(raw))]==bytes.fromhex(raw),hex(v)
def check_core(data):
 # Returned descriptor is saved on the same receiver read by subtitle getter.
 at(0x1553b2,'898694000000',data);at(0x1553bf,'888690000000',data)
 at(0x155552,'898694000000',data);at(0x15555f,'888690000000',data)
 at(0x1560d4,'8a8190000000',data);at(0x1560de,'8b819400000083c00cc3',data)
 at(0x2e9a3c,'c0601500',data);at(0x140b92,'6a03',data)
 # Exact lookup compares the property name at +0x0C, and returns that descriptor.
 at(0x113bb6,'83c00c',data);at(0x113bfe,'8b07',data)
check_core(b)
for p,h in e['inputs'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for x in e['ranges']:
 raw=bytes.fromhex(x['bytes_hex']);assert x['file_offset']==vaoff(x['va']);assert b[x['file_offset']:x['file_offset']+len(raw)]==raw
for x in e['inherited_ranges']:
 raw=bytes.fromhex(x['bytes_hex']);assert b[x['file_offset']:x['file_offset']+len(raw)]==raw
for x in e['literals']+e['vtable_slots']+[e['selector_table']]:
 raw=bytes.fromhex(x['bytes_hex']);assert vaoff(x['va'])==x['file_offset'];assert b[x['file_offset']:x['file_offset']+len(raw)]==raw
for x in e['entries']:
 assert x['source']['key'] in [v['text'] for v in e['literals']]
 assert x['conditional_style']==3 and x['font']=='FONT_SIMPLE' and x['template_scale']==0.8
 assert not x['product_selected'] and not x['runtime_verified']
for va in [0x1553b4,0x1560e0,0x2e9a3c,0x140b93]:
 fixture=bytearray(b);fixture[vaoff(va)]^=1
 try:check_core(fixture)
 except AssertionError:pass
 else:raise AssertionError('changed route accepted')
print('PASS: 12 new / 10 inherited byte ranges, 13 input hashes, core receiver/descriptor/style joins; 4 mutated-route fixtures rejected. Separate byte verifier, not independent human review or runtime test.')
