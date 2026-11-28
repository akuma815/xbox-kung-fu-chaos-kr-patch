from pathlib import Path
import json,struct,hashlib,re,sys,capstone
D=Path(__file__).resolve().parent; R=D.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
F=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]
pins={}
def read(p):
 b=(R/p).read_bytes();pins[p]=H(b);return b
def js(p):return json.loads(read(p))
def ck(v,m):
 if not v:raise AssertionError(m)
def put(n,o):
 raw=(json.dumps(o,ensure_ascii=False,indent=2)+'\n').encode()
 if '--check' in sys.argv:ck((D/n).read_bytes()==raw,n)
 else:
  with (D/n).open('wb' if '--refresh-own-review' in sys.argv else 'xb') as f:f.write(raw)
source=read('extracted/disc/default.xbe');ck(H(source)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635','source XBE')
plan=js('build/poc_integrated_1010_013/expected_writes.json');manifest=js('build/poc_integrated_1010_013/manifest.json');iso=R/'build/poc_integrated_1010_013'/manifest['artifact']
# Read directory entry itself, not only a declared file extent; bounded ISO identity is explicit.
files={}
with iso.open('rb') as f:
 for name in ['default.xbe','global_en.group']:
  e=plan['expected_filesystem'][name];f.seek(e['directory_entry_offset']);d=f.read(14+len(name));left,right,sector,size,attr,namelen=struct.unpack_from('<HHIIBB',d)
  ck(sector*2048==e['offset'] and size==e['size'] and d[14:14+namelen].decode()==name,'actual XDVDFS entry '+name)
  f.seek(e['offset']);files[name]=f.read(size)
current=files['default.xbe'];g=files['global_en.group'];ck(g==read('work/integrated_development_image_013/global_en.group'),'persisted global')
# Independent section mapper and fresh capstone decode.
def offset(b,va,n=1):
 base=struct.unpack_from('<I',b,0x104)[0];cnt,table=struct.unpack_from('<II',b,0x11c)
 for i in range(cnt):
  _,v,vs,o,sz=struct.unpack_from('<5I',b,table-base+i*56)
  if v<=va and va+n<=v+sz:return o+va-v
 raise AssertionError(hex(va))
def data(b,a,z):o=offset(b,a,z-a);return b[o:o+z-a]
regions=[('selector',0x15f290,0x15f30d),('forward',0x155270,0x15540c),('reverse',0x155410,0x1555ac),('getter',0x1560c0,0x156110),('screen',0x14f6f0,0x14f834),('subtitle',0x140b50,0x140c20),('lookup',0x113ba0,0x113c07),('registration_combat',0xfe6fc,0xfe739),('registration_kills',0x1004c6,0x100509),('registration_mojo',0x100554,0x100597),('registration_wood',0x1005e2,0x100625),('registration_points',0x100670,0x1006b3)]
decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);decoded=[];ins={}
for name,a,z in regions:
 b=data(source,a,z);ck(b==data(current,a,z),name+' current013 equality');ii=list(decoder.disasm(b,a));ck(sum(x.size for x in ii)==len(b),'decode completeness')
 decoded.append(dict(name=name,va=hex(a),end=hex(z),source_file_offset=offset(source,a),sha256=H(b),bytes_hex=b.hex(),instructions=[dict(va=hex(i.address),instruction=i.mnemonic+' '+i.op_str,bytes_hex=i.bytes.hex()) for i in ii]));ins.update({i.address:(i.mnemonic,i.op_str) for i in ii})
checks={0x1553ab:('call','0x15f290'),0x15554b:('call','0x15f290'),0x1553b2:('mov','dword ptr [esi + 0x94], eax'),0x155552:('mov','dword ptr [esi + 0x94], eax'),0x1553bf:('mov','byte ptr [esi + 0x90], al'),0x15555f:('mov','byte ptr [esi + 0x90], al'),0x1560de:('mov','eax, dword ptr [ecx + 0x94]'),0x1560e4:('add','eax, 0xc'),0x140b92:('push','3'),0x140b9b:('call','0x137fd0'),0x113bb6:('add','eax, 0xc'),0x113bfe:('mov','eax, dword ptr [edi]')}
for va,want in checks.items():ck(ins[va]==want,hex(va))
for slot,target in [(0x24,0x1560c0),(0x28,0x155270),(0x2c,0x155410)]:
 for b in [source,current]:ck(struct.unpack('<I',data(b,0x2e9a18+slot,0x2e9a1c+slot))[0]==target,'vtable')
