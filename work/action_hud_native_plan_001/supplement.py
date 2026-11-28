import sys,json,hashlib,struct,re,math
from pathlib import Path
from PIL import Image
from collections import Counter
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'work/integrated_image_independent_verify_007'),str(R/'work/locked_label_native_codec_001')]
import verify as v
from bc3_reference import decode_bc3
import capstone
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
def save(p,x):
 data=json.dumps(x,ensure_ascii=False,indent=2)+'\n'
 if (O/p).exists():assert (O/p).read_text('utf8')==data
 else:(O/p).write_text(data,'utf8')
pins={'workspace/text/translation/hud_action_score_authored_001.json':'67d9bc0373fb319948cad997823a7245b16e13c82e3f23975ff1aa0ebc53fc45','work/hud_action_score_review_001/review.json':'2850aae8e50b0e7905353765de44d505159a0d8c105b8b18f71a728b7aac39ca','work/integrated_image_independent_verify_009/FINAL_REPORT.md':'f5c8619325489af4cc6c4877fc322d30090b34eb99aa50240aafa1ea2a4bd99e'}
for p,h in pins.items():assert H((R/p).read_bytes())==h
au=J('workspace/text/translation/hud_action_score_authored_001.json');review=J('work/hud_action_score_review_001/review.json');plan=J('work/action_hud_native_plan_001/source_and_noop.json');ctx=J('work/hud_graphics_consumer_context_001/context.json')
for i in au['inputs']:assert H((R/i['path']).read_bytes())==i['sha256']
m=J('build/poc_integrated_1010_009/manifest.json');iso=R/'build/poc_integrated_1010_009'/m['artifact'];assert iso.stat().st_size==m['bytes']==3482644480;assert m['sha256']=='d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd'
files,_=v.filesystem(iso)
def extent(n):
 e=files[n]
 with iso.open('rb') as f:f.seek(e['sector']*2048);b=f.read(e['size'])
 assert len(b)==e['size'];return b
