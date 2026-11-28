from pathlib import Path
import struct,hashlib,json,sys,math
import capstone
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent
EXPECTED='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
def require_hash(b):
 if hashlib.sha256(b).hexdigest()!=EXPECTED:raise ValueError('XBE source hash mismatch')
b=(ROOT/'extracted/disc/default.xbe').read_bytes();require_hash(b)
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def blob(v,n):
 hits=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]]
 if n<0 or len(hits)!=1:raise ValueError('unmapped or ambiguous VA span')
 s=hits[0];o=s[3]+v-s[1];return b[o:o+n]
def dw(v):return struct.unpack('<I',blob(v,4))[0]
def string(v):
 out=bytearray()
 while blob(v,1)!=b'\0':out+=blob(v,1);v+=1
 return out.decode('ascii')
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def capture(a,z):
 ds=list(md.disasm(blob(a,z-a),a));p=a
 for i in ds:
  if i.address!=p:raise ValueError('decode gap')
  p+=i.size
 if p!=z:raise ValueError(f'decode end mismatch {a:x} {p:x} {z:x}')
 return {'start':hex(a),'end_exclusive':hex(z),'bytes':blob(a,z-a).hex(),'instructions':[{'va':hex(i.address),'bytes':i.bytes.hex(),'asm':i.mnemonic+' '+i.op_str} for i in ds]}
RANGES={
 'stat_reset':(0x1c11b0,0x1c11ea),'numerator_set':(0x1c11f0,0x1c1221),'numerator_add':(0x1c1230,0x1c1268),'denominator_set':(0x1c1270,0x1c12a1),
 'stat_formatter':(0x1c12b0,0x1c1608),'float32_truncate':(0x17a630,0x17a63d),'story_label_value_separation':(0x1439b0,0x143a21),
 'stuntmen_ratio':(0x6b5d8,0x6b665),'stuntmen_saved_increment':(0x6c33a,0x6c381),'stuntmen_other_increment':(0x6c474,0x6c477),
 'ninja_save_ratio':(0x7c50c,0x7c5d6),'ninja_saved_increment':(0x7d492,0x7d4f1),
 'piranha_ratio':(0x5181a,0x518cd),'piranha_hit_increment':(0x533ea,0x53419),'piranha_other_increment':(0x52427,0x5242d),
 'ninja_knock_denominator':(0x5fdc0,0x5fe41),'ninja_knock_increment':(0x60afc,0x60b7b),
 'gold_write':(0x48917,0x4898c),'gold_write_second':(0x48d50,0x48daf),
 'taunt_denominator_only':(0x196900,0x196944),'taunt_both':(0x196aa0,0x196b1b),'taunt_denominator_only_alt':(0x1995a0,0x1995f6),'taunt_both_alt':(0x199600,0x19968d),
 'wooden_increment':(0x1d378d,0x1d37c4)}
# No output is considered proof outside the exact bounded ranges above.
rows=[{'index':i,'key':string(dw(0x346698+4*i)),'format_type':dw(0x346750+4*i),'numerator_offset':hex(8+36*i),'denominator_offset':hex(24+36*i)} for i in range(46)]
r={'schema':1,'source_sha256':EXPECTED,'static_only':True,'source_guards':{},'rows':rows,'format_dispatch':[hex(dw(0x1c1608+4*i)) for i in range(6)],'evidence':{k:capture(*v) for k,v in RANGES.items()},'format_bytes':{hex(a):blob(a,n).hex() for a,n in [(0x2ec564,6),(0x2d9814,10),(0x2d9820,10),(0x2d97dc,10),(0x2d97d0,10)]}}
for p in ['extracted/disc/default.xbe','extracted/jam/global_en/strings.inf','extracted/jam/global_en/fontstyle.txt']:
 f=ROOT/p
 if f.exists():r['source_guards'][p]=hashlib.sha256(f.read_bytes()).hexdigest()
# Independent failure cases; never mutate source.
tests=[]
def rejects(name,fn):
 try:fn()
 except (ValueError,AssertionError):tests.append({'test':name,'passed':True});return
 raise AssertionError(name+' accepted')
rejects('mutated source rejected',lambda:require_hash(bytes([b[0]^1])+b[1:]))
rejects('unmapped VA rejected',lambda:blob(0,1))
rejects('negative span rejected',lambda:blob(0x1c12b0,-1))
rejects('split instruction rejected',lambda:capture(0x17a630,0x17a634))
assert [r['rows'][i]['format_type'] for i in [14,16,17,20,22,29]]==[2]*6
assert r['rows'][2]['format_type']==0
assert r['format_dispatch']==['0x1c12f0','0x1c1316','0x1c139b','0x1c13f7','0x1c14a6','0x1c156f']
# Nonnegative finite illustrative model, not CRT tie semantics or x86 execution.
def truncate32(v):return math.trunc(struct.unpack('<f',struct.pack('<f',v))[0])
def timeparts(v):s=truncate32(v);return s//60,s%60
assert timeparts(59.9)==(0,59) and timeparts(60.9)==(1,0) and timeparts(3600)==(60,0)
assert truncate32(2.9)==2 and truncate32(-2.9)==-2
assert (2/5*100)==40 and (0 if 0+0==0 else None)==0
assert blob(0x17a635,6).hex()=='f30f2c442400'
r['tests']=tests+[{'test':'table joins, time truncation and non-tie ratio examples','passed':True}]
for p,h in r['source_guards'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
if '--write' in sys.argv:
 with (OUT/'report.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2)
else:
 old=json.loads((OUT/'report.json').read_text(encoding='utf-8'));assert r==old
print(json.dumps({'ok':True,'evidence_ranges':len(RANGES),'stat_rows':len(rows),'tests':r['tests']}))



