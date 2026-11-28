"""Source-only conditional enum UI joins. Exclusive publication; --check is read-only."""
from pathlib import Path
import argparse, hashlib, json, re, struct
from inspect_xbe import ROOT, b, blob, off, dw, dis, string

HERE = Path(__file__).resolve().parent
OUT = HERE / 'report.json'
DOC = HERE / 'report.md'
IMAGE = 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
PINS = {
 'extracted/disc/default.xbe':'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
 'work/analysis/ui_font_requirements_012.json':'fd18f9694b8ebc02366d1d1b19cd44d7346666dfd937312ed21402ac256abbe7',
 'work/analysis/ui_font_requirements_010.json':'75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900',
 'work/analysis/ui_font_requirements_009.json':'c46691e0c187dd1f89f09193d060ce849e24b4becd487d4af189a46c4d3ec5e7',
 'work/analysis/ui_font_requirements_002.json':'83a62694f72e5395aa652baf129bd074e1782f88d868ea8c9b17be236f4f6b2c',
 'work/analysis/disc_inventory.json':'732d906e5ac0cefddf41f4d7abd519baba2d95672fb91bd179a42d91bb857850',
 'workspace/text/source/global_en_strings.json':'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
 'extracted/jam/global_en/fontstyle.txt':'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490',
 'extracted/disc/types.txt':'69b63c48406d24969922f21a6e1802c724024c80ef07da567a27d60007e723df',
 'extracted/disc/front_end_en.group':'7f96ff60d2eec7fcc91e7670f89aebba61e648b819a2ec89577b9c52d8cc9e64',
 'extracted/disc/global_en.group':'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8',
}
RANGES = [
 ('type_registry_constructor',0x110e70,0x110e9e),
 ('type_registry_complete_constructor',0x110e70,0x1114bd),
 ('register_enum_type_prototype',0x1113a1,0x1113f9),
 ('type_name_lookup_32_bytes',0x1114c0,0x11150b),
 ('type_table_parser_clone_and_name',0x111510,0x1115ee),
 ('enum_type_clone',0x110870,0x11088b),
 ('enum_type_constructor',0x12af20,0x12af7c),
 ('type_instance_name_parser',0x10f520,0x10f579),
 ('enum_constructor',0x124670,0x124709),
 ('enum_prototype_registration',0x112781,0x1127e1),
 ('enum_clone',0x124820,0x124840),
 ('bounded_name_copy_and_zero_padding',0x208660,0x208784),
 ('unbounded_format_wrapper',0x208428,0x208480),
 ('enum_name_and_ordered_token_list_parser',0x1142b0,0x1143b0),
 ('enum_key_to_index',0x1143b0,0x114412),
 ('enum_value_parser',0x110a30,0x110abd),
 ('enum_value_serializer',0x110b00,0x110b3c),
 ('enum_increment_decrement',0x110b40,0x110b92),
 ('named_object_lookup',0x113a40,0x113a97),
 ('property_descriptor_lookup',0x113ba0,0x113c07),
 ('object_property_parser',0x111c70,0x111d04),
 ('options_owner_constructor',0xfcb00,0xfcb93),
 ('game_owner_constructor',0xfe3e0,0xfe561),
 ('options_property_table_complete',0xfcbc0,0xfe351),
 ('game_property_table_complete',0xfe590,0xff3dc),
 ('bat_speed_descriptor',0xfd0bf,0xfd112),
 ('cha_speed_descriptor',0xfd251,0xfd2a4),
 ('combat_descriptor',0xfe6e9,0xfe739),
 ('difficulty1_descriptor',0xfeb11,0xfeb61),
 ('difficulty2_descriptor',0xfeb96,0xfebe9),
 ('difficulty3_descriptor',0xfec1e,0xfec71),
 ('difficulty4_descriptor',0xfeca6,0xfecf9),
 ('toggle_constructor',0x153bf0,0x153cc9),
 ('toggle_property_attributes',0x154610,0x15472a),
 ('toggle_relative_position',0x154880,0x1548c5),
 ('toggle_special_attribute_dispatch',0x1548f0,0x154918),
 ('toggle_special_difficulty',0x154943,0x15497f),
 ('toggle_availability_attribute',0x154b30,0x154b73),
 ('toggle_type_attribute',0x154b80,0x154bdf),
 ('toggle_state_and_style',0x154fc0,0x155101),
 ('toggle_state_value_dispatch',0x15524f,0x155266),
 ('toggle_initialization',0x1556f0,0x155720),
 ('toggle_accepted_value_probe',0x155ce0,0x155dec),
 ('toggle_value_consumer',0x155df0,0x156020),
 ('keyed_text_factory',0x137fd0,0x138055),
 ('text_constructor_initial_control_state',0x136af0,0x136bed),
 ('initial_scale_prefix_parser',0x136e50,0x136eb8),
 ('screen_button_attribute_factory',0x14f9a7,0x14fa5e),
 ('base_session_constructor',0x149350,0x1493a3),
 ('base_session_accept_all',0x2d1b0,0x2d1b5),
]
CONSTRUCTORS = [
 ('BatGameSpeed','GAME_SPEED','GameOptions',0x8c,'bat_speed_descriptor'),
 ('ChaGameSpeed','GAME_SPEED','GameOptions',0x94,'cha_speed_descriptor'),
 ('COMBAT_RULE','COMBAT_RULE','GameConfig',0x38,'combat_descriptor'),
 ('PLAYER_1_DIFFICULTY','PLAYER_DIFFICULTY','GameConfig',0x78,'difficulty1_descriptor'),
 ('PLAYER_2_DIFFICULTY','PLAYER_DIFFICULTY','GameConfig',0x80,'difficulty2_descriptor'),
 ('PLAYER_3_DIFFICULTY','PLAYER_DIFFICULTY','GameConfig',0x88,'difficulty3_descriptor'),
 ('PLAYER_4_DIFFICULTY','PLAYER_DIFFICULTY','GameConfig',0x90,'difficulty4_descriptor'),
]

