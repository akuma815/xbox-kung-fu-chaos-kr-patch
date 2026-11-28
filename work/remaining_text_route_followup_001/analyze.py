from pathlib import Path
import json,hashlib,struct,sys,re,capstone
D=Path(__file__).resolve().parent;R=D.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
def read(p):
 b=(R/p).read_bytes();inputs[p]=sha(b);return b
def jr(p):return json.loads(read(p))
b=read('extracted/disc/default.xbe');assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v,n=1):
 s=next(s for s in ss if s[1]<=v and v+n<=s[1]+s[4]);return s[3]+v-s[1]
def region(name,a,z):
 raw=b[off(a,z-a):off(a)+z-a];ii=list(capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(raw,a));assert sum(i.size for i in ii)==len(raw),name
 return dict(name=name,va=a,end=z,file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=i.address,bytes_hex=i.bytes.hex(),asm=i.mnemonic+' '+i.op_str) for i in ii])
a=jr('work/analysis/ui_font_requirements_018.json');assert(a['known_consumer_draft_count'],a['unresolved_consumer_draft_count'])==(1010,22)
read(a['catalog_path']);assert inputs[a['catalog_path']]==a['catalog_sha256']
held=jr('work/remaining_translation_inventory_001/text_held_105.json');selected=jr('work/remaining_translation_inventory_001/text_selected_1010.json');assert held['held']==105 and len(selected['ids'])==1010
src=jr('workspace/text/source/global_en_strings.json');inf=read(src['source_path']);assert sha(inf)==src['source_sha256']
keys=['LOCK_COMBAT_KILLS','LOCK_COMBAT_MOJO','LOCK_COMBAT_WOODEN_MAN','LOCK_COMBAT_POINTS']
rows=[]
for k in keys:
 r=next(r for r in src['records'] if r['key']==k);raw=bytes.fromhex(r['raw_line_hex']);assert inf[r['line_offset']:r['line_offset']+r['line_size']]==raw
 h=next(x for x in held['records'] if x['key']==k);assert h['category']=='drafted_unknown_consumer_or_font_route' and r['id'] not in selected['ids']
 draft=next(x for x in a['unknown_route_entries'] if x['id']==r['id']);assert not draft['styles']
 rows.append(dict(source=r,draft=draft,conditional_style=3,style_name='STYLE_SUBTITLE',font='FONT_SIMPLE',template_scale=0.8,static_route_status='joined_subject_to_independent_review',runtime_verified=False,product_selected=False))
ranges=[region(n,a,z) for n,a,z in [
 ('combat_rule_registration',0xfe6fc,0xfe739),
 ('kills_descriptor',0x1004c6,0x100509),('mojo_descriptor',0x100554,0x100597),('wooden_descriptor',0x1005e2,0x100625),('points_descriptor',0x100670,0x1006b3),
 ('combat_lock_selector',0x15f290,0x15f30d),
 ('toggle_change_forward',0x155270,0x15540c),('toggle_change_reverse',0x155410,0x1555ac),
 ('toggle_subtitle_getter',0x1560c0,0x156110),
 ('screen_subtitle_selection',0x14f6f0,0x14f834),('subtitle_factory_layout',0x140b50,0x140c20),
 ('descriptor_lookup',0x113ba0,0x113c07)]]
# Recheck inherited complete constructor, parser, factory, style and font semantics.
inherited=[]
for path,names in [
 ('work/remaining_frontend_context_001/warning_trace/adjunct_001_evidence.json',{'toggle_constructor','toggle_property_parser','nested_toggle_dispatch','nested_toggle_factory'}),
 ('work/analysis/ui_font_consumers_001.json',{'style_loader','style_index_lookup','text_factory','text_object_template_copy','subtitle_tag_dispatch','subtitle_constructor'})]:
 j=jr(path)
 for r in j['evidence']:
  if r['id'] not in names:continue
  raw=bytes.fromhex(r['bytes_hex']);assert b[r['file_offset']:r['file_offset']+len(raw)]==raw
  inherited.append(dict(path=path,**r))
 assert names=={x['id'] for x in inherited if x['path']==path}
styles=read('extracted/jam/global_en/fontstyle.txt');styletext=styles.decode('cp1252');style=re.search(r'CFontStyleTemplate STYLE_SUBTITLE\s*\{[^}]*\}',styletext)[0]
assert 'FONT_SIMPLE' in style and 'FontScale ( 0.8 )' in style
fes=[]
for name in ['battledetails','battledetailsinitial','champdetails']:
 p=f'extracted/jam/front_end_en/{name}.fes';raw=read(p);t=raw.decode('cp1252');tags=re.findall(r'<TOGGLE\s[^>]*gameproperty="COMBAT_RULE"[^>]*>',t);assert len(tags)==1 and '<SUBTITLE ' in t
 fes.append(dict(path=p,sha256=sha(raw),bytes_hex=raw.hex(),combat_rule_toggle=tags[0]))
literals=[]
for va in [0x2f6248,0x2f6234,0x2f621c,0x2f6208,0x2f6470]:
 o=off(va);raw=b[o:b.index(0,o)+1];literals.append(dict(va=va,file_offset=o,bytes_hex=raw.hex(),text=raw[:-1].decode('ascii')))
jump=[u(off(0x15f310+i*4)) for i in range(8)];assert jump==[0x15f2bd,0x15f30a,0x15f30a,0x15f2d1,0x15f2e5,0x15f30a,0x15f30a,0x15f2f9]
vt=[]
for offset,target in [(0x24,0x1560c0),(0x28,0x155270),(0x2c,0x155410)]:
 v=0x2e9a18+offset;assert u(off(v))==target;vt.append(dict(table=0x2e9a18,slot=offset,target=target,va=v,file_offset=off(v),bytes_hex=b[off(v):off(v)+4].hex()))
result=dict(schema_version=1,source_xbe_sha256=sha(b),inputs=inputs,baseline_counts=dict(selected=1010,held=105,known_routes=1010,unknown_routes=22),candidate_counts_if_adopted=dict(known_routes=1014,unknown_routes=18,new_conditional_routes=4,selected_still=1010),held_categories=held['categories'],entries=rows,ranges=ranges,inherited_ranges=inherited,literals=literals,selector_table=dict(va=0x15f310,file_offset=off(0x15f310),bytes_hex=b[off(0x15f310):off(0x15f310)+32].hex(),targets=jump),vtable_slots=vt,style_block=style,fes=fes,limits=['Conditional source routes, not runtime visibility or state-acceptance proof.','TOGGLE primary lock +0x88 must be false; value lock +0x90 nonzero for these subtitles.','Value change methods also gate on +0x106 and session virtual+0x44 eligibility; all allowed input/state combinations are not proved.','Descriptor replacement, startup state, selected-screen lifecycle and complete lock flag writer population are not closed here.','No final glyph allocation, width measurement, font residency or runtime layout claim.','No changes to prose, source, catalog, font, manifest, XBE or ISO.'])
raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
if '--check' in sys.argv:assert(D/'evidence.json').read_bytes()==raw
else:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
for p,h in inputs.items():assert sha((R/p).read_bytes())==h,p
print(json.dumps(dict(status='PASS',new_conditional_routes=4,new_ranges=len(ranges),inherited_ranges=len(inherited),inputs_unchanged=len(inputs))))
