from pathlib import Path
import struct,hashlib,json,re,sys
import capstone
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
def read(p):
 b=(R/p).read_bytes();inputs[p]=sha(b);return b
ident=json.loads(read('work/adventure_4star_speech_transcription_001/source_identity.json'))
for p in ['work/adventure_4star_speech_transcription_001/REPORT.md','work/full_team_label_route_002/report.md','work/closing_speech_path_001/REPORT.md','work/closing_speech_path_001/ADDENDUM_002.md','work/closing_speech_path_001/ADDENDUM_003.md']:read(p)
expected=['750a5e253aa33bd2494f3cec8c2193a73cdf0d2134c30da34c183e994e1d9f0a','241fe77e4c07889e1d85200ff212233ccae15a2b9b2022f93fba1b3119007402']
items=[]
for i,h in enumerate(expected,1):
 p=f'work/adventure_4star_speech_transcription_001/{i:02}_source.wav';b=read(p);assert sha(b)==h
 assert b[:4]==b'RIFF' and b[8:12]==b'WAVE' and struct.unpack_from('<I',b,4)[0]+8==len(b)
 q=12;chunks=[]
 while q<len(b):
  assert q+8<=len(b);tag=b[q:q+4].decode('ascii');n=struct.unpack_from('<I',b,q+4)[0];end=q+8+n;assert end<=len(b);v=b[q+8:end]
  c=dict(tag=tag,header_offset=q,payload_offset=q+8,payload_size=n,end=end,sha256=sha(v))
  if tag!='data':c['hex']=v.hex()
  if tag=='spch':
   count=struct.unpack_from('<I',v)[0];assert n==4+4*count
   records=[dict(offset=q+12+4*j,hex=v[4+4*j:8+4*j].hex(),low16=a,byte2=x,byte3=y) for j,(a,x,y) in enumerate(struct.iter_unpack('<HBB',v[4:]))]
   c.update(count=count,records=records,low16_sum=sum(x['low16'] for x in records),ascii_runs_ge4=[m.group().decode() for m in re.finditer(rb'[ -~]{4,}',v)])
   assert c['low16_sum']==65535 and all(x['byte2'] in (0,127) for x in records) and all(x['byte3']==0 for x in records if x['byte2']==0)
  chunks.append(c);q=end+(n&1)
 assert q==len(b) and [c['tag'] for c in chunks]==['fmt ','data','spch']
 items.append(dict(path=p,size=len(b),sha256=h,iso_offset=[22921216,23265280][i-1],chunks=chunks))
b=read('extracted/disc/default.xbe');assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+56*i) for i in range(u(0x11c))]
def off(a):
 s=next(s for s in ss if s[1]<=a<s[1]+s[4]);return s[3]+a-s[1]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);ranges=[]
for a,z in [(0x1a2310,0x1a2476),(0x1a2570,0x1a2610)]:
 raw=b[off(a):off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(x.size for x in ins)==len(raw)
 ranges.append(dict(start=hex(a),end=hex(z),file_offset=off(a),sha256=sha(raw),hex=raw.hex(),instructions=[f'{x.address:x}: {x.mnemonic} {x.op_str}' for x in ins]))
res=dict(schema_version=1,inputs=inputs,source_identity_prior=ident,wavs=items,exact_tag_literal_search=dict(scope='whole original extracted XBE bytes; not exhaustive semantic control-flow analysis',spch=[m.start() for m in re.finditer(b'spch',b)],hcps=[m.start() for m in re.finditer(b'hcps',b)]),ranges=ranges,consumer_status='unresolved; captured generic RIFF reader only receives RIFF/fmt/data requests',runtime_observed=False)
raw=(json.dumps(res,ensure_ascii=False,indent=2)+'\n').encode()
if '--write' in sys.argv:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
else:assert (D/'evidence.json').read_bytes()==raw
print('PASS: two source identities, all six chunk boundaries, 49 binary records, two low16 sums of 65535, original XBE identity and exact reader ranges')
