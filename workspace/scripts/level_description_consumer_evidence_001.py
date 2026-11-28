"""Bounded source proof used by audit013; no standalone writes or runtime use."""
import copy
import hashlib
import re
import struct
import capstone

SCRIPT='workspace/scripts/level_description_consumer_evidence_001.py'
CTX='work/analysis/level_description_context_001.json'
CTX_SHA='08057524c6a045e46f8d8b8c07372c7a75313330565c2a609940c4bfbc5123fb'
REVIEW='work/analysis/level_descriptions_independent_review_001.json'
REVIEW_SHA='8f0f43c4d22b408d87f87e06d4df2bb4b3a9ff7517110c74b0cf59e8f7bf4a41'
PRIOR='work/analysis/instruction_text_consumer_001.json'
PRIOR_SHA='f429ecbfd967ec3e2a0f23bbeebcc7dedbdcd856190bde4f1659dfd57503622b'
XBE='extracted/disc/default.xbe'
RANGES=[
    ('other_mode_level_list_builder',0x156470,0x15662e),
    ('ordinary_description_getter',0x1620c0,0x1620d7),
    ('battle_description_getter',0x163fe0,0x163ff7),
    ('championship_description_getter',0x1647f0,0x1647fe),
    ('selected_description_screen_dispatch',0x14f6f0,0x14f834),
    ('subtitle_constructor',0x140950,0x1409ae),
    ('subtitle_draw',0x140a00,0x140a2b),
    ('subtitle_update',0x140a30,0x140a3f),
    ('subtitle_position_jitter',0x140a40,0x140b01),
    ('subtitle_attribute_forwarder',0x140b20,0x140b4d),
    ('ordinary_state_vtable_write',0x14965a,0x149660),
    ('battle_state_vtable_write',0x149428,0x14942e),
    ('championship_state_vtable_write',0x14949a,0x1494a0),
]