keys=['LOCK_COMBAT_KILLS','LOCK_COMBAT_MOJO','LOCK_COMBAT_WOODEN_MAN','LOCK_COMBAT_POINTS'];literal_addresses=[0x2f6248,0x2f6234,0x2f621c,0x2f6208]
for k,a in zip(keys,literal_addresses):
 for b in [source,current]:ck(data(b,a,a+len(k)+1)==k.encode()+b'\0','key literal')
for b in [source,current]:ck(struct.unpack('<8I',data(b,0x15f310,0x15f330))==(0x15f2bd,0x15f30a,0x15f30a,0x15f2d1,0x15f2e5,0x15f30a,0x15f30a,0x15f2f9),'selector jump map')
# Inherited longer parser/factory/style regions are freshly decoded and current-byte checked, not imported executable analyzer code.
inherited=[]
for path,names in [('work/remaining_frontend_context_001/warning_trace/adjunct_001_evidence.json',{'toggle_constructor','toggle_property_parser','nested_toggle_dispatch','nested_toggle_factory'}),('work/analysis/ui_font_consumers_001.json',{'style_loader','style_index_lookup','text_factory','text_object_template_copy','subtitle_tag_dispatch','subtitle_constructor'})]:
 j=js(path)
 for r in j['evidence']:
  if r['id'] not in names:continue
  raw=bytes.fromhex(r['bytes_hex']);o=r['file_offset'];ck(source[o:o+len(raw)]==raw and current[o:o+len(raw)]==raw,'inherited current bytes')
  va=r['va_start'];va=int(va,0) if isinstance(va,str) else va
  fresh=list(decoder.disasm(raw,va));ck(sum(i.size for i in fresh)==len(raw),'inherited decode coverage')
  inherited.append(dict(id=r['id'],va_start=va,file_offset=o,sha256=H(raw),source=path,instructions=[dict(va=hex(i.address),instruction=i.mnemonic+' '+i.op_str) for i in fresh]))
# Independently parse persisted JAM member table and actual ABC records.
ck(g[:4]==b'JAM1','JAM magic');count=struct.unpack_from('<I',g,544)[0];members={}
for i in range(count):
 o=556+28*i;_,rel,sector,size,*_=struct.unpack_from('<7I',g,o);name=g[o+rel:g.index(0,o+rel)].decode();members[name]=g[sector*2048:sector*2048+size]
def abc(raw):
 count=struct.unpack_from('<I',raw,24)[0];ck(len(raw)==28+24*count,'ABC size');rows=[struct.unpack_from('<4f3hH',raw,28+24*i) for i in range(count)];return count,{r[-1]:r for r in rows[1:]}
fonts={};fontpins={}
for family,expected in [('simple',998),('ornate',612)]:
 raw=members['fe_font_'+family+'.abc'];supply=read('work/lifeup_added_glyph_001/assets/'+family+'/fe_font_'+family+'.abc');ck(raw==supply,'persisted font');n,records=abc(raw);ck(n==expected and 0xc99d in records,'font count/new glyph');fonts[family]=records;fontpins[family]=dict(count=n,sha256=H(raw),has_U_C99D=True)
