from pathlib import Path
import struct,json,hashlib,capstone
W=Path(__file__).parent;R=W.parents[2];b=(R/'extracted/disc/default.xbe').read_bytes()
u=lambda q:struct.unpack_from('<I',b,q)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(q):
 for s in ss:
  if s[3]<=q<s[3]+s[4]:return s[1]+q-s[3]
 return None
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
for target in [0x2dbdb4,0x198ad0,0x131200]:
 print('REF',hex(target),[(hex(va(q) or q),hex(q)) for q in range(len(b)-3) if u(q)==target])
for a,z in [(0x2dbd60,0x2dbe00)]:
 for p in range(a,z,4):print(hex(p),hex(u(off(p))))
refs=[]
for q in range(len(b)-3):
 t=u(q)
 if 0x2dbc00<=t<=0x2dbe10:refs.append((hex(va(q) or q),hex(t)))
print('TABREF',refs)
for a,z in [(0x2dbc00,0x2dbd60)]:
 for p in range(a,z,4):print(hex(p),hex(u(off(p))))
def dump(a,z):
 print('DUMP',hex(a),hex(z))
 for i in md.disasm(b[off(a):off(z)],a):print(hex(i.address),i.bytes.hex(),i.mnemonic,i.op_str)
dump(0x198250,0x198350)
dump(0xb26a0,0xb2700)
slot=[]
for s in ss:
 if not s[0]&4:continue
 for q in range(s[3],s[3]+s[4]-3):
  if b[q]==0xff and b[q+1] in range(0x50,0x58) and b[q+2]==0x54:slot.append(va(q))
print('SLOT54',list(map(hex,slot)))
dump(0x130ae0,0x130b80)
dump(0x9eb40,0x9eb80)
dump(0xa9160,0xa91a0)
print('CTORCALLS')
for s in ss:
 if not s[0]&4:continue
 for q in range(s[3],s[3]+s[4]-5):
  if b[q] in (0xe8,0xe9) and va(q)+5+struct.unpack_from('<i',b,q+1)[0]==0x198290:print(hex(va(q)));dump(va(q)-20,va(q)+24)
windows=[(0x198b03,0x198b69),(0x131325,0x13132a)]
entry=next(x for x in json.loads((R/'work/remaining_text_population_001/disc_scope.json').read_text()) if x['path']=='default.xbe')
with (R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso').open('rb') as f:
 f.seek(entry['offset']);cur=f.read(entry['size'])
res={'source_sha256':hashlib.sha256(b).hexdigest(),'current011_xbe_sha256':hashlib.sha256(cur).hexdigest(),'windows':[]}
for a,z in windows:
 rel=[];absolute=[]
 for s in ss:
  if not s[0]&4:continue
  for q in range(s[3],s[3]+s[4]):
   v=va(q);n=0;op=b[q]
   if op in (0xe8,0xe9) and q+5<=s[3]+s[4]:n=5;t=v+n+struct.unpack_from('<i',b,q+1)[0]
   elif op==15 and q+6<=s[3]+s[4] and 0x80<=b[q+1]<=0x8f:n=6;t=v+n+struct.unpack_from('<i',b,q+2)[0]
   elif q+2<=s[3]+s[4] and (op in (0xeb,0xe0,0xe1,0xe2,0xe3) or 0x70<=op<=0x7f):n=2;t=v+n+struct.unpack_from('<b',b,q+1)[0]
   if n and a<=t<z:rel.append({'source':hex(v),'target':hex(t),'hex':b[q:q+n].hex()})
 for q in range(len(b)-3):
  if a<=u(q)<z:absolute.append({'source':hex(va(q) or q),'target':hex(u(q))})
 assert b[off(a):off(z)]==cur[off(a):off(z)]
 res['windows'].append({'start':hex(a),'end':hex(z),'source_hex':b[off(a):off(z)].hex(),'current_match':True,'relative_candidates':rel,'absolute_candidates':absolute})
res['code']={}
for name,a,z in [('producer',0x198ad0,0x198be5),('draw',0x131200,0x131344),('vtable_install',0x198290,0x1982ad),('award_dispatch',0xa917c,0xa9188),('draw_caller',0xb26ab,0xb26ec)]:
 raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw)
 res['code'][name]=[{'va':hex(i.address),'hex':i.bytes.hex(),'text':i.mnemonic+' '+i.op_str} for i in ii]
 assert raw==cur[off(a):off(z)]
res['vtable']={'address':'0x2dbd60','slot':'0x54','slot_address':'0x2dbdb4','target':hex(u(off(0x2dbdb4))),'source_hex':b[off(0x2dbdb4):off(0x2dbdb4)+4].hex(),'current_match':b[off(0x2dbdb4):off(0x2dbdb4)+4]==cur[off(0x2dbdb4):off(0x2dbdb4)+4]}
(W/'evidence.json').write_text(json.dumps(res,indent=2))
print('RESULT',json.dumps(res['windows']))
print('DRAWABS SECTION',[(hex(s[1]),hex(s[2]),hex(s[0])) for s in ss if s[1]<=0x265984<s[1]+s[4]])
print('DRAWABS HEX',b[off(0x265960):off(0x2659b0)].hex())
dump(0x265960,0x2659b0)
for s in ss:
 try:
  q=off(s[5]); name=b[q:q+40].split(b'\0')[0]
 except: name=b'?'
 print('SECTION',name,list(map(hex,s)))
for s in ss:print('NAME',b[s[5]-u(0x104):s[5]-u(0x104)+25].split(b'\0')[0],hex(s[1]))
print('AUDIOREFS',[(hex(va(q) or q),hex(u(q))) for q in range(len(b)-3) if 0x265000<=u(q)<0x266000])
refs={}
for q in range(len(b)-3):
 t=u(q)
 if 0x264000<=t<0x265984:refs.setdefault(t,[]).append(va(q) or q)
print('BOUNDEDTABLEREFS',[(hex(t),list(map(hex,qq))) for t,qq in sorted(refs.items())])