def build(read,load):
    read(SCRIPT)
    context=load(CTX,CTX_SHA); review=load(REVIEW,REVIEW_SHA);prior=load(PRIOR,PRIOR_SHA)
    assert review['scope']['unique_ids']==110 and review['scope']['descriptions']==88 and review['scope']['locks']==22
    assert not review['confirmed_semantic_issues'] and not review['confirmed_mechanical_issues']
    assert review['source_guards_unchanged'] and not review['runtime_verified']
    for p,h in context['input_sha256'].items():read(p,h)
    b=read(XBE,context['source_identity']['xbe_sha256'])
    u=lambda p:struct.unpack_from('<I',b,p)[0]
    ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+56*i) for i in range(u(0x11c))]
    def off(v,n=1):
        matches=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]]
        assert len(matches)==1,(hex(v),n)
        s=matches[0];return s[3]+v-s[1]
    def blob(v,n):
        p=off(v,n);return b[p:p+n]
    def data(name,v,n):
        raw=blob(v,n)
        return dict(id=name,va=hex(v),file_offset=off(v,n),size_bytes=n,raw_hex=raw.hex(),sha256=hashlib.sha256(raw).hexdigest())
    def cstring(v):
        p=off(v);z=b.index(b'\0',p)
        return data('pointer_key',v,z-p+1)|dict(text=b[p:z].decode('ascii'))
    decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);decoder.detail=True
    ins={};proof=[]
    inherited=[]
    for report,ranges in [(PRIOR,prior['bounded_disassembly']),
        (CTX,context['global_source_evidence']['bounded_disassembly']),
        (CTX,context['additional_consumer_evidence']['bounded_disassembly'])]:
        for e in ranges:
            raw=bytes.fromhex(e['raw_hex']);v=int(e.get('va',e.get('va_start')),16)
            assert blob(v,len(raw))==raw
            ds=list(decoder.disasm(raw,v));assert sum(x.size for x in ds)==len(raw)
            ins.update((x.address,x) for x in ds)
            inherited.append(dict(report=report,id=e['id'],va=hex(v),size=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    for name,a,z in RANGES:
        ds=list(decoder.disasm(blob(a,z-a),a));pos=a
        for x in ds:assert x.address==pos;pos+=x.size;ins[x.address]=x
        assert pos==z,(name,hex(pos),hex(z))
        proof.append(data(name,a,z-a)|dict(va_end_exclusive=hex(z),instructions=[dict(va=hex(x.address),bytes_hex=x.bytes.hex(),mnemonic=x.mnemonic,operands=x.op_str) for x in ds]))
    anchors={0x156588:'ff5240',0x156591:'89432c',0x15659f:'894330',
        0x156701:'83f803',0x15671b:'8b8688ed3500',0x156723:'83f804',
        0x156728:'8b8e28ee3500',0x15673d:'ff5240',0x15a98c:'8b4230',0x15a991:'8b422c',
        0x14f7c1:'ff5024',0x140b92:'6a03',0x140bd0:'c744242000002044',
        0x1647f4:'8b048554de3500'}
    for v,h in anchors.items():assert ins[v].bytes.hex()==h,(hex(v),ins[v].bytes.hex(),h)
    for v,target in [(0x14f7c7,0x140b50),(0x140b9b,0x137fd0),(0x140be6,0x1375e0),
                     (0x140a24,0x136f60),(0x140b45,0x15d460)]:
        assert ins[v].mnemonic=='call' and ins[v].operands[0].imm==target
    assert u(off(0x2e99a0+0x24))==0x15a950
    assert [u(off(0x2ec384+4*i)) for i in range(5)]==[0x1409b0,0x140b10,0x140a00,0x140b20,0x140a30]
    state_tables=[]
    for name,vt,getter,writer in [('ordinary',0x2eb790,0x1620c0,0x14965a),('battle',0x2eb808,0x163fe0,0x149428),('championship',0x2eb9e8,0x1647f0,0x14949a)]:
        assert u(off(vt+0x40))==getter
        assert ins[writer].op_str==f'dword ptr [esi], {hex(vt)}'
        state_tables.append(data(name+'_vtable_description_pointer',vt+0x40,4)|dict(vtable=hex(vt),getter=hex(getter),vtable_write=hex(writer),runtime_active_state_proven=False))

    src=load(context['source_baseline'],context['source_baseline_sha256']);by_source={e['id']:e for e in src['records']}
    inf=read(src['source_path'],src['source_sha256'])
    ids={x['id'] for x in context['exact_target_records']};assert len(ids)==110
    entries={};bindings=[];reviewed={e['id']:e for e in review['entry_reviews']};assert set(reviewed)==ids
    for package in review['package_bindings']:
        d=load(package['draft_path'],package['draft_sha256']);c=load(package['context_path'],package['context_sha256'])
        assert c['draft_sha256']==package['draft_sha256']
        ce={e['id']:e for e in c['entries']}
        assert len(d['entries'])==package['entries'] and {e['id'] for e in d['entries']}==set(package['reviewed_ids'])
        for e in d['entries']:
            id=e['id'];s=by_source[id];r=reviewed[id];text=e['draft_text']
            assert id not in entries and r['draft_text']==text and r['source_text']==s['raw_value']
            raw=inf[s['line_offset']:s['line_offset']+s['line_size']]
            assert raw.hex()==s['raw_line_hex'] and hashlib.sha256(raw).hexdigest()==r['source_line_sha256']
            assert hashlib.sha256(text.encode()).hexdigest()==r['draft_utf8_sha256']
            assert not re.search(r'[\\\r\n<>{}]',text+s['raw_value']) and not r['protected_tokens']
            assert ce[id]['source_record']==s
            entries[id]=dict(id=id,wording_id=d['draft_id']+':'+id,draft_text=text,
                draft_path=package['draft_path'],draft_sha256=package['draft_sha256'],context_path=package['context_path'],context_sha256=package['context_sha256'],
                independent_review_report=REVIEW,independent_review_sha256=REVIEW_SHA,source_record=copy.deepcopy(s),
                source_line_sha256=r['source_line_sha256'],role=r['role'],required_font_families=['FONT_SIMPLE'],style_index=3,
                controls=[],initial_control_disable_flag=0,later_writers_exhausted=False,exact_pointer_joins=[],
                human_approved=False,runtime_verified=False,selected_for_build=False)
        bindings.append(copy.deepcopy(package))
    assert set(entries)==ids
    # Every normal copied source node is a concrete coordinate pair. Four
    # special training nodes bypass the dynamic description writers and are
    # outside this110 scope.
    nodes=[];node_by_coords={}
    for i in range(27):
        va=0x35eec8+60*i;raw=blob(va,60);coords=struct.unpack_from('<2I',raw)
        node=data('source_level_node',va,60)|dict(index=i,numeric_coordinates=list(coords),special_flag=raw[52])
        nodes.append(node)
        if not raw[52]:assert coords not in node_by_coords;node_by_coords[coords]=node
    assert len(node_by_coords)==23
    table_specs=[('description',0x35dd18,23),('battle_description',0x35ddb8,13),
        ('championship_description',0x35de54,6),('lock',0x35df28,22),
        ('description_at_3',0x35ed88,23),('description_at_4',0x35ee28,23)]
    joins=[];tables=[];role_counts={}
    for role,address,count in table_specs:
        table=context['global_source_evidence']['pointer_tables'][role]
        tables.append(data(role,address,4*len(table)))
        matched=[]
        for row in table:
            slot=row['slot'];assert int(row['va'],16)==address+4*slot
            assert blob(address+4*slot,4).hex()==row['raw_hex']
            target=u(off(address+4*slot))
            if not target:continue
            key=cstring(target);assert key['raw_hex']==row['target']['raw_hex']
            id='global_en:'+key['text']
            if id not in ids:continue
            coords=None if role=='championship_description' else [slot//3,slot%3]
            if coords is not None:assert tuple(coords) in node_by_coords
            if role=='lock':
                selection='0x1566EE/0x156594 table result -> record+0x30; selected byte+0x0C!=0 and owner+0x134==0 (ordinary copied list). Other owner modes>=2 use LOCK_LEVELS_GENERAL instead.'
            elif role.startswith('description_at_'):
                selection='Ordinary copied list, special+0x34==0; 0x160BF0 return=='+role[-1]+' selects this table at0x156701..0x156740 ->record+0x2C; selected byte+0x0C==0.'
            else:
                selection='Active game-state virtual+0x40 targets '+{'description':'0x1620C0','battle_description':'0x163FE0','championship_description':'0x1647F0'}[role]+'; result stored atrecord+0x2C by0x15673D/0x156740 or0x156588/0x156591; selected byte+0x0C==0. Mode0 copied list uses virtual getter only when0x160BF0 return not3/4.'
            j=dict(id=id,role=role,table_va=hex(address),table_slot=slot,pointer=copy.deepcopy(row),target=key,
                numeric_coordinates=coords,index_expression='first argument only; second ignored' if coords is None else '3*first+second',
                copied_normal_node=None if coords is None else node_by_coords[tuple(coords)],selection=selection,
                selected_node='Last node in owner+0x120 list with record+0x1C==0; getter0x15A950.',
                factory_chain='screen virtual+0x24 ->0x15A950 ->0x140B50 ->0x137FD0(style3,context4)',
                font='FONT_SIMPLE',conditional=True,accepted_runtime_state_proven=False,later_writers_exhausted=False)
            joins.append(j);entries[id]['exact_pointer_joins'].append(j);matched.append(id)
        assert len(matched)==count,(role,len(matched),count)
        role_counts[role]=count
    assert len(joins)==110 and all(len(e['exact_pointer_joins'])==1 for e in entries.values())
    screens=[]
    for e in context['global_source_evidence']['screens']:
        if '<LEVELSELECT' not in e['text']:continue
        raw=read(e['source'],e['sha256']);assert raw[e['byte_offset']:e['byte_offset']+e['byte_size']].hex()==e['raw_hex']
        tag=re.search(r'<SUBTITLE\b[^>]*>',e['text'])[0]
        assert 'verticalposition="0.82"' in tag and 'horizontalposition="0.5"' in tag
        screens.append(copy.deepcopy(e))
    assert len(screens)==4
    style=copy.deepcopy(prior['style_evidence']['3']);sb=read(style['source_path'])
    assert sb[style['byte_offset']:style['byte_offset']+len(bytes.fromhex(style['raw_hex']))].hex()==style['raw_hex']
    assert style['font']=='FONT_SIMPLE' and style['scale']==.8 and style['line_spacing']==1
    constants=[]
    for v,value in [(0x30aaa0,640),(0x30aa9c,480),(0x30aa34,100),(0x30aa0c,20),(0x30aa2c,10)]:
        assert struct.unpack('<f',blob(v,4))[0]==value
        constants.append(data('geometry_constant',v,4)|dict(value=value))
    return dict(audit_id='level_description_consumers_001',source_context=CTX,source_context_sha256=CTX_SHA,
        independent_review=REVIEW,independent_review_sha256=REVIEW_SHA,bindings=bindings,
        entries=[entries[id] for id in sorted(entries)],exact_pointer_joins=joins,role_counts=role_counts,
        style_evidence=style,screens=screens,bounded_disassembly=proof,inherited_bounded_ranges=inherited,
        state_getter_vtables=state_tables,source_list_nodes=nodes,data_evidence=tables,constants=constants,
        byte_anchors={hex(v):h for v,h in anchors.items()},
        layout=dict(font='FONT_SIMPLE',style_index=3,scale=.8,line_spacing=1,header_height=23,
            nominal_one_row_height=18.4,rectangle_width=640,rectangle_height=200,rest_center=[320,393.6],
            rest_rectangle=[0,293.6,640,493.6],all110_authored_rows=1,word_wrap=False,auto_shrink=False,
            fixed_copied_prose_buffer=None,static_row_cap=None,initial_control_disable_flag=0,
            nominal_row_cap_note='200/18.4 permits10 whole metric rows, not a parser limit or approved safe area. Current110 contains no newline controls.',
            geometry_source='0x140B50..0x140C20 creates style3 text and sets x0..640,y480*owner+8 +/-100. Base attribute handler stores FES rest position; draw scale1.',
            rectangle_limit='The200-high rectangle extends below480 atY.82. One nominal row is centered at393.6; do not mistake the rectangle for a visibility guarantee.',
            background='Constructor creates separate dark0xFF111111 primitive. Factory writes measured text width+20 and height+10 into its geometry; this is padding, not a larger text wrapping width.',
            jitter='0x140A40 derives small time-dependent offsets for background and text; exact current phase and blending remain unverified.',
            overflow='Shared0x1376F0 overflow path forces left justification and right-edge glyph opacity changes; no wrap/shrink or general vertical scissor is proven.',
            actual_widths='Use exact supplied ABC left+advance scaled0.8; missing glyph rows must remain null.',
            actual_runtime_fit=False),
        conditions=['Exact tables and getter/factory joins establish conditional family consumption, not active game state, selection or residency.',
            'The six championship keys use first index alone. Do not multiply by3 or assign table slot meanings from an enum.',
            'List mode1 miniseries copy and special training nodes are outside this new110 denominator. General locked fallback for other modes is a different source record.',
            'No new action tokens occur. All110 supplied strings are one authored row; no automatic line breaking is assumed.',
            'Runtime accepted state ranges, later writers, resource loading, CPU/GPU blending, neighbors and display overscan remain unknown.'],
        runtime_verified=False,fonts_changed=False)
