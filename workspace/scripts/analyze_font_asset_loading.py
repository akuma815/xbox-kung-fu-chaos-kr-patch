from pathlib import Path
import struct,capstone,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
b=(ROOT/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+56*i) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 for i in md.disasm(b[off(a):off(a)+z-a],a):print(hex(i.address),i.mnemonic,i.op_str)
def refs(v):
 p=0;out=[]
 while (p:=b.find(struct.pack('<I',v),p))>=0:
  try:out.append(hex(va(p)))
  except StopIteration:pass
  p+=1
 print(hex(v),out)
def string(v):return b[off(v):].split(b'\0',1)[0].decode('ascii')
# Reproducible report generation uses immutable inputs and owned output files only.
def build_report():
 assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 ranges=[('font_property_registration',0x1063d0,0x10646f),('enum_type_constructor',0x12af20,0x12af7c),('enum_declaration_reader',0x1142b0,0x1143b0),('enum_ordinal_lookup',0x1143b0,0x114412),('enum_property_reader',0x110a30,0x110abd),('font_value_copy',0x136af0,0x136b2a),('font_resource_and_glyph_creation',0x136bed,0x136cdb),('glyph_constructor',0x136150,0x1361c8),('glyph_geometry_uv',0x136240,0x136326),('sprite_constructor',0x387c0,0x3890a),('sprite_texture_resolution',0x38950,0x38a5e),('uv_vertex_writer',0x14e50,0x14f1a),('abc_name_hash',0x194a20,0x194a52),('abc_resident_lookup',0x194a60,0x194add),('texture_dictionary_callback',0x19e7f0,0x19e818),('texture_dictionary_lookup',0x19e820,0x19e87e),('named_texture_lookup',0x1f00a0,0x1f00de),('language_selection',0x174ac0,0x174b88),('group_path_format',0x194c10,0x194c33)]
 evidence=[]
 for name,a,z in ranges:
  raw=b[off(a):off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),name
  evidence.append(dict(id=name,va_start=hex(a),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 tables={}
 for name,v,n in [('abc_names',0x3608d0,4),('texture_keys',0x3608c0,4),('enum_type_vtable',0x2f07f0,17),('cenum_vtable',0x2f16a8,12),('sprite_vtable',0x3098d0,10),('language_jump_table',0x174db8,4)]:
  raw=b[off(v):off(v)+n*4];values=struct.unpack('<'+'I'*n,raw);tables[name]=dict(va=hex(v),file_offset=off(v),bytes_hex=raw.hex(),values=[hex(x) for x in values])
  if name in ['abc_names','texture_keys']:tables[name]['strings']=[string(x) for x in values]
 from analyze_jam import txd
 manifests=json.loads((ROOT/'work/analysis/jam_containers.json').read_text())['containers'];source=[]
 for lang in ['en','de','fr']:
  container=next(c for c in manifests if c['container']==f'global_{lang}.group')
  cb=(ROOT/'extracted/disc'/container['container']).read_bytes();assert hashlib.sha256(cb).hexdigest()==container['sha256']
  td=(ROOT/f'extracted/jam/global_{lang}/global_{lang}.txd').read_bytes();tm=next(m for m in container['members'] if m['name']==f'global_{lang}.txd');assert td==cb[tm['offset']:tm['offset']+tm['size']]
  textures=txd(td)['textures']
  for idx,name in enumerate(tables['abc_names']['strings']):
   p=ROOT/f'extracted/jam/global_{lang}'/name;ab=p.read_bytes();am=next(m for m in container['members'] if m['name']==name);assert ab==cb[am['offset']:am['offset']+am['size']]
   tex=next(t for t in textures if t['name']==tables['texture_keys']['strings'][idx]);to=tex['struct_offset'];w,h=struct.unpack_from('<HH',td,to+80)
   assert len(ab)==28+struct.unpack_from('<I',ab,24)[0]*24
   source.append(dict(language=lang,font_index=idx,abc_path=str(p.relative_to(ROOT)),abc_sha256=hashlib.sha256(ab).hexdigest(),abc_group_offset=am['offset'],abc_header_hex=ab[:28].hex(),metric_height=struct.unpack_from('<I',ab,4)[0],atlas_width_metadata=struct.unpack_from('<I',ab,8)[0],atlas_height_metadata=struct.unpack_from('<I',ab,12)[0],texture_key=tex['name'],texture_width=w,texture_height=h,texture_struct_offset=to,texture_header_hex=td[to:to+92].hex(),txd_sha256=hashlib.sha256(td).hexdigest(),txd_group_offset=tm['offset'],group_sha256=container['sha256']))
 style=(ROOT/'extracted/jam/global_en/fontstyle.txt').read_bytes()
 limits=['Static conditional mapping only; current language, dictionary residency, duplicate-name precedence and all overriding writers were not observed or exhaustively excluded.','ABC lookup is linked to the resident JAM list; the group file read/relocation and texture dictionary upload/lifetime are not fully traced here.','The selected-language suffix is located at 0x382240 and consumed by group path formatting, but all calls loading global language groups and active-runtime language are not proved.','ABC +8/+12 are not read in the inspected glyph-construction/geometry/UV path; this is not a whole-program proof that those fields are unused.','No emulator, UI, focus, input, GPU upload, texture-size-limit, rendered Hangul, clipping or state-transition testing was performed.']
 result=dict(schema_version=1,audit_id='font_asset_loading_001',runtime_verified=False,source_xbe_sha256=hashlib.sha256(b).hexdigest(),fontstyle_sha256=hashlib.sha256(style).hexdigest(),font_enum={'FONT_ORNATE':0,'FONT_NUMBER':1,'FONT_SIMPLE':2,'FONT_SYSTEM':3},tables=tables,source_assets=source,evidence=evidence,conclusions=['Font property is registered at template+0x24 as Enum; its numeric member is +0x28 and copied to text+0x18.','Generic CEnum parser appends declaration tokens; lookup returns zero-based ordinal. FONT order in source is ornate, number, simple, system.','The numeric value indexes parallel ABC filename and texture-name tables. ABC record data pointer flows from resident entry+0x10 through temporary resource pair+4 to glyph constructor.','Geometry height is ABC dword +4 times font scale. ABC dwords +8/+12 are atlas metadata and are not consumed by the inspected glyph path.','UV setter receives the four float values from the glyph record. Sprite flags 0x147 do not set 0x800, so this path skips optional UV rescaling and copies coordinates into quad vertices.','ABC atlas-height metadata 256 to 512 alone does not renormalize stored UVs on this path; an expanded atlas must supply UVs appropriate to its layout.'],unresolved=limits)
 tp=ROOT/'extracted/jam/global_common/types.txt'; tr=tp.read_bytes(); assert b'CEnumType' in tr; result['enum_type_source']={'path':str(tp.relative_to(ROOT)), 'sha256':hashlib.sha256(tr).hexdigest(), 'declaration':next(x.strip() for x in tr.decode('ascii').splitlines() if 'CEnumType' in x)}
 out=ROOT/'work/analysis/font_asset_loading_001.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');assert json.loads(out.read_text(encoding='utf-8'))==result
 assert hashlib.sha256((ROOT/'extracted/disc/default.xbe').read_bytes()).hexdigest()==result['source_xbe_sha256']
 print('REPORT',len(evidence),'ranges;',len(source),'source font records; readback and source hash verified')

if __name__=='__main__':build_report()

