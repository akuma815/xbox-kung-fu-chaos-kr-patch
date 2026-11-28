"""Independent source-field oracle; not native x86 emulation or renderer equivalence."""
import json,struct
from pathlib import Path
from builder import OwnedCaption,Resource,ABC_SHA,TEX_SHA,F32,U,F,TEXT,SIZE
W=Path(__file__).resolve().parent

def fixture():
 b=json.loads((W/'asset_bindings.json').read_text(encoding='utf-8'))
 return b,Resource('ABC',0x20000000,7,'ABC',ABC_SHA,descriptor_address=0x21000000),Resource('texture',0x22000000,11,'texture',TEX_SHA)

def check_fields(c,bindings,abc,texture):
 m=c.mem;s=c.s;base=c.base;t=s['text object'];rec={r['codepoint']:r for r in bindings['records']};h=bindings['abc_header'];checks=[]
 def equal(label,a,b):assert a==b,(label,a,b);checks.append(label)
 # Independent expected stores from constructor136AF0, style4 and owned literal policy.
 expected={0:0x2ef3f8,0xc:5,0x14:base+s['literal UTF16 with NUL'],0x18:2,0x1c:4,0x20:1,0x30:0xffc8c8c8,0x34:0xaa222222,0x68:4}
 for off,v in expected.items():equal('text+'+hex(off),U(m,t+off),v)
 for off,v in [(0x28,1.),(0x2c,0.),(0x5c,F32(.9)),(0x60,F32(.9))]:equal('text float '+hex(off),F(m,t+off),v)
 equal('Wonk local override',m[t+0x24],0);equal('not yet visible',m[t+0x38],0);equal('borrowed literal',m[t+0x39],0);equal('plain control mode',m[t+0x3a],1);equal('no control objects',m[t+0x64],0)
 equal('UTF16',bytes(m[s['literal UTF16 with NUL']:s['literal UTF16 with NUL']+12]),(TEXT+'\0').encode('utf-16le'))
 c.verify_graph();checks.append('private doubly linked list')
 # Native template38750 followed by387C0, then glyph setter136240 and14E00/14E50.
 template={0:0x147,4:0,8:0,0xc:0,0x10:0,0x14:0,0x18:0x8006,0x1c:0x302,0x20:0x303,0x24:3,0x28:2,0x2c:2,0x30:2}
 mapping={4:0,8:4,0xc:8,0x10:0xc,0x14:0x10,0x18:0x14,0x1c:0x18,0x20:0x1c,0x24:0x20,0x30:0x24,0x34:0x28,0x38:0x2c,0x3c:0x30}
 for i,ch in enumerate(TEXT):
  g=s[f'glyph{i}'];r=rec[ord(ch)];uv=r['values'][:4]
  for off,v in {0:0x2ef3e8,0xf4:h[1],0xf8:h[6],0xfc:h[5],0x100:abc.address+28,0x108:abc.address+r['offset']}.items():equal(f'glyph{i}+{off:x}',U(m,g+off),v)
  equal(f'glyph{i} code',struct.unpack_from('<H',m,g+0x104)[0],ord(ch));equal(f'glyph{i} scale',F(m,g+0x114),F32(.9))
  for layer,so,color in [('foreground',4,0xffc8c8c8),('shadow',0x7c,0xaa222222)]:
   sprite=g+so;geo=s[f'glyph{i}:{layer} geometry']
   ex={0:0x3098d0,0x28:0x7f,0x2c:0x204,0x40:texture.address,0x44:0,0x50:base+geo}
   ex.update({dst:template[src] for dst,src in mapping.items()})
   for off,v in ex.items():equal(f'{i}{layer} sprite+{off:x}',U(m,sprite+off),v)
   for off in [0x48,0x4c]:equal(f'{i}{layer} UVscale+{off:x}',F(m,sprite+off),1.)
   expected_geo=bytearray(0x68)
   def ef(o,v):struct.pack_into('<f',expected_geo,o,F32(v))
   def eu(o,v):struct.pack_into('<I',expected_geo,o,v)
   ef(0x10,F32(r['values'][5]*F32(.9)));ef(0x14,F32(23*F32(.9)))
   for off in [0xc,0x20,0x34,0x48,0x5c]:eu(off,color)
   # 388E9..FE replaces the37BD0 centered corners with exact0/1 rectangle corners.
   for off in [0x30,0x40,0x44,0x54]:ef(off,1.)
   for off,v in zip([0x24,0x28,0x38,0x3c,0x4c,0x50,0x60,0x64],[uv[0],uv[1],uv[0],uv[3],uv[2],uv[3],uv[2],uv[1]]):ef(off,v)
   equal(f'{i}{layer} all104 geometry bytes',bytes(m[geo:geo+0x68]),bytes(expected_geo))
 return checks

if __name__=='__main__':
 b,a,t=fixture();c=OwnedCaption().prepare(b,a,t,(1,1,5,6));checks=check_fields(c,b,a,t)
 out={'scope':'independently written source-field oracle; no native execution','field_checks':len(checks),'field_names':checks,'arena_bytes':SIZE,'state':c.state,'native_layout_verified':False,'native_resource_API_verified':False,'native_semantic_equivalence':False,'arena_sha256':__import__('hashlib').sha256(c.mem).hexdigest(),'synthetic_addresses':True,'pending':'layout positioning, ABI/resource integration and machine-code verification'}
 s=json.dumps(out,indent=2)+'\n';p=W/'field_verification.json'
 import sys
 if '--check' in sys.argv:assert p.read_text()==s
 else:
  with p.open('x') as f:f.write(s)
 print('PASS',len(checks),'field/geometry checks; hidden layout-pending object only')