_,old=abc(read('extracted/jam/global_en/fe_font_simple.abc'))
audit=js('work/analysis/ui_font_requirements_018.json');catalog=js(audit['catalog_path']);src=js('workspace/text/source/global_en_strings.json');inf=read(src['source_path']);draft=js('work/remaining_rewards_package_001/draft.json');context=js('work/remaining_rewards_package_001/context.json');authored=js('workspace/text/translation/remaining_rewards_authored_002.json')
rows=[]
for key in keys:
 b=next(x for x in audit['catalog_bindings'] if x['source_key']==key);s=next(x for x in src['records'] if x['key']==key);ck(inf[s['line_offset']:s['line_offset']+s['line_size']]==bytes.fromhex(s['raw_line_hex']),'source line')
 text=b['draft_text'];ck(text in json.dumps(authored,ensure_ascii=False) and text in json.dumps(draft,ensure_ascii=False),'exact authored draft');ck(re.findall(r'\d+',text)==['4'] and '\\' not in text and '\n' not in text,'topology')
 def measure(t,rs):
  missing=sorted({ord(c) for c in t}-set(rs));advance=None if missing else sum(rs[ord(c)][4]+rs[ord(c)][6] for c in t);return dict(missing=[f'U+{c:04X}' for c in missing],unscaled_advance=advance,scale=F(.8),width=None if missing else F(advance*F(.8)))
 rows.append(dict(binding=b,source_record=s,source_English_original_font=measure(b['source_text'],old),source_English_current_font=measure(b['source_text'],fonts['simple']),Korean_current_SIMPLE=measure(text,fonts['simple']),Korean_original_SIMPLE=measure(text,old),uses_added_U_C99D='증' in text,authored_rows=1,controls=[],integer_sequence=['4'],static_route='conditional STYLE_SUBTITLE index3 FONT_SIMPLE scale0.8',selected=False,runtime='NOT_RUN',meaning_review='Four stars on the exact named stage unlock the selected combat option. Existing stage-title adaptation retained, not newly human-approved. No invented all-stage, Ninja Challenge, actor, or input instruction.'))
styles=read('extracted/jam/global_en/fontstyle.txt').decode('cp1252');style=re.search(r'CFontStyleTemplate STYLE_SUBTITLE\s*\{[^}]*\}',styles)[0];ck('FONT_SIMPLE' in style and 'FontScale ( 0.8 )' in style,'style')
fes=[]
for n in ['battledetails','battledetailsinitial','champdetails']:
 p='extracted/jam/front_end_en/'+n+'.fes';t=read(p).decode('cp1252');fes.append(dict(path=p,toggle=re.findall(r'<TOGGLE\s[^>]*gameproperty="COMBAT_RULE"[^>]*>',t),subtitle=re.findall(r'<SUBTITLE\s[^>]*>',t)))
for p in ['work/remaining_text_route_followup_001/report.md','work/remaining_text_route_followup_001/evidence.json','work/remaining_text_route_followup_001/analyze.py','work/remaining_text_route_followup_001/verify.py','work/remaining_translation_inventory_001/text_selected_1010.json','work/remaining_translation_inventory_001/text_held_105.json']:read(p)
result=dict(status='PASS_INDEPENDENT_STATIC_CONDITIONAL_ROUTE_REVIEW',runtime='NOT_RUN',source_XBE_sha256=H(source),persisted013_XBE_sha256=H(current),ISO_identity_scope='Directory entries and relevant persisted XBE/global slices read directly. Full ISO hash/complete013 integrity delegated to separate independent reviewer.',ISO_declared_sha256=manifest['sha256'],inputs=pins,decoded_regions=decoded,inherited_current_equal=inherited,fonts=fontpins,entries=rows,style=style,fes=fes,counts=dict(existing_audit_known=1010,existing_audit_unknown=22,proposed_known=1014,proposed_unknown=18,actual_selected=1010,actual_held=105),limits=['No normal-play observation or lock flag initialization/writer closure.','Primary +0x88 must be zero; value lock +0x90 nonzero; +0x106/change eligibility and screen selection must be reached.','No 31-byte Korean limit: descriptor stores ASCII resource keys; INF holds UTF16LE display values.','640 horizontal rectangle is not a safe ink/clipping limit. Widths are float32 ABC left+advance estimates, not Wonk/shadow/filter/composed-screen pass.','No font residency claim; style overrides and full lifecycle unresolved.','No source, prose, audit018, selected inputs, product, or013 artifact modified.'])
put('review.json',result)
put('proposed_audit_delta.json',dict(base='work/analysis/ui_font_requirements_018.json',base_sha256=pins['work/analysis/ui_font_requirements_018.json'],status='reviewed_additive_proposal_not_product_selection',known=1014,unknown=18,selected=1010,held=105,entries=[dict(id=x['binding']['id'],wording_id=x['binding']['wording_id'],font='FONT_SIMPLE',style=3,scale=.8,metrics=x['Korean_current_SIMPLE'],conditional=True,runtime_verified=False,selected=False) for x in rows]))
for p,h in pins.items():ck(H((R/p).read_bytes())==h,'input changed '+p)
print(json.dumps([(r['binding']['id'],r['Korean_current_SIMPLE'],r['source_English_original_font']) for r in rows],ensure_ascii=False,indent=2));print('PASS',len(pins),'unchanged input pins')
