from pathlib import Path
import struct,capstone,hashlib,json
D=Path(__file__).parent;R=D.parent.parent
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,o):(D/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
sel=J(R/'docs/development_selection_017.json');freeze=J(R/'work/integrated_development_image_017/PACKAGE_FREEZE.json');gp=R/'work/integrated_development_image_017/candidate.expected_writes.json';g=J(gp)
assert H((R/'work/integrated_development_image_017/PACKAGE_FREEZE.json').read_bytes())==sel['evidence_pins']['work/integrated_development_image_017/PACKAGE_FREEZE.json'];assert H(gp.read_bytes())==freeze['files']['candidate.expected_writes.json']['sha256']
orig=R/'extracted/disc/default.xbe';b=orig.read_bytes();assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
sp=R/g['selected_inputs']['default.xbe'][0];selected=sp.read_bytes();assert H(selected)==g['selected_inputs']['default.xbe'][1]
u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[('video_attributes',0x13a140,0x13a209),('countdown_attributes',0x139bf0,0x139ca9),('base_geometry_attributes',0x15d460,0x15d53f),('height_float_parser',0x743f0,0x74407),('float_truncate',0x17a630,0x17a63d),('video_init_and_rect',0x139de0,0x13a0bc),('base_widget_init',0x15cd70,0x15cf28),('film_effect_enum',0x13a210,0x13a2af),('video_draw_scissor_effect_order',0x13a0d0,0x13a13a)]
rr=[]
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a];patched=selected[off(a):off(a)+z-a];assert raw==patched;ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 rr.append({'name':n,'va':hex(a),'end_va':hex(z),'file_offset':off(a),'sha256':H(raw),'raw_hex':raw.hex(),'byte_identical_selected017_input':True,'instructions':[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]})
constants=[]
for v in [0x30aaa0,0x30aa9c,0x30a988,0x30aa24,0x30aa28]:
 raw=b[off(v):off(v)+4];assert raw==selected[off(v):off(v)+4];constants.append({'va':hex(v),'file_offset':off(v),'raw_hex':raw.hex(),'float32':struct.unpack('<f',raw)[0]})
strings=[]
for v in [0x2e98a4,0x2e9890,0x2e9888,0x2e9880,0x2eed9c,0x2eed78,0x2eed64,0x2eed4c,0x2eed38,0x2eed1c,0x2eedcc]:
 raw=b[off(v):].split(b'\0',1)[0]+b'\0';assert raw==selected[off(v):off(v)+len(raw)];strings.append({'va':hex(v),'file_offset':off(v),'text':raw[:-1].decode('ascii'),'sha256':H(raw)})
old=J(R/'work/video_subtitle_path_001/evidence.json');oldchecks=[]
for r in old['ranges']:
 a=r['file_offset'];raw=bytes.fromhex(r['raw_hex']);assert selected[a:a+len(raw)]==raw;oldchecks.append({'name':r['name'],'va':r['va'],'sha256':H(raw),'matches_selected017':True})
save('code_evidence.json',{'ranges':rr,'constants':constants,'strings':strings,'prior_VIDEO_trace_26_ranges_checked':oldchecks})
apply=bytearray(b);writes=[]
for w in g['writes']:
 if 91541504<=w['offset']<91541504+len(b):
  o=w['offset']-91541504;before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);assert apply[o:o+len(before)]==before;apply[o:o+len(after)]=after;writes.append(w)
assert bytes(apply)==selected
save('selected017_code_identity.json',{'source':str(orig.relative_to(R)),'source_sha256':H(b),'selected_input':g['selected_inputs']['default.xbe'],'017_selection_sha256':H((R/'docs/development_selection_017.json').read_bytes()),'freeze_sha256':H((R/'work/integrated_development_image_017/PACKAGE_FREEZE.json').read_bytes()),'graph_sha256':H(gp.read_bytes()),'all_XBE_writes_from017_graph':writes,'reconstruction_from_original_equals_full_selected_input':True,'actual_ISO_not_opened':True,'all_queried_code_equal':True})
inputs=[orig,sp,gp,R/'docs/development_selection_017.json',R/'work/integrated_development_image_017/PACKAGE_FREEZE.json',R/'work/intro_graphic_text_inventory_002/consumer_verification.json',R/'work/intro_graphic_text_inventory_002/names/mapping.json',R/'work/video_subtitle_path_001/evidence.json']
save('input_pins.json',{str(p):H(p.read_bytes()) for p in inputs})
print('Verified',len(rr),'new ranges,',len(oldchecks),'prior ranges; selected XBE',H(selected))
