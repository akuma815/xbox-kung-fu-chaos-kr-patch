from pathlib import Path
import sys,struct,hashlib,json,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent; R=D.parents[1]
sys.path.insert(0,str(R/'work/video_subtitle_path_001'))
from trace import b,ss,off,capstone
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
iso=R/'build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso'
with iso.open('rb') as f:f.seek(91541504);current=f.read(len(b))
assert H(current)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
ranges=[('constructor',0x139cb0,0x139d2f),('allocation',0x14d443,0x14d462),('draw',0x13a0d0,0x13a13a),('destructor',0x139d50,0x139dd1),('transition',0x13a2b0,0x13a389),('base_constructor',0x15cce0,0x15cd4b),('base_transition',0x15cf40,0x15d071),('text_factory_keyed',0x137fd0,0x138055),('text_factory_literal',0x138060,0x1380d3),('text_constructor',0x136af0,0x136de7),('glyph_word_input',0x136240,0x136265),('glyph_binary_search',0x136330,0x13638b),('glyph_resources',0x136bed,0x136cdb),('text_destructor',0x136df0,0x136e4b),('text_layout',0x1375e0,0x137653),('text_draw',0x136f60,0x137023),('time_wrapper',0x24f663,0x24f67f),('time_kernel',0x24e8c7,0x24e8d6)]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
rr=[]
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a]; ii=list(md.disasm(raw,a)); assert sum(x.size for x in ii)==len(raw),n; assert current[off(a):off(a)+len(raw)]==raw
 rr.append(dict(name=n,start=hex(a),end=hex(z),file_offset=off(a),sha256=H(raw),hex=raw.hex(),instructions=[dict(va=hex(x.address),hex=x.bytes.hex(),op=x.mnemonic+' '+x.op_str) for x in ii]))
# Actual current009 resource, no use of selected_for_game_build labels as evidence.
group=(R/'work/integrated_development_image_009/global_en.group').read_bytes()
s=importlib.util.spec_from_file_location('j',R/'work/integrated_development_image_005/jam005.py');j=importlib.util.module_from_spec(s);s.loader.exec_module(j)
mem=j.parse(group,(4096,58)); abc=mem['fe_font_simple.abc']['data']; count=struct.unpack_from('<I',abc,24)[0]
codes=[struct.unpack_from('<H',abc,28+24*i+22)[0] for i in range(count)]
assert codes[1:]==sorted(codes[1:]) and len(codes[1:])==len(set(codes[1:]))
# Confirm ABC record code representation from existing candidate inventory, and retain complete raw matching records.
glyphs=[]
for ch in '\ub77c\uc774\ud2b8!':
 cp=ord(ch); matches=[]
 for i in range(count):
  rec=abc[28+24*i:28+24*(i+1)]
  if struct.unpack_from('<H',rec,22)[0]==cp:matches.append(dict(index=i,hex=rec.hex()))
 glyphs.append(dict(codepoint=cp,character=ch,records=matches))
 assert len(matches)==1,(cp,len(matches))
# Concrete hook windows. Six-byte entry detours contain no original relative instruction.
hooks=[]
for name,a,z in [('draw_seam',0x13a108,0x13a10e),('destructor_entry',0x139d50,0x139d59),('init_base_call',0x139de7,0x139dec),('transition_base_call',0x13a2b4,0x13a2b9)]:
 hooks.append(dict(name=name,start=hex(a),end=hex(z),offset=off(a),expected_hex=b[off(a):off(a)+z-a].hex()))
# Small pure host timing model; arbitrary development interval, not claimed speech alignment.
def active(now,start,ready,alive,phase,enabled=True):
 if not enabled or not ready or not alive or phase not in (1,2) or now<start:return False
 dt=now-start
 return 10000000<=dt<30000000
cases=[(9999999,0,True,True,2,False),(10000000,0,True,True,2,True),(29999999,0,True,True,2,True),(30000000,0,True,True,2,False),(15000000,0,False,True,2,False),(15000000,0,True,False,2,False),(15000000,0,True,True,3,False),(15000000,0,True,True,4,False),(15000000,0,True,True,5,False),(0,1,True,True,2,False),(2**32+15000000,2**32,True,True,2,True)]
for *args,want in cases:assert active(*args)==want
# Isolated branch bytes only, no XBE candidate. Validate exact branch target at proposed payload VA.
new_va=(max(s[1]+s[2] for s in ss)+0xfff)&~0xfff
jump=b'\xe9'+struct.pack('<i',new_va-(0x13a108+5))+b'\x90'
ins=list(md.disasm(jump,0x13a108));assert ins[0].mnemonic=='jmp' and int(ins[0].op_str,16)==new_va and sum(x.size for x in ins)==6
plan=json.loads((R/'build/poc_integrated_1010_009/expected_writes.json').read_bytes())
xwrites=[w for w in plan['writes'] if 91541504<=w['offset']<91541504+len(b)]
r=dict(scope='Design evidence and synthetic checks only; no game binary emitted or executed',original_sha256=H(b),current009_sha256=H(current),ranges=rr,hooks=hooks,current_group_sha256=H(group),current_simple_abc_sha256=H(abc),glyphs=glyphs,existing_xbe_writes=xwrites,proposed_new_section_va=hex(new_va),proposed_new_section_file_offset=hex((len(b)+0xfff)&~0xfff),section_count=len(ss),header_table_end=hex(0x36c+len(ss)*56),header_logo_end=hex(struct.unpack_from('<I',b,0x170)[0]-0x10000+struct.unpack_from('<I',b,0x174)[0]),pe_header_offset=hex(struct.unpack_from('<I',b,0x13c)[0]-0x10000),synthetic_tests=len(cases),sample_rel32_hex=jump.hex(),source_unchanged=H((R/'extracted/disc/default.xbe').read_bytes())==H(b))
raw=(json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode()
if '--check' in sys.argv:assert (D/'evidence.json').read_bytes()==raw
else:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
print(json.dumps({k:r[k] for k in ['scope','current009_sha256','proposed_new_section_va','proposed_new_section_file_offset','synthetic_tests','source_unchanged']}))