jam=extent('global_en.group');assert jam==(R/'work/integrated_development_image_009/global_en.group').read_bytes();a,z=v.member(jam);txd=jam[a:z];assert txd==(R/'work/integrated_development_image_009/global_en.txd').read_bytes()
b=extent('default.xbe');src=(R/'extracted/disc/default.xbe').read_bytes();assert H(src)==ctx['xbe_sha256']
u=lambda o:struct.unpack_from('<I',src,o)[0];ss=[struct.unpack_from('<9I',src,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(va):
 for s in ss:
  if s[1]<=va<s[1]+s[4]:return s[3]+va-s[1]
 raise ValueError(hex(va))
checks=[]
def check(label,e):
 p=e['file_offset'];raw=bytes.fromhex(e['raw_hex']);assert src[p:p+len(raw)]==b[p:p+len(raw)]==raw
 if 'sha256' in e:assert H(raw)==e['sha256']
 checks.append(dict(label=label,file_offset=p,size=len(raw),sha256=H(raw),source_and_actual009_identical=True))
for k in ['sprite_factory','sprite_binding','texture_lookup','alphabet_load','alphabet_release','alphabet_factory','alphabet_select','alphabet_layout_draw','popup_two_lines','popup_pool','action_points','kill_points']:check(k,ctx['evidence'][k])
for k,e in ctx['jump_tables'].items():check(k,e)
for e in ctx['alphabet47']:check('alphabet '+str(e['index']),e['evidence'])
for e in au['protected_source_formats']:check('format '+e['text'],e['evidence'])
# Carry the authored evidence packages as exact checked byte records, without claiming all are relevant new traces.
def walk(x):
 if isinstance(x,dict):
  if 'file_offset'in x and 'raw_hex'in x:yield x
  else:
   for y in x.values():yield from walk(y)
 elif isinstance(x,list):
  for y in x:yield from walk(y)
for p in ['work/hud_graphics_consumer_context_addendum_001/evidence.json','work/hud_graphics_consumer_context_addendum_002/evidence.json']:
 for e in walk(J(p)):
  # Only executable original-XBE ranges: other source types explicitly excluded.
  q=e['file_offset'];raw=bytes.fromhex(e['raw_hex'])
  if src[q:q+len(raw)]==raw:check(p+' '+str(e.get('va',q)),e)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
new=[]
for label,lo,hi,kind in [('popup_update',0x17da80,0x17e13b,'code'),('popup_style_jump',0x17e13c,0x17e15c,'data'),('popup_draw',0x17e160,0x17e2c7,'code'),('popup_clamp',0x17e360,0x17e3bd,'code'),('duration_jump',0x17da58,0x17da78,'data')]:
 raw=src[off(lo):off(hi)];e=dict(label=label,va=hex(lo),end_exclusive=hex(hi),file_offset=off(lo),raw_hex=raw.hex(),sha256=H(raw),kind=kind)
 if kind=='code':
  ins=list(md.disasm(raw,lo));assert b''.join(i.bytes for i in ins)==raw
  e['instructions']=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]
 check(label,e);new.append(e)
constants=[]
addresses=sorted({int(x,16) for e in new if e['kind']=='code' for i in e['instructions'] for x in re.findall(r'\[0x(30[0-9a-f]+)\]',i['operands'])}|{0x30aa88})
for va in addresses:
 raw=src[off(va):off(va)+4];e=dict(va=hex(va),file_offset=off(va),raw_hex=raw.hex(),sha256=H(raw),float32=struct.unpack('<f',raw)[0]);check('float constant',e);constants.append(e)
style_targets=struct.unpack_from('<8I',src,off(0x17e13c));dur_targets=struct.unpack_from('<8I',src,off(0x17da58))
styles=[]
for i in range(8):
 dur=struct.unpack_from('<f',src,off(dur_targets[i])+6)[0]
 styles.append(dict(style=i,update_entry=hex(style_targets[i]),duration_constant=dur,scale_pair={0:[24,24],1:[32,32],2:'16+32*(1-t)^2 on both axes',3:'piecewise:32, sinusoidal24..40, terminal x32..96/y32..16',4:[22,22],5:[25,25],6:[28,28],7:'32+8*sin(time*constant)'}[i]))
# Exact masks are alternatives. Source-snapped old ink is not a Korean capacity limit.
items=[]
for e in plan['english']:
 name=e['name'];auth=next(x for x in au['entries'] if x['texture_name']==name);rv=next(x for x in review['entries'] if x['texture_name']==name);assert auth['draft_text']==rv['draft_text']
 w,h=e['format']['width'],e['format']['height'];s=e['current']['native_txd_offset'];native=txd[s:s+92+w*h];assert H(native)==e['native_sha256'];rgba=decode_bc3(native[92:],w,h);assert H(rgba)==e['rgba_sha256_reference_decoder'];im=Image.frombytes('RGBA',(w,h),rgba)
 assert H((R/auth['source_png']).read_bytes())==auth['source_png_sha256']==e['source_png_sha256']
 rows=[]
 for y in range(h):
  run=[];start=None
  for x in range(w+1):
   yes=x<w and rgba[4*(y*w+x)+3]>0
   if yes and start is None:start=x
   if not yes and start is not None:run.append([start,x]);start=None
  rows.append(run)
 masks=[]
 base=e['proposed_edit']['rectangle_half_open']; wider=[min(4,base[0]),0,max(w-4,base[2]),h]
 for label,rect in [('source_snapped',base),('wider_canvas',wider)]:
  indices=[k for k in range(w*h//16) if rect[0]<=k%(w//4)*4<rect[2] and rect[1]<=k//(w//4)*4<rect[3]];other=[k for k in range(w*h//16) if k not in indices];clean=bytearray(rgba)
  for y in range(rect[1],rect[3]):
   for x in range(rect[0],rect[2]):clean[4*(y*w+x):4*(y*w+x)+4]=bytes(4)
  masks.append(dict(name=label,rectangle_half_open=rect,editable_blocks=indices,protected_blocks=other,clean_RGBA_sha256=H(clean),clean_rule='RGBA zero inside rectangle; exact independently decoded source RGBA outside',adopted=False))
 bb=e['nonzero_alpha_bbox_half_open'];tokens=[r['token'] for r in auth['selection_records']]
 for r in auth['selection_records']:check(name+' selector',r['evidence'])
 ptr=struct.unpack_from('<I',bytes.fromhex(auth['selection_records'][0]['evidence']['raw_hex']),4)[0];p=off(ptr);raw=src[p:src.index(0,p)+1];assert raw[:-1].decode()==name;check(name+' lookup',dict(file_offset=p,raw_hex=raw.hex()))
 items.append(dict(name=name,working_phrase=auth['draft_text'],human_approval=False,source_png=auth['source_png'],source_png_sha256=auth['source_png_sha256'],source_native_sha256=e['native_sha256'],current_native_offset=s,current_payload_offset=s+92,current_payload_ISO_offset=files['global_en.group']['sector']*2048+a+s+92,format=e['format'],filterAddressing=hex(struct.unpack_from('<I',native,4)[0]),header_hex=native[:92].hex(),visible_ink_bbox=bb,transparent_exterior_margins_ltrb=[bb[0],bb[1],w-bb[2],h-bb[3]],alpha_nonzero_runs_by_row=rows,source_style=e['color'],proposals=masks,tokens=tokens,selection_records=auth['selection_records'],consumer_descriptor_smallest_ordinary_action=[w/32*17.6,17.6] if name in ['hud_attack','hud_heavy','hud_trip','hud_fast','hud_throw','hud_kick','hud_jumpkick','hud_running','hud_spin_attack'] else None,capacity_assessment='Full UV0..1 and same native dimensions allow the wider mask without allocation/header/table changes. No separate ornament found. Shared compositions still require neighbor-spacing review; no mask adopted.',original_noop=True,current009_noop=True))
limits=['No Korean artwork, font render, modified native, archive or ISO. No emulator or process access.','New code disassembly is bounded x86-32/SSE source inspection, not complete control-flow or all-producer discovery.','Descriptor dimensions are established; final raster coverage, viewport conversion, sampler override, blending, clipping and real display are not runtime-verified.','Source-snapped and wider masks are alternatives, neither adopted. Exact native blocks and full RGBA outside the chosen rectangle must remain unchanged.','All templates, digits, PTS, KO/KILL, SPACE and input glyphs remain protected; no prose or selection changes.']
out=dict(schema=1,pins=pins,current_ISO=dict(path=str(iso.relative_to(R)),bytes=iso.stat().st_size,sha256_inherited_independent=m['sha256'],whole_iso_rehashed=False,named_group=files['global_en.group'],named_xbe=files['default.xbe'],group_sha256=H(jam),txd_sha256=H(txd),xbe_sha256=H(b),exact_current_group_embedded=True),items=items,styles=styles,consumer_constants=constants,new_code_and_data=new,source_current_checks=checks,limits=limits)
save('plan.json',out)
# Replace the earlier scratch disassembly with correct distinct code/data views only within this new directory.
text='Target ISA: x86-32 with SSE. Bounded byte-complete code ranges; data tables separated. No full reference/CFG claim.\n'
for e in new:
 text+='\n'+e['label']+' '+e['va']+'..'+e['end_exclusive']+' '+e['kind']+'\n'
 if e['kind']=='code':text+='\n'.join(i['va']+' '+i['bytes']+' '+i['mnemonic']+' '+i['operands'] for i in e['instructions'])+'\n'
 else:text+=e['raw_hex']+'\n'
(O/'popup_diagnostic_disassembly.txt').write_text(text,'utf8')
print(json.dumps({'items':len(items),'checks':len(checks),'styles':styles,'constants':constants,'summary':[{k:e[k] for k in ['name','working_phrase','visible_ink_bbox','transparent_exterior_margins_ltrb','consumer_descriptor_smallest_ordinary_action']} for e in items]},ensure_ascii=False,indent=2))