def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(obj): return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
def slice_record(raw,start,end):
 part=raw[start:end]
 return dict(byte_offset=start,size_bytes=len(part),sha256=sha(part),bytes_hex=part.hex(),text=part.decode('ascii'))
def enum_serialize_model(tokens,index):
 """Bounded model of source names and serializer; not execution of the XBE."""
 assert 0 <= index < len(tokens)
 result=tokens[index].encode('ascii')+b'\0'
 assert len(result)<=32
 return result

def build():
 hashes={}
 def read(p,expected=None):
  raw=(ROOT/p).read_bytes();h=sha(raw)
  assert expected is None or h==expected,(p,h,expected)
  hashes[p]=h;return raw
 def load(p): return json.loads(read(p,PINS.get(p)))
 for p,h in PINS.items():read(p,h)
 for p in ['inspect_xbe.py','build_report.py','test_report.py']:read((HERE/p).relative_to(ROOT).as_posix())
 old=load('work/analysis/ui_font_requirements_012.json')
 prior=load('work/analysis/ui_font_requirements_010.json')
 base=load('work/analysis/ui_font_requirements_002.json')
 inv=load('work/analysis/disc_inventory.json')
 src=load('workspace/text/source/global_en_strings.json')
 inf=read(src['source_path'],src['source_sha256'])
 disc_slices=[];disc={}
 for member in ['default.xbe','types.txt','objects.txt','front_end_en.group','global_en.group']:
  e=next(x for x in inv['entries'] if x['path']==member)
  with (ROOT/IMAGE).open('rb') as f:f.seek(e['offset']);raw=f.read(e['size'])
  h=sha(raw)
  expected='8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406' if member=='objects.txt' else PINS['extracted/disc/'+member]
  assert h==expected,(member,h,expected)
  disc[member]=raw
  disc_slices.append(dict(image=IMAGE,member=member,offset=e['offset'],size_bytes=e['size'],sha256=h,whole_image_rehashed=False))
 assert disc['default.xbe']==b
 objects=disc['objects.txt']
 enums={}
 for name in ['GAME_SPEED','PLAYER_DIFFICULTY','COMBAT_RULE']:
  matches=list(re.finditer(rb'CEnum\s+'+name.encode()+rb'\s*\{([^}]*)\}',objects));assert len(matches)==1
  m=matches[0];tokens=m[1].decode().split()
  assert len(tokens)=={'GAME_SPEED':7,'PLAYER_DIFFICULTY':3,'COMBAT_RULE':12}[name]
  enums[name]=dict(source=slice_record(objects,m.start(),m.end()),tokens=tokens,indices={s:i for i,s in enumerate(tokens)})
 owners={}
 for cls,name in [('CGameOptionsMenu','GameOptions'),('CGameConfigMenu','GameConfig')]:
  matches=list(re.finditer(cls.encode()+rb'\s+'+name.encode()+rb'\s*\{([^}]*)\}',objects));assert len(matches)==1
  m=matches[0];owners[name]=slice_record(objects,m.start(),m.end())
 type_match=list(re.finditer(rb'CEnumType\s+Enum\s*\(\)',disc['types.txt']));assert len(type_match)==1
 type_source=slice_record(disc['types.txt'],type_match[0].start(),type_match[0].end())
 evidence=[];instructions={};byrange={}
 for name,a,z in RANGES:
  ds=dis(a,z);byrange[name]=ds
  evidence.append(dict(id=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=off(a,z-a),size_bytes=z-a,sha256=sha(blob(a,z-a)),bytes_hex=blob(a,z-a).hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ds]))
  instructions.update({i.address:i for i in ds})
 # Assert the discriminating join edges, not only decode success.
 anchors={0x12af72:'c706f0072f00',0x110b00:'8b4c2404',0x110b1c:'8b4008',0x110b31:'e8f2780f00',0x155f5a:'ff5210',0x155fb4:'e81720feff',0x153c39:'899ec4000000',0x136bb0:'884d3a',0x138008:'e8e3eaffff'}
 for va,h in anchors.items():assert instructions[va].bytes.hex()==h,(hex(va),instructions[va].bytes.hex(),h)
 assert dw(0x2f07f0+0x10)==0x110b00 and dw(0x2f07f0+0x18)==0x110a30
 assert dw(0x2f16a8+0x10)==0x1142b0
 assert dw(0x2f3914+0x10)==dw(0x2f4668+0x10)==0x111c70
 assert dw(0x2e9a18+0xc)==0x154610 and dw(0x2e9a18+0x44)==0x155df0
 assert dw(0x2eb8f8+0x44)==0x2d1b0
 pointer_tables=[dict(va=hex(v),file_offset=off(v,n),bytes_hex=blob(v,n).hex(),sha256=sha(blob(v,n))) for v,n in [(0x2f07f0,0x44),(0x2f16a8,0x30),(0x2f3914,0x30),(0x2f4668,0x30),(0x2e9a18,0x48),(0x2eb8f8,0x48)]]
 table_memberships={}
 for owner,rng,expected in [('GameOptions','options_property_table_complete',44),('GameConfig','game_property_table_complete',26)]:
  ds=byrange[rng];slot=0;property_slots={}
  for i in ds:
   if i.mnemonic=='add' and i.op_str=='esi, 4':slot+=1
   if i.mnemonic=='push' and i.operands[0].type==2 and 0x2e0000<i.operands[0].imm<0x310000:
    text=string(i.operands[0].imm)
    if text in [x[0] for x in CONSTRUCTORS]:property_slots[text]=slot
  assert slot==expected
  assert sum(i.mnemonic=='mov' and i.op_str=='dword ptr [esi], eax' for i in ds)==expected
  assert sum(i.mnemonic=='call' and i.op_str=='0x1114c0' for i in ds)==expected
  assert any(i.mnemonic=='mov' and i.op_str=='dword ptr [ebp + 4], eax' for i in ds)
  table_memberships[owner]=dict(property_count=expected,property_slots=property_slots,evidence=rng,
    count_proof='Each descriptor is stored at ESI, then ESI advances4. Tail computes (ESI - *(owner+0x10))/4 into owner+4, copies that count of dwords to a resized array and replaces owner+0x10. Conditional on successful allocations.')
 bindings=[]
 for prop,enum,owner,offset,rng in CONSTRUCTORS:
  match=re.search(rb'(?m)^\s*'+prop.encode()+rb'\s*\(\s*(\w+)\s+(\w+)\s*\)',owners[owner]['text'].encode())
  assert match and match[1].decode()==enum
  default=match[2].decode();assert default in enums[enum]['tokens']
  ds=byrange[rng]
  pushes=[i.operands[0].imm for i in ds if i.mnemonic=='push' and i.operands[0].type==2]
  assert any(string(v)==prop for v in pushes if 0x2e0000<v<0x310000)
  assert any(string(v)=='Enum' for v in pushes if 0x2e0000<v<0x310000)
  assert any(i.mnemonic=='lea' and i.op_str==f'ecx, [ebp + 0x{offset:x}]' for i in ds)
  assert any(i.mnemonic=='call' and i.operands[0].imm==0x1114c0 for i in ds)
  assert any(i.mnemonic=='mov' and i.op_str=='dword ptr [edx + 8], eax' for i in ds)
  bindings.append(dict(property=prop,owner=owner,enum=enum,default_key=default,default_index=enums[enum]['indices'][default],value_pair_owner_offset=hex(offset),descriptor_array_slot=table_memberships[owner]['property_slots'][prop],constructor_evidence=rng))
 fes=[]
 for oldtag in prior['bounded_unresolved_follow_on']['property_FES_candidates']:
  p=oldtag['path'];raw=read(p,prior['source_hashes'][p]);at=disc['front_end_en.group'].find(raw)
  assert at>=0 and disc['front_end_en.group'].find(raw,at+1)<0
  tag=oldtag['raw_tag_ascii'].encode();start=oldtag['byte_offset'];assert raw[start:start+len(tag)]==tag
  attrs=oldtag['attributes'];assert 'type' not in attrs and 'textstyle' not in attrs
  prop=attrs.get('gameproperty',attrs.get('globalproperty'));binding=next(x for x in bindings if x['property']==prop)
  fes.append(dict(path=p,sha256=hashes[p],group_member_offset=at,tag=slice_record(raw,start,start+len(tag)),attributes=attrs,binding_property=prop,enum=binding['enum'],default_type_state=0,value_style_indices=[11,13],font='FONT_ORNATE',special_difficulty=attrs.get('special')=='SPECIAL_DIFFICULTY',availability_pad_ai=attrs.get('availability')=='AVAILABILITY_PAD_AI'))
 assert len(fes)==32
 # Reuse exact source style loader/index evidence after byte-for-byte verification.
 style_evidence=[]
 for e in base['evidence']:
  if e['id'] not in ['numeric_style_lookup','style_loader','toggle_dispatch','toggle_factory']:continue
  raw=bytes.fromhex(e['bytes_hex']);assert b[e['file_offset']:e['file_offset']+len(raw)]==raw
  style_evidence.append(e)
 stylesraw=read('extracted/jam/global_en/fontstyle.txt',PINS['extracted/jam/global_en/fontstyle.txt'])
 style_at=disc['global_en.group'].find(stylesraw);assert style_at>=0
 styles=[]
 for name in ['STYLE_TOGGLE_VALUE','STYLE_TOGGLE_VALUE_SELECT']:
  m=re.search(rb'CFontStyleTemplate\s+'+name.encode()+rb'\s*\{[^}]*\}',stylesraw);assert m
  assert re.search(rb'Font\s*\(\s*FONT\s+FONT_ORNATE\s*\)',m.group())
  assert re.search(rb'FontScale\s*\(\s*0.7\s*\)',m.group())
  styles.append(dict(name=name,group_member_offset=style_at,source=slice_record(stylesraw,m.start(),m.end())))
 rows=[];source_by={r['id']:r for r in src['records']}
 for id in old['unresolved']['ids']:
  oldrow=next(x for x in old['entries'] if x['id']==id);s=source_by[id]
  raw=inf[s['line_offset']:s['line_offset']+s['line_size']]
  assert raw.hex()==s['raw_line_hex'] and sha(raw)==oldrow['source_line_sha256']
  key=id.split(':',1)[1];enum=next((e for e in enums if key in enums[e]['tokens']),None)
  row=dict(id=id,source_line=s,draft_text=oldrow['draft_text'],wording_id=oldrow['wording_id'],prior_required_font_families=oldrow['required_font_families'])
  if enum:
   index=enums[enum]['indices'][key];serialized=enum_serialize_model(enums[enum]['tokens'],index)
   assert serialized[:-1].decode()==key
   difficulty=enum=='PLAYER_DIFFICULTY'
   if difficulty:assert oldrow['draft_text'].startswith('<0.8>')
   rendered=oldrow['draft_text'][5:] if difficulty else oldrow['draft_text']
   row.update(status='CONDITIONAL_STATIC_KEY_TO_FONT_JOIN',enum=enum,enum_index=index,serializer_output_hex=serialized.hex(),serializer_output_size_with_nul=len(serialized),font_families=['FONT_ORNATE'],style_indices=[11,13],initial_control_disable_flag=0,initial_scale_prefix='<0.8>' if difficulty else None,initial_scale_multiplier=0.8 if difficulty else None,nominal_initial_scale=0.56 if difficulty else 0.7,rendered_initial_text=rendered,matching_FES_tag_count=sum(f['enum']==enum for f in fes),conditions=['The recorded source type and object tables have been successfully parsed into the current managers.','The named descriptor returned to this TOGGLE is the recorded Enum descriptor, with the indexed value pair and no later type/key/style overwrite.','The control reaches its value factory with type state +0xC4=0 and this selected enum index.','This is not proof that every indexed value is currently accepted, visible, or selected on a shipping screen.'])
  else:row.update(status='UNRESOLVED_KEY_PRODUCER',font_families=[],reason='PLAY has no established producer. The source film button route carries the complete PLAY_FILM key unchanged; its style cannot be transferred to PLAY.')
  rows.append(row)
 film=[]
 for p in sorted((ROOT/'extracted/jam/front_end_en').glob('specialcasttext*.fes')):
  rel=p.relative_to(ROOT).as_posix();raw=read(rel,prior['source_hashes'][rel])
  tags=list(re.finditer(rb'<SCREEN[^>]*>',raw));assert len(tags)==1
  m=tags[0];assert b'positivebuttontext="IDS_BUTTON_PLAY_FILM"' in m.group()
  at=disc['front_end_en.group'].find(raw);assert at>=0
  film.append(dict(path=rel,sha256=hashes[rel],group_member_offset=at,tag=slice_record(raw,m.start(),m.end()),argument_key='IDS_BUTTON_PLAY_FILM',factory='0x14F9C7 -> 0x137FD0',style=1))
 assert len(film)==9
 newly_joined=set(''.join(x['rendered_initial_text'] for x in rows if x['font_families']))
 prior_ornate=set(''.join(x['rendered_glyph_repertoire']['characters'] for x in old['entries'] if 'FONT_ORNATE' in x['required_font_families']))
 def repertoire(chars):return dict(characters=''.join(sorted(chars)),codepoints=[f'U+{ord(c):04X}' for c in sorted(chars)],count=len(chars))
 demand_delta=dict(scope='The12 new conditional joins against frozen audit012 only; not an updated canonical audit or font build.',newly_joined=repertoire(newly_joined),added_over_audit012_ornate=repertoire(newly_joined-prior_ornate))
 siblings=[]
 for key in ['COMBAT_RULE_SCORE','COMBAT_RULE_MOJO','COMBAT_RULE_POINTS','COMBAT_RULE_WOODEN_MAN']:
  before=next(x for x in old['entries'] if x['id']=='global_en:'+key)
  index=enums['COMBAT_RULE']['indices'][key]
  siblings.append(dict(key=key,index=index,serialized_hex=enum_serialize_model(enums['COMBAT_RULE']['tokens'],index).hex(),prior_families=before['required_font_families'],comparison='Same exact enum serializer; prior unlock-title route remains a separate consumer, not the proof for these12 labels.'))
 result=dict(schema_version=1,audit_id='short_ui_consumers_001',source_only=True,runtime_verified=False,baseline_audit='ui_font_requirements_012',baseline_unresolved_count=13,conditional_key_to_font_joins=12,unresolved_key_producers=1,prior_reports_modified=False,canonical_or_product_changes=False,source_hashes=hashes,source_disc_slices=disc_slices,type_source=type_source,enum_declarations=enums,object_sources=owners,table_memberships=table_memberships,descriptor_bindings=bindings,property_FES_routes=fes,rows=rows,new_instruction_evidence=evidence,verified_reused_style_evidence=style_evidence,pointer_tables=pointer_tables,styles=styles,film_button_counterexample=film,
  conditional_demand_delta=demand_delta,proven_sibling_comparison=siblings,
  chain=['types.txt CEnumType Enum -> cloned CEnumType object named Enum, vtable 0x2F07F0.','Specific descriptor constructors bind name+0xC, value-pair pointer+4 and Enum type pointer+8. Complete44/26-entry table constructors establish descriptor array membership and count.','Object parser 0x111C70 dispatches descriptor.type+0x18; CEnumType parser 0x110A30 resolves named CEnum and exact value token index.','CEnum parser 0x1142B0 copies names (31 bytes plus NUL) and appends linked nodes in source order; serializer 0x110B00 follows index links and formats node+8 using %s.','FES globalproperty/gameproperty parser resolves exact descriptor via 0x113BA0 and writes TOGGLE+0x80.','TOGGLE defaults +0xC4 to 0; all32 inspected tags omit type overrides. Its serializer output is the nonboolean key at 0x155FB4, style +0xF4=11/13.','Keyed factory 0x137FD0 resolves the key, uses style manager slot, then constructor 0x136AF0 sets +0x3A=0 before calling initial prefix parser 0x136E50.','Styles11 and13 resolve to ORNATE, both source scales0.7; difficulty <0.8> is consumed on this initial path and multiplies the scale to nominal0.56.'],
  prior_work_assessment={'actually_tested':'Audit010 tested exact literals/FES attribute matches, enum membership,32 property tags and generic serializer dispatch; audit009 proved boolean routes and styles11/13.','not_previously_tested':'Specific descriptor constructors, CEnumType cloning/naming, enum value parse, list token insertion and exact serializer implementation.','new_rejected_hypotheses':['The enum path must build key names by concatenating a prefix: rejected for this path, which emits stored node names.','A32-byte serializer argument proves truncation: rejected for CEnumType0x110B00, which does not read that argument. Target output names still fit32 bytes with NUL.','SPECIAL_DIFFICULTY chooses a different text type or disables prefix parsing: the inspected special handler writes+0x100=1, whereas the type field is+0xC4 and factory initial control flag is0.','PLAY_FILM supplies a PLAY consumer: rejected for these9 FES tags; parser passes the full attribute string unchanged.'],'not_rejected':'Unseen other consumers/writers, runtime selection differences, and unused-source PLAY remain open; static absence does not prove nonuse.'},
  remaining_state_questions={'game_value_acceptance':'At0x155032,155D50,155DC7 record dynamic session [0x38D9F8], its vtable+0x44 target, toggle+0x84 property address, candidate enum index and returned AL. Base vtable0x2EB8F8 has accept-all0x2D1B0, but derived session selection/overrides are not exhaustively joined. 0x155CE0 probes future accepted values and can restore the original index; do not treat probe as rendered selection.','locks':'0x154FC0 tests+0x88 lock state before its correction loop; later accepted value and current screen state remain conditional.','difficulty_visibility':'SPECIAL_DIFFICULTY stores+0x100=1; AVAILABILITY_PAD_AI stores+0xBC=1; relativeverticalposition can set+0x104=1. These do not prove the AI slot is visible. Observe the actual AI-slot control and its+0xE8 text object after value creation.','PLAY':'No grounded PLAY key producer is known. At a future authorized playback/film screen observation, capture the complete key at0x14F9C7/0x137FD0 and any subsequent writer of screen+0x1D4. A PLAY_FILM-only trace only rejects that route, not global PLAY reachability.'},
  next_runtime_question={'status':'NOT_RUN; requires separately authorized non-disruptive runtime opportunity','baseline':'Fix one exact product hash before observation. Do not reuse a state that bypasses the table load if proving load is part of the claim.','trace':'Across Battle/Championship speed and AI-difficulty controls, and the combat-rule toggle: capture TOGGLE+80 descriptor name/type/value pair, enum token at node+8, dispatch target+10,32-byte output buffer at155F5D, factory key/style at155FB4, returned object+3A/+14/+5C, and visible result. Include accepted-state callback+44 for combat/difficulty.','distinguishing_outcomes':['Expected name/index/key/style and prefix advance confirms this conditional route operates; use shared-link sampling plus static enumerated keys.','Different descriptor/type/style identifies a specific override to investigate, rather than adding glyphs to every font.','State callback skips a target index narrows route availability; it is not global unused proof.','No captured event is negative evidence only after the trace is shown to record a positive sibling on the same route.']},
  limits=['No complete loader chronology, original hardware run, actual current state, resident font allocation, clipping, ink, GPU dimensions or visual appearance is proven.','Conditional family joins are exact for the recorded route and source bindings; they are not all-route family exclusivity, guaranteed screen reachability, or permission to alter the canonical audit.','The x86 ranges are gap-free bounded decoding with explicit bytes, not whole-program CFG coverage; pointer claims use exact vtable slots.','No GUI, emulator, game process, window, focus or input action occurred. No font, translation, canonical catalog or ISO was edited.','The Python enum model is a regression check of the documented source semantics, not emulation or runtime execution.'])
 for p,h in hashes.items():assert sha((ROOT/p).read_bytes())==h,p
 return result

