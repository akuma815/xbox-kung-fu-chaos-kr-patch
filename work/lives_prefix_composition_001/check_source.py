"""Read-only source checker. Only creates evidence in this script's new analysis directory.
--verify performs no writes. No XBE/resource/ISO generation is implemented.
"""
from pathlib import Path
import sys,json,struct,hashlib,capstone
O=Path(__file__).resolve().parent
R=O.parent.parent
source=R/'extracted/disc/default.xbe'
b=source.read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
EXPECTED='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
assert sha(b)==EXPECTED
u=lambda p:struct.unpack_from('<I',b,p)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(p):
 for s in ss:
  if s[3]<=p<s[3]+s[4]:return hex(s[1]+p-s[3])
 return None
def cstr(v):
 p=off(v);return b[p:b.index(0,p)].decode('ascii')
def region(a,z):
 raw=b[off(a):off(a)+z-a]
 return dict(va_start=hex(a),va_end_exclusive=hex(z),file_start=hex(off(a)),size=len(raw),hex=raw.hex(),sha256=sha(raw))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 r=region(a,z);ii=list(md.disasm(bytes.fromhex(r['hex']),a))
 assert sum(i.size for i in ii)==z-a,(hex(a),hex(z))
 r['instructions']=[dict(va=hex(i.address),hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]
 return r
def matches(v):
 needle=struct.pack('<I',v);res=[];p=0
 while True:
  p=b.find(needle,p)
  if p<0:break
  res.append(dict(file_offset=hex(p),va=va(p),aligned_dword=p%4==0));p+=1
 return res
ranges={'caller_uncapped_prefix':(0x196b20,0x196bb1),'caller_capped_actor_prefix':(0x198500,0x1985d8),'mode_filter_forwarder':(0x196150,0x19617a),'popup_constructor':(0xb0440,0xb04a0),'popup_selector':(0x17e3c0,0x17e4c2),'popup_split':(0x17d8b0,0x17da56),'alphabet_factory':(0x16fb10,0x16fb8d),'alphabet_select':(0x16fbd0,0x16fc9d),'alphabet_layout':(0x16fca0,0x16fe70),'sprintf_wrapper':(0x208428,0x208480),'format_parser':(0x20b08b,0x20b7f2)}
evidence={k:dis(*v) for k,v in ranges.items()}
alphabet=[]
for i in range(47):
 a=0x35d2d8+i*40;p=u(off(a+4));alphabet.append(dict(index=i,token=chr(u(off(a))),texture=cstr(p) if p else None,width=struct.unpack_from('<f',b,off(a+8))[0],height=struct.unpack_from('<f',b,off(a+12))[0],raw=region(a,a+40)))
first={}
for r in alphabet:first.setdefault(r['token'],r)
assert set('lL-0123456789')<=set(first)
assert [r['index'] for r in alphabet if r['token']=='l']==[15]
assert b[off(0x2dca78):off(0x2dca78)+4]==b'%dl\0'
assert [x['va'] for x in matches(0x2dca78)]==['0x196b87','0x1985b0']
assert not any(matches(v) for v in range(0x2dca79,0x2dca7c))
# Source-algorithm model, not execution of the game or its formatter.
def case(n):
 old=str(n)+'l';new='l'+str(n)
 oi=[first[c]['index'] for c in old];ni=[first[c]['index'] for c in new]
 ow=sum(first[c]['width'] for c in old);nw=sum(first[c]['width'] for c in new)
 assert ow==nw and len(old)==len(new) and ni==[oi[-1]]+oi[:-1]
 return dict(signed_value=n,source=old,candidate=new,source_indices=oi,candidate_indices=ni,tokens=len(new),bytes_with_nul=len(new)+1,within_eight_tokens=len(new)<=8,width_units=nw)
values=set(range(0,101))|{-2147483648,2147483647,-1,-2}
for k in range(1,10):
 for d in [-1,0,1]:
  for sign in [-1,1]:
   n=sign*(10**k+d)
   if -2147483648<=n<=2147483647:values.add(n)
tests=[case(n) for n in sorted(values)]
assert all(case(n)['within_eight_tokens'] for n in range(2,100))
# Complete signed-int32 decimal length classes: positive up to ten digits,
# negative up to ten digits plus minus. Label always adds one token.
classes=[]
for sign in [1,-1]:
 for digits in range(1,11):
  low=0 if digits==1 and sign==1 else 10**(digits-1)
  high=min(10**digits-1,2147483647 if sign==1 else 2147483648)
  lo,hi=(low,high) if sign==1 else (-high,-low)
  count=1+digits+(sign==-1)
  classes.append(dict(signed_min=lo,signed_max=hi,tokens=count,bytes_with_nul=count+1,capacity_pass=count<=8))
inputs={}
for p in ['work/hud_graphics_consumer_context_001/context.json','work/hud_graphics_consumer_context_001/REPORT.md','extracted/jam/global_en/global_en.txd']:
 raw=(R/p).read_bytes();inputs[p]=dict(size=len(raw),sha256=sha(raw))
result=dict(schema=1,status='UNSELECTED_BLOCKED_FOR_IMPLEMENTATION',source_sha256=sha(b),source_size=len(b),source_sections=[list(s) for s in ss],input_hashes=inputs,write_plan=dict(status='UNSELECTED; DO NOT APPLY',va_start='0x2dca78',va_end_exclusive='0x2dca7c',file_start=hex(off(0x2dca78)),file_end_exclusive=hex(off(0x2dca78)+4),expected_hex='25646c00',candidate_hex='6c256400',size=4,changes_at_relative_offsets=[0,1,2],preserve_nul_at_relative_offset=3,allowed_padding_bytes=0,resource_edit='None specified or authorized by this plan',blocker='Unbounded formatted int32 domain can exceed eight graphic tokens; actor guard does not constrain distinct formatted shared field.'),neighbors=region(0x2dca70,0x2dca80),absolute_pointer_audit={hex(v):matches(v) for v in range(0x2dca74,0x2dca7d)},reference_scope='All byte offsets in original XBE searched for exact 32-bit little-endian addresses of source and each suffix; decoded both instruction-contained hits. No absolute table/suffix hit. This is an audit, not whole-program pointer/computed-address completeness.',alphabet47=alphabet,evidence=evidence,numeric_tests=tests,signed_int32_length_classes=classes,test_count=len(tests),model_scope='All 98 values 2..99 enumerated, 0..100 and signed decimal boundaries tested. Complete int32 token-capacity partition proved by decimal-length classes; not 2^32 concrete game executions.',format_rules='Literal l emits as-is; %d consumes one signed int32, decimal, no specified width/precision, no space. Original NUL remains.',source_unchanged_after=sha(source.read_bytes()))
assert result['source_unchanged_after']==EXPECTED
encoded=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf8')
if '--verify' in sys.argv:
 assert (O/'evidence.json').read_bytes()==encoded
 print('PASS: exact evidence reproduced; original XBE unchanged;',len(tests),'numeric cases; 20 int32 width classes; candidate BLOCKED/UNSELECTED')
else:
 assert not (O/'evidence.json').exists()
 (O/'evidence.json').write_bytes(encoded)
 print('Created evidence.json; original XBE unchanged; candidate BLOCKED/UNSELECTED')

