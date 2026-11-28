from pathlib import Path
import json,struct,hashlib,importlib.util,sys
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def mod(path,name):
 s=importlib.util.spec_from_file_location(name,R/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
j=mod('work/integrated_development_image_005/jam005.py','jamread');tx=mod('work/expanded_font_dictionary_007_three_font/stream_parser.py','txread')
sel=json.loads((R/'docs/development_selection_017.json').read_bytes());plan=json.loads((R/'work/integrated_development_image_017/candidate.expected_writes.json').read_bytes())
entry=plan['baseline_filesystem']['global_en.group']
with (R/sel['artifact']).open('rb') as f:
 f.seek(entry['directory_entry_offset']);node=f.read(64);left,right,sector,size,attr,n=struct.unpack_from('<HHIIBB',node);assert node[14:14+n]==b'global_en.group' and sector*2048==entry['offset'] and size==entry['size']
 f.seek(entry['offset']);group=f.read(size)
assert H(group)=='f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15'
mem=j.parse(group,(4096,58));abc=mem['fe_font_simple.abc']['data'];txd=mem['global_en.txd']['data'];alltex=tx.walk(txd);matches=[x for x in alltex if x['name']=='fe_font_simple'];assert len(matches)==1;texture=matches[0]
assert H(abc)=='f0f78229cbc5262efae1459246716aeddc8a0aae69f929318bb597d4eb6a8941'
h=struct.unpack_from('<7I',abc);assert (h[2],h[3])==(texture['width'],texture['height'])==(512,2048)
assert len(abc)==28+24*h[6];records=[]
for i in range(h[6]):
 rec=struct.unpack_from('<4f3hH',abc,28+24*i)
 if rec[-1] in map(ord,'자막 확인'):
  assert all(0<=x<=1 for x in rec[:4]);records.append(dict(index=i,offset=28+24*i,codepoint=rec[-1],raw_hex=abc[28+24*i:52+24*i].hex(),values=rec))
assert len(records)==5 and len({r['codepoint'] for r in records})==5
m=mod('work/closing_speech_path_001/inspect.py','xbe_read');names=[]
for a in [0x3608c0+8,0x3608d0+8]:
 p=struct.unpack_from('<I',m.b,m.off(a))[0];o=m.off(p);names.append(dict(table_va=hex(a),pointer=hex(p),name=m.b[o:m.b.index(0,o)].decode()))
print('names',names)
vtable=[struct.unpack_from('<I',m.b,m.off(0x3098d0)+4*i)[0] for i in range(20)];print('sprite methods',[(hex(4*i),hex(x)) for i,x in enumerate(vtable[:12])])
out=dict(scope='actual selected ISO017 font/atlas bytes, not runtime residency',iso_recorded_sha256=sel['sha256'],group_sha256=H(group),group_extent=entry,abc_sha256=H(abc),abc_header=h,texture=texture,records=records,font_name_tables=names,sprite_vtable=[hex(x) for x in vtable],single_atlas_contract='Exactly one named native texture; record format <4f3hH has no page-selector. Only these five codepoints and this pinned ABC/texture hash are accepted. Alternative page/asset bindings are rejected.',module_pins={p:H((R/p).read_bytes()) for p in ['work/integrated_development_image_005/jam005.py','work/expanded_font_dictionary_007_three_font/stream_parser.py']})
s=json.dumps(out,ensure_ascii=False,indent=2)+'\n';p=W/'asset_bindings.json'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==s
else:
 with p.open('x',encoding='utf-8') as f:f.write(s)
print('PASS actual ISO017 directory, group, ABC, unique single512x2048 texture and five records')