def markdown(r):
 lines=['# Short UI consumers 001','','Source-only reassessment of the13 unresolved audit012 records. No canonical audit or product was changed.','',
 '## Result','','-12 enum labels now have exact conditional key-to-font joins to FONT_ORNATE through TOGGLE styles11/13.','-The three difficulty prefixes <0.8> are commands on this proven initial factory path: +0x3A=0, prefix pointer advances10 bytes, nominal scale0.7×0.8=0.56. Source and draft tokens stay unchanged.','-IDS_BUTTON_PLAY still lacks a grounded producer. The9 film-button tags pass IDS_BUTTON_PLAY_FILM unchanged, so they cannot resolve PLAY.','',
 '## Evidence chain','']+['- '+s for s in r['chain']]+['','## What changed in the investigation','']+['- '+v for k,v in r['prior_work_assessment'].items() if isinstance(v,str)]+['- '+v for v in r['prior_work_assessment']['new_rejected_hypotheses']]+['','## Remaining exact boundaries','']+['- '+v for v in r['remaining_state_questions'].values()]+['','## Next bounded runtime question','',r['next_runtime_question']['trace'],'', 'This was not run. Runtime work remains deferred under the background-only restriction.','','## Reproduce','','python -B work/analysis/short_ui_consumers_001/build_report.py --check','python -B work/analysis/short_ui_consumers_001/test_report.py','','--write creates missing report.json/report.md only and refuses overwrite. The original disc is checked only at the5 named immutable member slices, not rehashed as a whole.','','## Limits','']+['- '+v for v in r['limits']]
 return ('\n'.join(lines)+'\n').encode()

def main():
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
 r=build();outputs={OUT:encode(r),DOC:markdown(r)}
 if a.write:
  assert all(not p.exists() for p in outputs),'Refusing to overwrite existing outputs'
  for p,raw in outputs.items():
   with p.open('xb') as f:f.write(raw)
 elif a.check:
  for p,raw in outputs.items():assert p.read_bytes()==raw,p
 print(json.dumps({'conditional_joins':12,'unresolved_producers':1,'runtime_verified':False,'outputs':{p.name:sha(raw) for p,raw in outputs.items()}}))
if __name__=='__main__':main()


