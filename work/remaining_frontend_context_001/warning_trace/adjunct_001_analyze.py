"""Source-only adjunct; never rewrites pinned warning artifacts."""
import sys
sys.dont_write_bytecode=True
import runpy,json,hashlib,re,struct,capstone
from pathlib import Path
D=Path(__file__).resolve().parent
d=runpy.run_path(str(D/'inspect.py')); R,b,off=d['R'],d['b'],d['off']
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[('cursor_dispatch',0x14e340,0x14e3fb),('cursor_factory',0x150840,0x1508a3),('cursor_constructor',0x13b810,0x13b82a),('cursor_attribute_entry',0x13bc80,0x13bcba),('dead_complete_parser',0x13bedd,0x13bf4e),('cursor_style_id',0x138220,0x13823d),('cursor_style_load',0x137be3,0x137c06),('cursor_geometry',0x13c83c,0x13c990),('cursor_draw_predicates',0x13ca40,0x13ce4e),('nested_toggle_dispatch',0x14e448,0x14e485),('nested_toggle_factory',0x13e2e0,0x13e343),('toggle_constructor',0x153bf0,0x153cc9),('toggle_property_parser',0x1546cc,0x15472a),('special_team',0x154943,0x15495f),('toggle_style_switch',0x15508b,0x1550be),('toggle_style_ids',0x13823d,0x1382b1),('toggle_create',0x1556f0,0x155720),('toggle_label_factory',0x155ee8,0x156020),('toggle_draw',0x153f37,0x153f90),('text_factory',0x137fd0,0x138055)]
e=[];m=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ii=list(m.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),n
 e.append(dict(id=n,va_start=hex(a),va_end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
vt=[]
for a,n in [(0x2ee45c,11),(0x2e9a18,18)]:
 raw=b[off(a):off(a)+n*4];vt.append(dict(va=hex(a),file_offset=off(a),bytes_hex=raw.hex(),slots=[hex(v) for v in struct.unpack('<'+str(n)+'I',raw)]))
assert vt[0]['slots'][3]=='0x13bc80' and vt[1]['slots'][17]=='0x155df0'
files=[];tags=[];styles=[]
for lang in ('en','fr','de'):
 for p in sorted((R/f'extracted/jam/front_end_{lang}').glob('*.fes')):
  raw=p.read_bytes();t=raw.decode('cp1252');found=[]
  for q in re.finditer(r'<(CURSOR|TOGGLE)\s+([^>]+)>',t):
   attrs=dict(re.findall(r'(\w+)="([^"]*)"',q[2]))
   if attrs.get('deadtext')=='IDS_CHAR_SUBTITLE_ADD_PLAYER' or attrs.get('special')=='SPECIAL_TEAM':found.append(dict(tag=q[1],line=t[:q.start()].count('\n')+1,attributes=attrs,source_tag=q[0]))
  if found:files.append(dict(path=str(p.relative_to(R)),sha256=sha(raw)));tags.extend(dict(path=str(p.relative_to(R)),**f) for f in found)
 p=R/f'extracted/jam/global_{lang}/fontstyle.txt';raw=p.read_bytes();t=raw.decode('cp1252');files.append(dict(path=str(p.relative_to(R)),sha256=sha(raw)))
 for name in ('STYLE_CURSOR_INSTRUCTION','STYLE_TOGGLE_VALUE','STYLE_TOGGLE_VALUE_SELECT'):
  block=re.search(r'CFontStyleTemplate '+name+r'\s*\{[^}]+}',t)[0];assert 'FONT_ORNATE' in block;styles.append(dict(language=lang,name=name,source_block=block))
result=dict(source_xbe_sha256=sha(b),scope='source-only adjunct; pinned warning files not modified',evidence=e,vtables=vt,files=files,tags=tags,styles=styles,findings=dict(cursor_instruction_style=9,deadtext_object_offset='0xf4',completetext_object_offset='0xf8',toggle_value_styles=[11,13],special_team=0),holds=['Cursor +0x80 state producers and caller flag meanings are not exhaustively joined; retain numeric draw predicates.', 'Property virtual string conversion at +0x10 is proven generically but the PLAYER_TEAM enum descriptor and exact returned labels are not joined.', 'IDS_PLAYER_TEAM_*_FULL remain unlinked; enum membership is not a display proof.', 'No runtime or font residency proof.'])
out=D/'adjunct_001_evidence.json'
if len(sys.argv)>1 and sys.argv[1]=='check':assert json.loads(out.read_text(encoding='utf-8'))==result
else:out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert (R/'extracted/disc/default.xbe').read_bytes()==b
print(json.dumps(dict(status='PASS',instruction_ranges=len(e),source_files=len(files),source_tags=len(tags),source_unchanged=True)))
