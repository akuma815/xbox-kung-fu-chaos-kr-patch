"""File-only bounded training display audit. No game execution or source writes."""
from pathlib import Path
import struct,capstone,json,hashlib,re,sys
ROOT=Path(__file__).resolve().parents[2]
b=(ROOT/'extracted/disc/default.xbe').read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def evidence(name,a,z):
 blob=b[off(a):off(a)+z-a];ins=list(md.disasm(blob,a));assert sum(i.size for i in ins)==len(blob),(name,hex(ins[-1].address))
 return dict(id=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=off(a),bytes_hex=blob.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins])
def dis(a,z):
 for i in md.disasm(b[off(a):off(a)+z-a],a):print(hex(i.address),i.bytes.hex(),i.mnemonic,i.op_str)
if __name__=='__main__' and len(sys.argv)>1:
 dis(int(sys.argv[1],16),int(sys.argv[2],16))
def main():
 src=ROOT/'workspace/text/source/global_en_strings.json';sb=src.read_bytes();assert sha(sb)=='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
 source=json.loads(sb);raw=(ROOT/source['source_path']).read_bytes();assert sha(raw)==source['source_sha256']
 ranges=[('training_formatter_receiver',0x1d27a1,0x1d281f),('key_receiver',0x16ffe0,0x17003a),('hud_update',0x170040,0x170224),('hud_draw',0x170230,0x17032c),('hud_update_parent',0x16b5ce,0x16b5d9),('hud_draw_parent',0x16c2c5,0x16c2d0),('text_factory',0x137fd0,0x138055),('text_constructor',0x136af0,0x136de7),('style_loader',0x137b20,0x137d0f),('style_name_to_index',0x138150,0x1384f5),('action_predicate_mapper',0x1374e0,0x1375e0),('action_glyph_mapping_call',0x136570,0x1365e9),('configuration_mapping',0xaf630,0xaf687),('glyph_opacity',0x136470,0x1364ec),('layout_rect_copy',0x1375e0,0x137653),('layout_measure',0x137330,0x1374e0),('layout_position',0x1376f0,0x137ace),('draw_queue',0x137030,0x137081),('draw_queue_loop',0x137081,0x1370bd),('mystic_name_factory',0x725a5,0x725db),('mystic_constructor',0x5d1b0,0x5d1e9),('mystic_initializer_through_mode_selection',0x5d260,0x5d475)]
 ev=[evidence(*r) for r in ranges]
 records=[]
 for r in source['records']:
  if not re.fullmatch(r'IDS_TRAIN_WOOD[12]_SUB\d+',r['key']):continue
  line=bytes.fromhex(r['raw_line_hex']);assert raw[r['line_offset']:r['line_offset']+r['line_size']]==line
  t=r['raw_value'];tokens=[dict(text=m[0],code_unit_offset=m.start(),bytes_hex=m[0].encode('utf-16le').hex()) for m in re.finditer(r'\\[a-z]|^<0\.[789]>',t)]
  records.append(dict(source_record=r,tokens=tokens,segments=t.split('\\n'),source_code_units=len(t.encode('utf-16le'))//2,consumer='STYLE_HUD_SUBTITLE / FONT_SIMPLE',control_flag=0,runtime_verified=False))
 stylepath=ROOT/'extracted/jam/global_en/fontstyle.txt';sty=stylepath.read_bytes();style=re.search(rb'CFontStyleTemplate STYLE_HUD_SUBTITLE\s*\{[^}]*\}',sty)[0]
 lp=ROOT/'extracted/jam/global_common/levels.txt';lb=lp.read_bytes();level=re.search(rb'Level\s*\( mystic \)\s*\{[^}]*\}',lb)[0]
 priorpath=ROOT/'work/analysis/dynamic_training_text_001.json';priorb=priorpath.read_bytes();prior=json.loads(priorb)
 constants=[dict(va=hex(a),bytes_hex=b[off(a):off(a)+4].hex(),float32=struct.unpack_from('<f',b,off(a))[0]) for a in [0x2d6c10,0x2d6c14,0x30aa9c,0x30aa34,0x30aa0c,0x30a9ec]]
 findings=[
 'Both training formatter branches obtain receiver from global HUD [0x38DA3C]+0x230. Receiver copies the ASCII key to +0x14, not translated prose, and stores caller argument zero at +0x54.',
 'HUD update reads the same +0x230 object. At state zero with a queued key, 0x1700ED/EF pushes 4 then 4; 0x1700F3 invokes key factory. Factory selects style 4 and constructor context 4, explicitly pushing control flag zero. Text object is stored at receiver +4.',
 'Style manager slot +0x7C is STYLE_HUD_SUBTITLE. Factory uses +0x6C+4*index. Independent style-name converter returns 4. Source declaration uses FONT_SIMPLE, FontScale 0.9, middle/centre justification, Wonk true, LineSpacing 1.0, VOffset 0.0.',
 'Constructor stores flag zero at text +0x3A. Action predicate/mapper yields a=2, f=1, b=8, h=0. Constructor calls 0x136570 with action index and context +0x68, and 0x136570 calls 0xAF630, which resolves context 4 through the current controller and configuration-dependent tables. Tokens are not fixed button labels.',
 'HUD draw takes text +4, applies position offset with 0x137230, then 0x137030 at scale 1.0. 0x137030 appends each glyph main and shadow component to render queue [0x38DA10]. This establishes a display consumer, not runtime visibility.',
 'HUD setup rectangle is x=0..640 and y=(0.8*480)-100 .. (0.8*480)+100, nominally 284..484. Layout helper copies bounds then calls 0x1376F0; measured dimensions are returned and used to size background with +20 width and +8 height.',
 'Measured text width/height are compared with rectangle. On overflow layout switches to left-justified fallback and invokes glyph opacity helper at/after right bound; there is no demonstrated automatic prose reflow or numeric characters-per-line limit. Explicit newline tokens define authored lines. Layout fit requires actual SIMPLE metrics, action icons and Korean glyph metrics; 640 by 200 is a nominal rectangle, not a guaranteed safe visible area.',
 'Mystic name comparison at 0x725A5 selects constructor 0x5D1B0. Constructor installs vtable 0x306A80; slot +4 points to initializer 0x5D260. That initializer contains the established mode 1/10 named-spawn selection. This binds that selection to mystic behavior independently of entity names.',
 'levels.txt explicitly binds Level(mystic), Group(mystic), Entity(mys_entity.txt). Prior independently hashed ISO scan identifies mystic.level/mys_entity.txt with the two 15-row spawn arrays. This is a stronger conditional source join, not proof that entering modes 1 and 10 necessarily chooses mystic in all routes.'
 ]
 limits=['No UI, emulator, process inspection, configuration or original modifications. No new tests or translations.','Mode selection before level dispatch, level archive loader, entity overrides and all alias writers remain untraced; conditional domain remains 0..14 only under the prior assumptions. WOOD2_SUB15..26 are not declared globally unused.','Source style family is established; this audit does not independently establish active language/resource residency or Korean glyph coverage.','No runtime visibility, pacing, clipping, safe-area or full instruction satisfaction claim. No translated prose authored.']
 out=dict(schema_version=1,audit_id='training_text_consumers_002',runtime_verified=False,source_identity=dict(xbe_sha256=sha(b),source_json_sha256=sha(sb),strings_inf_sha256=sha(raw)),findings=findings,limits=limits,records=records,fontstyle=dict(path=str(stylepath.relative_to(ROOT)),sha256=sha(sty),block_ascii=style.decode(),block_bytes_hex=style.hex()),mystic_join=dict(levels_path=str(lp.relative_to(ROOT)),levels_sha256=sha(lb),block_ascii=level.decode(),block_bytes_hex=level.hex(),vtable_va='0x306a80',vtable_bytes_hex=b[off(0x306a80):off(0x306a80)+12].hex(),prior_report_sha256=sha(priorb),iso_rehashed_this_audit=False,entities=[e for e in prior['level_text_scan']['wooden_spawn_entities'] if e['container']=='mystic.level']),constants=constants,evidence=ev)
 jp=ROOT/'work/analysis/training_text_consumers_002.json';mp=ROOT/'docs/training_text_consumers_002.md'
 if jp.exists() or mp.exists():raise FileExistsError('Owned reports already exist')
 jp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 mp.write_text('# Training text consumers 002\n\nStatic file-only audit. No translated prose or source edits.\n\n## Findings\n\n'+'\n\n'.join(str(i+1)+'. '+x for i,x in enumerate(findings))+'\n\n## Authoring implications\n\nPreserve every original action and newline token, exact order and empty segment shape. The JSON retains all 42 complete source records, raw line bytes, code-unit offsets, ordered controls and segments. SIMPLE glyph coverage is required. Do not substitute fixed physical buttons or invent a character count limit. Drafts remain non-product inputs pending contract integration, semantics and metrics review.\n\n## Evidence and limits\n\nJSON includes full raw bytes and gap-free disassembly for '+str(len(ev))+' bounded ranges (end exclusive), constants and source blocks. These are exact bounded ranges, not a claim that every range is a whole function.\n\n'+'\n'.join('- '+x for x in limits)+'\n',encoding='utf-8')
 assert src.read_bytes()==sb and (ROOT/'extracted/disc/default.xbe').read_bytes()==b
 print(json.dumps(dict(records=len(records),evidence_ranges=len(ev),outputs=[str(jp),str(mp)])))
if __name__=='__main__' and len(sys.argv)==1:main()
