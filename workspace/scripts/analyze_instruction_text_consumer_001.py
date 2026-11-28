"""Fixed-source, file-only instruction/lock consumer audit. No product writes.

Default and --check are read-only; --write creates only the two new reports and
refuses existing output. Missing glyph metrics are never silently substituted.
The explicitly named hypothetical 18-unit scenario is NOT an actual layout pass.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_instruction_text_consumer_001.py'
TEST = 'tests/test_instruction_text_consumer_001.py'
OUT = 'work/analysis/instruction_text_consumer_001.json'
DOC = 'docs/instruction_text_consumer_001.md'
XBE = 'extracted/disc/default.xbe'
CTX = 'work/analysis/miniseries_context_001.json'
OLD = 'work/analysis/ui_font_requirements_010.json'
SRC = 'workspace/text/source/global_en_strings.json'
STYLE = 'extracted/jam/global_en/fontstyle.txt'
SIMPLE = 'work/font_expanded_candidates_002/simple/fe_font_simple.abc'
BIO = 'work/biography_simple_candidate_001/assets/fe_font_simple.abc'
PACKAGES = [
    ('lam', '001', 'ddb4922bc7a7268a2255f407106d52c31e65557e385392eb44127026e4345cf3', 'dd50dc287c4627ea2ddef91eb3fe09aa7cdc6727911473b431ca1de3d1f2d8ba', '426498781a0cda36bf21a4961305ae093ea0eb7c7b31dc346ebfb04172ad694b'),
    ('ninja_chop', '002', 'b5c1509ec66873560e97f647b1ad130654f9d16ecf53b62d934b717864e6f868', '7487c5907ca49e91659a4a915ce18455dbe28b2736d00702134aa4d3360b6910', '1b0efe633367f554f344b8a700044a9473a8abe24cca4e5c0660e4781fcf0d77'),
    ('candi_lucy_monkey', '002', 'c0f6a5b24e16f4fc89a5bef46a430830e2752e5425b3df52d216347aebb63dc7', '0617fc72e3cd317e8d87dd112f8d9fcec72a12358816ecbb93c92a82331db4c7', '1fdba305661088276b3a9935db8cabbcd1678d013c35910dcc24716e71efde28'),
    ('captain_xui_shao', '001', 'ec485e30483cc2580a90a93599d0b0dbfe23e2ecb3b30708c46043d11883731a', '5ebc1c69ab98cf90c9a324c9030b9c467fa7d36a44d71f5575747ccbdfc74a55', '0058b47f21c8b12be9217064b50af7bccea0fbcecf5cf9895466b9dd443b89b6'),
]
PINS = {
    XBE: 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
    CTX: 'f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012',
    OLD: '75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900',
    SRC: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    STYLE: 'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490',
    SIMPLE: 'c6ad5b5450f1b49aba73ec159a6abec37ba672dd16cac69382f16deda97af590',
    BIO: '19199725d124713b2f3db3c59b4ea169c1b6430fa473e35ebd7c7b72ccc4e994',
}
RANGES = [
    ('instruction_tag_and_attributes', 0x14e1a0, 0x14e25f),
    ('instruction_factory', 0x1507e0, 0x15083d),
    ('instruction_constructor', 0x140030, 0x140073),
    ('instruction_attribute_handler', 0x140100, 0x140186),
    ('instruction_rectangle_and_text_creation', 0x140210, 0x1402bc),
    ('instruction_initialize_and_selection', 0x140510, 0x140648),
    ('instruction_horizontal_placement', 0x140670, 0x1406f7),
    ('instruction_vertical_placement', 0x140700, 0x14086d),
    ('instruction_reposition', 0x140870, 0x1408e4),
    ('instruction_animation_update', 0x1408f0, 0x140911),
    ('instruction_draw', 0x140920, 0x140949),
    ('base_constructor', 0x15cce0, 0x15cd4b),
    ('base_initial_entrance_position', 0x15cd70, 0x15cde1),
    ('base_position_attributes', 0x15d49a, 0x15d4ee),
    ('instruction_style_load', 0x137cfb, 0x137d5f),
    ('instruction_style_numeric_identity', 0x1383f0, 0x138464),
    ('keyed_factory', 0x137fd0, 0x138055),
    ('inf_loader', 0x1366a0, 0x136932),
    ('key_lookup', 0x136a20, 0x136ae2),
    ('text_constructor', 0x136af0, 0x136de7),
    ('initial_scale_parser', 0x136e50, 0x136eb8),
    ('glyph_header_height', 0x136150, 0x1361c8),
    ('text_measure', 0x137330, 0x1374d9),
    ('action_predicate_mapper', 0x1374e0, 0x1375dc),
    ('action_constructor', 0x1364f0, 0x136540),
    ('action_configuration_to_geometry', 0x136570, 0x13669f),
    ('controller_mapping', 0xaf630, 0xaf687),
    ('set_rectangle', 0x1375e0, 0x137653),
    ('layout_and_overflow', 0x1376f0, 0x137ace),
    ('glyph_opacity', 0x136470, 0x1364ec),
    ('text_reposition', 0x137160, 0x137230),
    ('text_draw', 0x136f60, 0x137023),
    ('miniseries_copy', 0x156820, 0x156998),
    ('lock_description_getter', 0x15a950, 0x15a99e),
    ('subtitle_virtual_dispatch', 0x14f7bc, 0x14f7cc),
    ('subtitle_factory_and_rectangle', 0x140b50, 0x140c20),
]
ACTIONS = dict(zip('hfarsjtgbx', range(10)))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]


def repertoire(text):
    points = sorted(set(map(ord, text)))
    return dict(count=len(points), hangul_count=sum(0xac00 <= c <= 0xd7a3 for c in points),
                codepoints=[f'U+{c:04X}' for c in points], characters=''.join(map(chr, points)))


def tokenize(text):
    """Only the observed token grammar, with explicit literal two-unit controls."""
    out = []
    i = 0
    while i < len(text):
        c = text[i]
        assert ord(c) >= 32 and not 0xd800 <= ord(c) <= 0xdfff
        assert c not in '<>{}', 'No prefix/block controls occur in this exact54 scope'
        if c == '\\':
            assert i+1 < len(text) and text[i+1] in 'n'+''.join(ACTIONS)
            token = text[i:i+2]
            out.append(dict(offset_utf16_units=len(text[:i].encode('utf-16le'))//2,
                            token=token, utf16le_hex=token.encode('utf-16le').hex(),
                            kind='newline' if token == '\\n' else 'action_icon',
                            action_index=ACTIONS.get(token[1])))
            i += 2
        else:
            i += 1
    return out


def abc_metrics(raw):
    header = struct.unpack_from('<7I', raw)
    assert len(raw) == 28 + header[6]*24
    glyphs = {}
    for i in range(header[6]):
        u, v, u1, v1, a, width, advance, cp = struct.unpack_from('<4f3hH', raw, 28+24*i)
        if cp in glyphs:
            assert cp == 0x7f and (a,width,advance) == (glyphs[cp]['left'],glyphs[cp]['bitmap_width'],glyphs[cp]['advance'])
            glyphs[cp].setdefault('duplicate_identical_metric_record_indices',[]).append(i)
            continue
        glyphs[cp] = dict(record_index=i, offset=28+24*i, left=a, bitmap_width=width,
                          advance=advance, measured_advance=a+advance)
    return header, glyphs


def measure(text, glyphs, icon_advances, *, scale, spacing, height=23, hypothetical=False):
    """Metrics only: no invented glyph, texture, wrapping, fit or visibility claim.

    Exact row widths are null if any ordinary glyph is absent. The optional
    separate scenario assigns18 ONLY to missing Hangul, never to other missing
    glyphs. Controller-dependent icons retain width alternatives.
    """
    tokenize(text)
    scale, spacing = f32(scale), f32(spacing)
    rows = []
    for n, row in enumerate(text.split('\\n')):
        known_low = known_high = 0
        missing = []
        icons = []
        i = 0
        while i < len(row):
            c = row[i]
            if c == '\\':
                token = row[i:i+2]
                widths = icon_advances[token[1]]
                known_low += min(widths)
                known_high += max(widths)
                icons.append(dict(token=token, action_index=ACTIONS[token[1]], advances=widths))
                i += 2
                continue
            cp = ord(c)
            if cp not in glyphs:
                missing.append(c)
                if hypothetical:
                    assert 0xac00 <= cp <= 0xd7a3, ('Non-Hangul hypothetical substitution forbidden', cp)
                    known_low += 18
                    known_high += 18
            else:
                advance = glyphs[cp]['measured_advance']
                known_low += advance
                known_high += advance
            i += 1
        complete = not missing or hypothetical
        rows.append(dict(row_1based=n+1, text=row, blank=not row.strip(),
                         missing_glyph_occurrences=len(missing), missing=repertoire(''.join(missing)),
                         action_icons=icons,
                         known_component_width_range=[f32(known_low*scale), f32(known_high*scale)],
                         measured_width_range=[f32(known_low*scale), f32(known_high*scale)] if complete else None))
    # The source has three protected terminal newline tokens. Model the actual
    # circular glyph-list cursor from1373AD/1373F6, rather than deleting these
    # trailing blank segments or importing a SCROLLY convention.
    assert rows[0]['text']
    items = re.findall(r'\\[a-z]|[^\\]',text)
    node_count = sum(x != '\\n' for x in items)
    assert node_count > 1
    cursor, first, height_steps = 0, True, 0
    for item in items:
        if first:
            first = False
        else:
            cursor = (cursor+1) % (node_count+1)
        if item == '\\n':
            following = (cursor+1) % (node_count+1)
            if following != node_count:  # sentinel is the node_count index
                height_steps += 1
            cursor = (following-1) % (node_count+1)
            first = True
    #13740E/137410 add and store height after each newline; float32 template
    #spacing is multiplied before addition, then the final metric is scaled.
    h = float(height)
    for _ in range(height_steps):
        h = f32(h+height*spacing)
    h = f32(h*scale)
    assert height_steps == len(rows)-1, 'Observed source profile changed; inspect exact list traversal'
    complete = all(x['measured_width_range'] is not None for x in rows)
    width = [max(x['measured_width_range'][j] for x in rows) for j in (0, 1)] if complete else None
    return dict(rows=rows, authored_row_count=len(rows), blank_rows=sum(x['blank'] for x in rows),
                source_font_header_height=height, scale=scale, line_spacing=f32(spacing),
                measured_height_newline_steps=height_steps,terminal_blank_row_preserved=not rows[-1]['text'],
                nominal_height_if_all_required_glyphs_exist=h,
                max_width_range=width, all_glyph_metrics_supplied=not any(x['missing_glyph_occurrences'] for x in rows),
                hypothetical_missing_Hangul_advance18=hypothetical,
                actual_layout_pass=False)


def build():
    hashes = {}
    def read(p, expected=None):
        raw = (ROOT / p).read_bytes()
        observed = sha(raw)
        assert expected is None or observed == expected, (p, observed, expected)
        hashes[p] = observed
        return raw
    def load(p, expected=None):
        return json.loads(read(p, expected))
    for p, expected in PINS.items():
        read(p, expected)
    read(SCRIPT)
    read(TEST)
    b = read(XBE)
    u = lambda p: struct.unpack_from('<I', b, p)[0]
    sections = [struct.unpack_from('<9I', b, u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
    def off(v, n=1):
        choices = [s for s in sections if s[1] <= v and v+n <= s[1]+s[4]]
        assert len(choices) == 1, (hex(v), n)
        s = choices[0]
        return s[3]+v-s[1]
    def blob(v, n):
        p = off(v, n)
        return b[p:p+n]
    def data(name, v, n):
        raw = blob(v, n)
        return dict(id=name, va=hex(v), file_offset=off(v, n), size_bytes=n, raw_hex=raw.hex(), sha256=sha(raw))
    def string(v):
        p = off(v)
        raw = b[p:b.index(b'\0', p)+1]
        return data('ascii_string', v, len(raw)) | dict(text=raw[:-1].decode('ascii'))

    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    decoder.detail = True
    evidence, ins = [], {}
    for name, a, z in RANGES:
        ds = list(decoder.disasm(blob(a, z-a), a))
        pos = a
        for x in ds:
            assert x.address == pos
            pos += x.size
            ins[x.address] = x
        assert pos == z, (name, hex(pos), hex(z))
        evidence.append(data(name, a, z-a) | dict(va_end_exclusive=hex(z),
            instructions=[dict(va=hex(x.address), bytes_hex=x.bytes.hex(), mnemonic=x.mnemonic, operands=x.op_str) for x in ds]))

    anchors = {
        0x14003f: 'c706d8c32e00', 0x140045: '89567c', 0x140048: '888e80000000',
        0x140054: 'c740041a000000', 0x140170: '888380000000',
        0x14053e: 'c783d000000017000000', 0x140610: '8b148d50003600',
        0x140625: 'bf03000000', 0x140290: '8b8cc588000000',
        0x14029b: '6a04', 0x14029d: '51',
        0x137fe8: '8b5c866c', 0x137ffe: '6a00', 0x138001: '6a01',
        0x136bb0: '884d3a', 0x136bdd: '897d14',
        0x1368ac: '8944fa04', 0x136ad8: '8b44c204',
        0x137d18: '8987c8000000', 0x137d54: '8987d4000000',
        0x138404: 'b817000000', 0x13845b: 'b81a000000',
        0x13778c: 'b803000000', 0x137a43: '6a00', 0x137a86: '68cdcccc3e',
        0x15a96f: '8a420c', 0x15a98c: '8b4230', 0x140b92: '6a03',
    }
    for v, h in anchors.items():
        assert ins[v].bytes.hex() == h, (hex(v), ins[v].bytes.hex(), h)
    for v, target in [(0x14e1b8,0x1507e0),(0x1507f3,0x140030),(0x14062b,0x140280),
                      (0x1402a2,0x137fd0),(0x140272,0x1375e0),(0x137643,0x1376f0),
                      (0x138008,0x136af0),(0x14093b,0x136f60),(0x13657a,0xaf630)]:
        assert ins[v].mnemonic == 'call' and ins[v].operands[0].imm == target
    assert u(off(0x140658+4*2)) == 0x140605
    vtable = [u(off(0x2ec3d8+4*i)) for i in range(5)]
    assert vtable == [0x140080,0x140510,0x140920,0x140100,0x1408f0]
    assert u(off(0x2e99a0+0x24)) == 0x15a950
    assert string(0x2eb4f0)['text'] == 'INSTRUCTION'
    assert string(0x2ed4a8)['text'] == 'pauseinstruction'

    constants = []
    for v, expected in [(0x30aaa0,640),(0x30aa9c,480),(0x30ab90,320),(0x30ac70,240),
                        (0x30a988,.5),(0x30aa1c,15),(0x30aa34,100),(0x30aa3c,1.5)]:
        value = struct.unpack('<f', blob(v, 4))[0]
        assert value == expected
        constants.append(data('float_constant', v, 4) | dict(value=value))
    styles = {}
    sb = read(STYLE)
    for index, name, address in [(23,'STYLE_INSTRUCTION_LEVEL',0x2ef5c4),
                                 (26,'STYLE_PAUSE_INSTRUCTION',0x2ef574),
                                 (3,'STYLE_SUBTITLE',0x2ef780)]:
        assert string(address)['text'] == name
        pattern = rb'CFontStyleTemplate '+name.encode()+rb'\s*\{[^}]*\}'
        m = re.search(pattern, sb)
        assert m
        text = m[0].decode('ascii')
        assert 'Font ( FONT FONT_SIMPLE )' in text
        scale = float(re.search(r'FontScale\s*\(\s*([0-9.]+)', text)[1])
        spacing = float(re.search(r'LineSpacing\s*\(\s*([0-9.]+)', text)[1])
        styles[str(index)] = dict(index=index, name=name, font='FONT_SIMPLE', scale=scale,
            line_spacing=spacing, vertical_justify='MIDDLE', horizontal_justify='CENTRE', wonk=True,
            source_path=STYLE, byte_offset=m.start(), raw_hex=m[0].hex(), source_block=text,
            numeric_identity_source='0x1383F0..0x138464 and exact manager slots' if index != 3 else OLD)
    assert (styles['23']['scale'],styles['26']['scale']) == (1,1)
    assert (styles['23']['line_spacing'],styles['26']['line_spacing']) == (1.2,1.2)
    assert styles['3']['scale'] == .8 and styles['3']['line_spacing'] == 1

    context, previous, source = load(CTX), load(OLD), load(SRC)
    inf = read(source['source_path'], source['source_sha256'])
    source_by_id = {e['id']:e for e in source['records']}
    screens = []
    for e in context['screens']:
        raw = read(e['source'], e['sha256'])
        assert raw[e['byte_offset']:e['byte_offset']+e['byte_size']] == bytes.fromhex(e['raw_hex'])
        screens.append(copy.deepcopy(e))
    initial = next(e for e in screens if e['source'].endswith('/varietyinitial.fes'))['text']
    pause = next(e for e in screens if e['source'].endswith('/pausevarietyinst.fes'))['text']
    assert 'pauseinstruction=' not in initial and 'pauseinstruction="true"' in pause
    for text in [initial,pause]:
        tag = re.search(r'<INSTRUCTION\b[^>]*>',text)[0]
        assert 'verticalposition="0.46"' in tag and 'horizontalposition="0.5"' in tag
        assert 'instructiontype=' not in tag and 'textstyle=' not in tag

    # Exact icon tables, NOT physical-button labels. The three settings are a
    # bounded domain, conditional on actual selector being0..2; its upstream
    # domain validation and current controller are not claimed here.
    maps = {hex(v):[u(off(v)+i*4) for i in range(30)] for v in [0x369150,0x3691c8]}
    icon_records = []
    for i in range(12):
        g = struct.unpack('<4f3hH', blob(0x3607a0+24*i,24))
        assert g[4] == 0 and g[5] == g[6] and g[6] in [1,2]
        icon_records.append(data('icon_record',0x3607a0+24*i,24) | dict(index=i,left=g[4],bitmap_width_factor=g[5],advance_factor=g[6]))
    icon_advances = {}
    action_proofs = []
    for token, index in ACTIONS.items():
        alternatives = []
        for address, values in maps.items():
            for setting in range(3):
                icon = values[3*index+setting]
                alternatives.append(dict(table=address, configuration_selector=setting, icon_index=icon,
                                         measured_advance_at_SIMPLE_height23=23*icon_records[icon]['advance_factor']))
        icon_advances[token] = sorted({a['measured_advance_at_SIMPLE_height23'] for a in alternatives})
        action_proofs.append(dict(token='\\'+token, action_index=index, alternatives=alternatives))
    assert icon_advances['j'] == [23] and icon_advances['a'] == [23]
    assert icon_advances['g'] == [23] and icon_advances['s'] == [23,46]

    fonts = {}
    for name, p in [('expanded002',SIMPLE),('standalone_biography001',BIO)]:
        h, glyphs = abc_metrics(read(p))
        assert h[1] == 23 and h[2:4] == (512,1024)
        assert all(g['measured_advance'] == 18 for cp,g in glyphs.items() if 0xac00 <= cp <= 0xd7a3)
        fonts[name] = dict(path=p, sha256=hashes[p], header=list(h), glyphs=glyphs)
    drafts = {}
    bindings = []
    for short, version, dh, ch, rh in PACKAGES:
        name = 'miniseries_'+short+'_instructions'
        dp = 'workspace/text/translation/'+name+'_draft_'+version+'.json'
        cp = 'workspace/text/reports/'+name+'_'+version+'/context.json'
        rp = 'work/analysis/'+name+'_review_'+version+'.json'
        draft, package, review = load(dp,dh), load(cp,ch), load(rp,rh)
        assert draft['context_package'] == cp and package['draft_path'] == dp and package['draft_sha256'] == dh
        if 'reviewed_draft' in review:
            assert review['reviewed_draft']['sha256'] == dh and review['reviewed_context']['sha256'] == ch
        else:
            assert review['baseline']['draft_sha256'] == dh and review['baseline']['context_sha256'] == ch
        contexts = {e['id']:e for e in package['entries']}
        for e in draft['entries']:
            assert e['id'] not in drafts
            c = contexts[e['id']]
            assert c['source_record']['raw_line_hex'] == source_by_id[e['id']]['raw_line_hex']
            drafts[e['id']] = dict(entry=e, context=c, draft_path=dp, context_path=cp, review_path=rp)
        bindings.append(dict(draft_path=dp,draft_sha256=dh,context_path=cp,context_sha256=ch,
                             review_path=rp,review_sha256=rh,entries=len(draft['entries']),human_approved=False))
    assert len(drafts) == 54
    entries = []
    groups = []
    for group in context['functional_groups']:
        actor, episode = group['actor_table_index'], group['episode_index_zero_based']
        index = 3*actor+episode
        assert 0 <= actor < 9 and 0 <= episode < 3 and index == group['menu_record_index']
        menu = blob(0x35f520+60*index,60)
        assert menu.hex() == group['menu_record']['raw_hex']
        joins = {}
        for role, pointer in [('instruction',0x360050+4*index),('lock',0x35f520+60*index+0x30)]:
            src = group['english'][role]
            p = u(off(pointer))
            key = string(p)
            assert key['text'] == src['key']
            assert key['raw_hex'] == group['pointer_evidence'][role]['target']['raw_hex']
            assert blob(pointer,4).hex() == group['pointer_evidence'][role]['raw_hex']
            r = source_by_id[src['id']]
            raw_line = inf[r['line_offset']:r['line_offset']+r['line_size']]
            assert raw_line.hex() == src['raw_line_hex'] == r['raw_line_hex']
            rec = drafts[src['id']]
            t = rec['entry']['draft_text']
            src_tokens, target_tokens = tokenize(src['raw_value']), tokenize(t)
            assert [x['token'] for x in src_tokens] == [x['token'] for x in target_tokens]
            assert [not x.strip() for x in src['raw_value'].split('\\n')] == [not x.strip() for x in t.split('\\n')]
            scale, spacing = (1,1.2) if role == 'instruction' else (.8,1)
            layouts = {}
            for fname, font in fonts.items():
                layouts[fname] = measure(t,font['glyphs'],icon_advances,scale=scale,spacing=spacing)
            hypothetical = measure(t,fonts['standalone_biography001']['glyphs'],icon_advances,
                                   scale=scale,spacing=spacing,hypothetical=True)
            text_only = re.sub(r'\\[a-z]','',t)
            ref = dict(role=role,pointer=data(role+'_pointer',pointer,4),target=key)
            joins[role] = ref
            entries.append(dict(id=src['id'],group=group['group_id'],role=role,actor=actor,episode=episode,
                source_record=src, draft_text=t, draft_utf16_units=len(t.encode('utf-16le'))//2,
                draft_utf16le_sha256=sha(t.encode('utf-16le')), wording_id=rec['context']['wording_id'],
                draft_path=rec['draft_path'],draft_sha256=hashes[rec['draft_path']],
                context_path=rec['context_path'],context_sha256=hashes[rec['context_path']],
                independent_review_path=rec['review_path'],independent_review_sha256=hashes[rec['review_path']],
                human_approved=False,selected_for_build=False,runtime_verified=False,
                required_font_families=['FONT_SIMPLE'], initial_control_disable_flag=0,
                later_writers_exhausted=False, style_indices=[23,26] if role == 'instruction' else [3],
                consumer_route='instruction_slot3' if role == 'instruction' else 'selected_lock_subtitle',
                exact_pointer_join=ref,source_tokens=src_tokens,draft_tokens=target_tokens,
                rendered_ordinary_glyph_repertoire=repertoire(text_only),
                action_icons_are_not_text_font_glyphs=True,
                actual_candidate_metric_models=layouts,
                hypothetical_missing_Hangul_advance18=hypothetical,
                source_English_metric_model=measure(src['raw_value'],fonts['expanded002']['glyphs'],icon_advances,scale=scale,spacing=spacing)))
        groups.append(dict(group_id=group['group_id'],actor=actor,episode=episode,index=index,
                           menu_record=data('menu_record',0x35f520+60*index,60),joins=joins))
    assert len(entries) == 54 and len(groups) == 27
    unresolved = [copy.deepcopy(e) for e in previous['entries'] if not e['required_font_families']]
    assert len(unresolved) == 13
    all_text = ''.join(e['rendered_ordinary_glyph_repertoire']['characters'] for e in entries)
    new_demand = repertoire(all_text)
    supply = {}
    for name, font in fonts.items():
        missing = ''.join(chr(c) for c in sorted(set(map(ord,all_text))-font['glyphs'].keys()))
        supply[name] = dict(path=font['path'],sha256=font['sha256'],header=font['header'],
            candidate_only=True,integrated_by_this_audit=False,comparison_scope='new54 only, not a recalculated426 catalog',
            missing_from_new54=repertoire(missing),repertoire=new_demand,
            all54_have_complete_metrics=all(e['actual_candidate_metric_models'][name]['all_glyph_metrics_supplied'] for e in entries))
    instructions = [e for e in entries if e['role']=='instruction']
    locks = [e for e in entries if e['role']=='lock']
    scenario_max_width = max(e['hypothetical_missing_Hangul_advance18']['max_width_range'][1] for e in instructions)
    scenario_max_height = max(e['hypothetical_missing_Hangul_advance18']['nominal_height_if_all_required_glyphs_exist'] for e in instructions)
    limits = [
        'Static source route only. Requires these FES objects, game mode/actor/episode, resident map/style/font, successful allocations/lookups and retained fields. Other writers and actual entered state are not exhausted.',
        'No new complete426 demand audit is published here. Audit010 current372 and its13 unresolved records are preserved verbatim. No biography text or combo alternative is added to this54 scope.',
        'Neither SIMPLE candidate covers these54 texts. Exact incomplete row widths remain null; known-component widths are not successful layouts. No missing-glyph fallback is counted as Korean coverage.',
        'The separately named18-unit missing-Hangul scenario is a planning hypothesis only. No glyphs, fonts, prose or spacing were changed. It is not product selection or permission to shorten text.',
        'Layout measurement uses ABC advances, not ink bounds. Shadows, one-unit Wonk jitter, overscan, animations, neighboring UI, load status and whole-screen overlap require separate verification.',
        'Icon alternatives are conditional on configuration selector0..2 and controller mapping table branch. Upstream selector validation and current controller are unknown. Tokens must not be replaced by fixed button labels.',
        'The renderer has no discovered fixed text or authored-row buffer in this path. This is not an unlimited allocation guarantee: total resource/heap budgets and malformed-input behavior are unverified.',
        'No UI, emulator, input, window or process-state manipulation. No game/source/INF/JAM/ISO/font/translation/prior-report modification. ORNATE003 remains old372-only evidence and does not establish new SIMPLE coverage.',
    ]
    findings = [
        'INSTRUCTION exact tag0x2EB4F0 calls0x1507E0; its0xE4-byte allocation calls0x140030. Constructor installs vtable0x2EC3D8, whose initialize/draw/attribute/update slots point to0x140510/0x140920/0x140100/0x1408F0.',
        'Constructor initializes instruction type+0x7C=4, pause flag+0x80=0 and four24-byte text slots at+0x84 with style26. Neither exact screen specifies instructiontype. Initial screen omits pauseinstruction; pause screen includes it. Attribute handler sets+0x80=1 on exact name match (the bounded branch does not parse its value).',
        'Initialization for pause flag0 sets slot3 style23 at owner+0xD0; pause flag1 retains style26. Default type4 dispatches through game_state+0x10; exact table index2 enters0x140605. It indexes0x360050 by3*actor(+0x30)+episode(+0x0C). All27 exact pointers join source IDs. Both paths choose slot3 and call0x140280, which loads style from slot+4 and calls keyed factory with context4.',
        'Manager+c8 (0x6C+4*23) loads STYLE_INSTRUCTION_LEVEL; manager+d4 loads STYLE_PAUSE_INSTRUCTION. Independent string-to-index converter returns23/26. Both source templates select SIMPLE, scale1.0, centre/middle, Wonk true, LineSpacing1.2, VOffset0. Initial uses brown text/shadowalpha210; pause white text/black shadowalpha255.',
        'The key factory lookup returns the resident UTF-16 value pointer. It pushes ownership/no-copy flag1 and control-disable flag0; constructor retains pointer at+0x14 and controls at+0x3A. INF loader points its map at the loaded resource and terminates values in place. No fixed copied-prose buffer or row-cap comparable to SCROLLY is present. The four instruction slots are four text objects, not four lines.',
        'Literal backslash+n consumes twoUTF-16 units, creates no glyph, and advances a row. Blank authored segments are preserved, including three terminal newline tokens (LAM2/LUCY3/XUITAN3). The metric model follows the circular glyph-list traversal for those terminal tokens rather than deleting empty rows. A physical U+000A is skipped by these metric/layout loops, not an equivalent row token. Action sequences create one configuration-dependent icon object, not literal letters or fixed labels. In this scope j/a/g advance23, s advances23 or46 for SIMPLE height23 under bounded controller selectors.',
        '0x140210 sets rectangle center(owner+0xC*640,owner+0x10*480) with half-width320/half-height240. With the declared rest position(.5,.46), nominal rectangle is[0,-19.2,640,460.8]. No narrower text margin is imposed here. Single populated slot3 gives zero horizontal/vertical stacking offset;0x140870 follows current animated center via translation, not resize.',
        '0x137330 measures max explicit-line width from ABC signed left+advance and sums font header height23 with LineSpacing1.2 between rows. It neither wraps words nor limits character count. 0x1376F0 compares dimensions with rectangle, switches horizontal alignment to left on either overflow, and applies0 or0.4 opacity to right-edge overflow glyphs. No auto-shrink or vertical reflow was found; no general vertical scissor is established by this routine.',
        'Both screens share position/entrance0.40,delay0.15,SLIDE_DOWN,exit0.25,SLIDE_UP. Pause has a different screen type and no LOAD/SUBTITLE elements. Initial has LOAD at(.5,.75) and SUBTITLE at(.5,.82). Their visual collision bounds are not inferred from instruction rectangle.',
        'Locks are separate from INSTRUCTION: mode1 copied records retain+0x30 lock pointers. Getter0x15A950 scans selected+0x1C==0 records; nonzero byte+0x0C and mode1 reads+0x30, zero reads+0x2C description. It returns the last qualifying record, not necessarily the first title record. Screen virtual+0x24 passes returned key to subtitle factory style3 SIMPLE scale0.8, line spacing1.0. Exact27 locks join; flag origin, later writes and current selection remain conditional.',
    ]
    result = dict(schema_version=1,audit_id='instruction_text_consumer_001',runtime_verified=False,
        scope=dict(new_records=54,instructions=27,locks=27,cumulative_demand_recalculated=False,
                   prior_audit=OLD,prior_audit_sha256=hashes[OLD],prior_count=372),
        findings=findings,limits=limits,bindings=bindings,entries=entries,exact_group_joins=groups,
        style_evidence=styles,screens=screens,
        instruction_layout=dict(width=640,height=480,rest_center=[320,220.8],nominal_rest_rectangle=[0,-19.2,640,460.8],
            scale=1,line_spacing=f32(1.2),static_row_buffer_cap=None,fixed_copied_prose_capacity=None,
            word_wrap=False,auto_shrink=False,narrower_text_margin_observed=False,visible_safe_area_proven=False,
            current_authoring_row_range=[min(e['actual_candidate_metric_models']['expanded002']['authored_row_count'] for e in instructions),max(e['actual_candidate_metric_models']['expanded002']['authored_row_count'] for e in instructions)],
            glyph_height23_nominal_max_rows_within480=17,
            row_limit_note='17 is derived from23+(rows-1)*23*1.2<=480, not a parser cap or UI-safe maximum.',
            current_max_utf16_units=max(e['draft_utf16_units'] for e in instructions),
            no_overflow_claim='No complete actual Korean layout result while required glyphs are missing.'),
        lock_layout=dict(style=3,font='FONT_SIMPLE',scale=.8,line_spacing=1,rectangle_width=640,rectangle_height=200,
                         subtitle_rest_y=.82*480,rectangle=[0,.82*480-100,640,.82*480+100],
                         safe_area_proven=False),
        new54_supply_comparison=supply,
        hypothetical_metric_scenario=dict(name='Missing Hangul assigned18-unit advance only for planning',
            assumption='Future added Hangul match existing candidates A=0, advance=18; SIMPLE header stays23; no other metric change; all glyphs actually present; bounded icons resolved.',
            hypothetical=True,actual_layout_pass=False,fonts_built=False,
            max_instruction_width=scenario_max_width,max_instruction_height=scenario_max_height,
            nominal_instruction_width_slack=640-scenario_max_width,nominal_instruction_height_slack=480-scenario_max_height,
            max_lock_width=max(e['hypothetical_missing_Hangul_advance18']['max_width_range'][1] for e in locks),
            conditional_nominal_overflow_count=sum(e['hypothetical_missing_Hangul_advance18']['max_width_range'][1]>640 or e['hypothetical_missing_Hangul_advance18']['nominal_height_if_all_required_glyphs_exist']>(480 if e['role']=='instruction' else 200) for e in entries)),
        action_icon_evidence=dict(initial_context=4,controller_resolution='0xAF630 then0x136DB3 may retain active controller; later update can remap icons',
            bounded_configuration_selector_values=[0,1,2],upstream_domain_proven=False,actions=action_proofs,icon_records=icon_records,
            tables=[data('controller_icon_map',v,120) for v in [0x369150,0x3691c8]]),
        unresolved_prior13=unresolved,unresolved_count=13,
        instruction_anchors=[dict(va=hex(v),bytes_hex=h) for v,h in anchors.items()],
        data_evidence=[data('instruction_vtable',0x2ec3d8,20),data('game_mode_jump_table',0x140658,20),
                       data('levelselect_subtitle_getter',0x2e99a0+0x24,4),string(0x2eb4f0),string(0x2ed4a8)],
        constants=constants,bounded_disassembly=evidence,decoder=dict(name='capstone',version=capstone.__version__,mode='x86-32'),
        source_hashes=hashes,preservation=dict(existing_inputs_rehashed_unchanged=True,prior_reports_modified=False,
            source_game_fonts_prose_modified=False,iso_read_or_changed=False,ui_or_process_manipulation=False))
    for p,h in hashes.items():
        assert sha((ROOT/p).read_bytes()) == h, ('Input drift',p)
    return result


def encoded(result):
    summary = result['hypothetical_metric_scenario']
    supply = result['new54_supply_comparison']
    md = '# Miniseries instruction and lock consumers 001\n\n'
    md += 'File-only static evidence for27 instruction IDs and27 lock IDs. No source, font, prose, product or prior-report edits. No UI or process-state manipulation.\n\n'
    md += '## Critical limits before layout\n\n'
    md += ('The keyed INSTRUCTION route has no fixed copied-prose or SCROLLY row buffer. Four slots are text objects, not four rows. '
           'It does not automatically wrap or shrink. Overflow forces left alignment and right-edge opacity changes. '
           'The nominal640×480 rectangle is not a guarantee of visible or collision-free space.\n\n')
    md += f"Both actual SIMPLE supplies are incomplete for these54 records: expanded002 lacks{supply['expanded002']['missing_from_new54']['count']} unique characters; standalone biography001 lacks{supply['standalone_biography001']['missing_from_new54']['count']}. Exact incomplete row widths remain null. Neither candidate is integrated by this audit. ORNATE003 only covered the prior372 scope and does not answer this SIMPLE need.\n\n"
    md += '## Actual consumer route\n\n'+'\n\n'.join(f'{i+1}. {s}' for i,s in enumerate(result['findings']))+'\n\n'
    md += '## Capacity and conditional metric scenario\n\n'
    md += ('All27 instructions have6–10 explicit authored rows; longest draft195UTF-16 units. Source SIMPLE header height23 and line spacing1.2 give23+(rows−1)×27.6 nominal height, if every required glyph exists. Seventeen rows fit a480-high metric rectangle; this is a derived comparison, not a parser limit or a recommended/UI-safe maximum.\n\n')
    md += (f"A separate planning scenario assigns18 advance only to missing Hangul, matching existing candidate Hangul metrics, while retaining all actual supplied metrics and action-icon width alternatives. Under that explicit future assumption: widest instruction{summary['max_instruction_width']:g}, tallest{summary['max_instruction_height']:.3f}, widest lock{summary['max_lock_width']:.3f}; nominal overflow count{summary['conditional_nominal_overflow_count']}. No new glyph was created or substituted in an actual pass. The JSON contains each row, missing glyphs, actual nullable widths, icon alternatives and the isolated scenario.\n\n")
    md += ('Initial and pause use the same SIMPLE scale1.0 and spacing1.2. Locks use subtitle scale0.8/spacing1.0 and a640×200 rectangle. Source tokens retain their meaning and order, including internal blank lines. Action s may be23 or46 units; physical button assumptions are invalid. The nominal instruction rest center is(320,220.8), bounds[0,−19.2,640,460.8], before Wonk/shadow/animation/neighboring-screen considerations.\n\n')
    md += '## Evidence and preservation\n\n'
    md += f"The JSON binds all four exact draft/context/review packages,27 instruction table joins and27 lock pointer joins, {len(result['bounded_disassembly'])} gap-free bounded XBE disassemblies, byte anchors, templates, constants, vtables and icon maps. All{len(result['source_hashes'])} input hashes are rechecked at the end. The13 unresolved audit010 entries remain verbatim; no cumulative426 demand replaces audit010 here.\n\n"
    md += '## Remaining gates\n\n'+'\n'.join('- '+s for s in result['limits'])+'\n\n'
    md += ('## Reproduction\n\n'
           '`python -B workspace/scripts/analyze_instruction_text_consumer_001.py --check`\n\n'
           '`python -B tests/test_instruction_text_consumer_001.py`\n\n'
           'Default computes without writing. `--write` refuses either existing report. Tests require assertions enabled.\n')
    return (json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8'),md.encode('utf-8')


def main():
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    parser = argparse.ArgumentParser()
    g = parser.add_mutually_exclusive_group()
    g.add_argument('--write',action='store_true')
    g.add_argument('--check',action='store_true')
    args = parser.parse_args()
    if args.write and any((ROOT/p).exists() for p in [OUT,DOC]):
        raise FileExistsError('Preserve existing reports; use --check')
    result = build()
    outputs = encoded(result)
    if args.write:
        for p,raw in zip([OUT,DOC],outputs):
            with (ROOT/p).open('xb') as f:
                f.write(raw)
            assert (ROOT/p).read_bytes() == raw
    elif args.check:
        for p,raw in zip([OUT,DOC],outputs):
            assert (ROOT/p).read_bytes() == raw, p
    print(json.dumps(dict(records=54,unresolved_retained=13,source_hashes=len(result['source_hashes']),
                         outputs_sha256=[sha(x) for x in outputs],write=args.write,check=args.check)))


if __name__ == '__main__':
    main()
