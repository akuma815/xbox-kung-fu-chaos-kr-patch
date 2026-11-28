"""Fixed-revision, file-only SCROLLY biography consumer evidence. No game writes.

Outputs are create-only. --verify compares an existing report to fresh analysis.
This models the observed source grammar; it is not a permissive authoring parser.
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
XBE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
SOURCE_SHA = 'd69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f'
OUT = ROOT / 'work/analysis/character_bio_consumer_001.json'
DOC = ROOT / 'docs/character_bio_consumer_001.md'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]


RANGES = [
    ('fes_scrolly_dispatch', 0x14e25f, 0x14e340),
    ('scrolly_constructor', 0x152500, 0x152753),
    ('scrolly_attributes', 0x152880, 0x152a68),
    ('scrolly_initialize', 0x152840, 0x15287f),
    ('scrolly_update_and_row_render', 0x152a70, 0x152dd7),
    ('scrolly_draw', 0x152de0, 0x152e80),
    ('scrolly_line_parser', 0x152e80, 0x153000),
    ('copy_default_template', 0x153000, 0x15307f),
    ('load_textfile', 0x153080, 0x1530ee),
    ('brace_markup_parser', 0x138600, 0x1387ec),
    ('template_copy_source_ecx_dest_eax', 0x1360f0, 0x13614b),
    ('style_default_lookup', 0x137daf, 0x137dd2),
    ('scratch_style_allocation', 0x137e91, 0x137ecb),
    ('custom_template_text_factory', 0x1380e0, 0x13814e),
    ('text_constructor', 0x136af0, 0x136de7),
    ('text_prefix_parser', 0x136e50, 0x136eb8),
    ('set_text_rectangle', 0x1375e0, 0x137653),
    ('text_metrics', 0x137330, 0x1374d9),
    ('action_predicate', 0x1374e0, 0x137540),
    ('text_layout', 0x1376f0, 0x137ace),
    ('glyph_alpha_multiplier', 0x136470, 0x1364ec),
    ('draw_text', 0x136f60, 0x137023),
    ('glyph_constructor', 0x136150, 0x136237),
    ('glyph_utf16_geometry', 0x136240, 0x136326),
    ('glyph_binary_lookup_skip_fallback', 0x136330, 0x13638b),
    ('float_to_int_truncate', 0x17a630, 0x17a63d),
]


def model_rows(asset, abc):
    """Source-only translation of 152E80/138600, retaining physical provenance."""
    state = dict(font=2, scale=1.0, text_alpha=255, red=136, green=34, blue=51,
                 shadow_alpha=170, shadow_red=34, shadow_green=34, shadow_blue=34,
                 horizontal_justify=4, vertical_justify=1, wonk=False,
                 glyph_line_spacing=1.0, vertical_offset=0.0)
    slots = {}
    y = 0.0
    events = []
    rows = []
    markers = []
    for row in asset['rows']:
        body = row['source_text']
        token = None
        operations = []
        # Actual parser is called ONCE at the start of each physical line.
        # Current nine source files contain one complete initial block at most.
        if body.startswith('{'):
            end = body.index('}') + 1
            token = body[:end]
            inner = token[1:-1]
            cursor = 0
            while cursor < len(inner):
                c = inner[cursor]
                cursor += 1
                if c == ' ':
                    continue
                if c == 'h':
                    arg = inner[cursor]
                    cursor += 1
                    state['horizontal_justify'] = {'l': 3, 'c': 4, 'r': 5}[arg]
                    operations.append(dict(op=c, argument=arg, effect='set horizontal justification'))
                elif c == 'f':
                    arg = inner[cursor]
                    assert arg in '0123'
                    cursor += 1
                    state['font'] = ord(arg)-0x30
                    operations.append(dict(op=c, argument=arg, effect='set numeric font family'))
                elif c in 'srgbTt':
                    m = re.match(r'[0-9.]+', inner[cursor:])
                    assert m, (asset['name'], token)
                    arg = m[0]
                    assert len(arg) <= 15
                    cursor += len(arg)
                    value = float(arg)
                    if c == 's':
                        state['scale'] = f32(value)
                    elif c in 'rgb':
                        state[{'r': 'red', 'g': 'green', 'b': 'blue'}[c]] = int(f32(value*255.0))
                    elif c == 'T':
                        assert int(value) == value and 0 <= value < 8
                        slots[int(value)] = copy.deepcopy(state)
                    else:
                        assert int(value) == value and int(value) in slots
                        state = copy.deepcopy(slots[int(value)])
                    operations.append(dict(op=c, argument=arg,
                                           effect={'s': 'set scale', 'r': 'set red', 'g': 'set green',
                                                   'b': 'set blue', 'T': 'save current style to slot',
                                                   't': 'restore style from slot'}[c]))
                else:
                    raise AssertionError(('Unmodeled source opcode', c, token))
            body = body[end:]
            assert not body.startswith('{'), 'Source has adjacent prefix blocks'
            event = dict(source_row_id=row['id'], source_row_1based=row['order']+1,
                         offset=row['offset'], raw_hex=token.encode('utf-16le').hex(), token=token,
                         operations=operations, state_after=copy.deepcopy(state))
            events.append(event)
            if token.startswith('{t'):
                markers.append(dict(source_row_id=row['id'], source_row_1based=row['order']+1,
                                    token=token, first_payload=body))
        if token is not None and not body:
            # Only markup consumed, no prose: no stored display row or advance.
            continue
        assert '\0' not in body and '\r' not in body and '\n' not in body
        units = len(body.encode('utf-16le'))//2
        assert units < 80
        assert not any(x in body for x in ['\\', '<']), 'Separate renderer control review needed'
        assert state['font'] == 2
        missing = [ord(c) for c in body if ord(c) not in abc]
        assert not missing, missing
        width = sum(abc[ord(c)]['bearing'] + abc[ord(c)]['advance'] for c in body)*state['scale']
        advance = f32(20.0*state['scale']+4.0)
        rows.append(dict(source_row_id=row['id'], source_row_1based=row['order']+1,
                         source_offset=row['offset'], source_raw_hex=row['raw_hex'],
                         display_slot=len(rows), text=body, utf16_units=units,
                         stored_text_hex=(body+'\0').encode('utf-16le').hex(),
                         prefix_token=token, style=copy.deepcopy(state),
                         y_before=y, y_advance=advance, horizontal_metric_width=width,
                         right_edge_within_nominal_425=width <= 425.0,
                         storage_safe_under_79_units=True, blank_spacer=not body))
        y = f32(y+advance)
    assert len(rows) <= 512
    return dict(name=asset['name'], sha256=asset['sha256'], size=asset['size'],
                physical_rows=len(asset['rows']), runtime_display_slots=len(rows),
                nonempty_display_slots=sum(bool(r['text']) for r in rows),
                blank_spacer_slots=sum(not r['text'] for r in rows),
                consumed_markup_blocks=len(events), definition_slots=slots,
                total_nominal_vertical_extent=y, derived_max_scroll=y-480.0,
                max_stored_utf16_units=max(r['utf16_units'] for r in rows),
                max_source_metric_width=max(r['horizontal_metric_width'] for r in rows),
                runtime_verified=False, rows=rows, markup_events=events,
                styled_run_markers=markers,
                styled_run_warning='Markers are style transitions, not a claim of semantic sentence count. '
                                   'The game never joins these physical rows into a paragraph.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verify', action='store_true')
    args = ap.parse_args()
    protected = {}

    def read(rel):
        raw = (ROOT/rel).read_bytes()
        protected[rel] = sha(raw)
        return raw

    xbe = read('extracted/disc/default.xbe')
    assert sha(xbe) == XBE_SHA
    source_bytes = read('workspace/text/source/frontend_en_longtext_001.json')
    assert sha(source_bytes) == SOURCE_SHA
    source = json.loads(source_bytes)
    container = read('extracted/disc/front_end_en.group')
    assert sha(container) == source['container_sha256']
    style_raw = read('extracted/jam/global_en/fontstyle.txt')
    style = re.search(rb'CFontStyleTemplate STYLE_SCROLLYDEFAULT\s*\{[^}]+}', style_raw)[0]
    font_report_raw = read('work/analysis/font_asset_loading_001.json')
    font_report = json.loads(font_report_raw)
    abc_raw = read('extracted/jam/global_en/fe_font_simple.abc')
    count = struct.unpack_from('<I', abc_raw, 24)[0]
    abc = {}
    # 136330 searches indexes 1..count-1; record zero is the fallback.
    for i in range(1, count):
        bearing, quad_width, advance, code = struct.unpack_from('<hhhH', abc_raw, 28+i*24+16)
        abc[code] = dict(bearing=bearing, quad_width=quad_width, advance=advance)
    assert len(abc) == count-1 and len(abc_raw) == 28+24*count
    u = lambda o: struct.unpack_from('<I', xbe, o)[0]
    sections = [struct.unpack_from('<9I', xbe, u(0x120)-u(0x104)+i*56)
                for i in range(u(0x11c))]

    def off(va):
        s = next(s for s in sections if s[1] <= va < s[1]+s[4])
        return s[3]+va-s[1]

    def data(va, length):
        return xbe[off(va):off(va)+length]

    cs = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []
    for label, a, z in RANGES:
        raw = data(a, z-a)
        ins = list(cs.disasm(raw, a))
        assert sum(i.size for i in ins) == len(raw), (label, hex(a), hex(z))
        evidence.append(dict(id=label, va_start=hex(a), va_end_exclusive=hex(z),
                             file_offset=off(a), bytes_hex=raw.hex(),
                             instructions=[dict(va=hex(i.address), size=i.size,
                                                bytes_hex=bytes(i.bytes).hex(),
                                                mnemonic=i.mnemonic, operands=i.op_str) for i in ins]))
    tables = []
    for label, a, size in [('markup_primary_targets', 0x1387ec, 20),
                            ('markup_primary_selector', 0x138800, 39),
                            ('markup_numeric_targets', 0x138828, 48),
                            ('markup_numeric_selector', 0x138858, 39),
                            ('scrolly_vtable', 0x2eb080, 40),
                            ('font_texture_names', 0x3608c0, 16),
                            ('font_abc_names', 0x3608d0, 16)]:
        tables.append(dict(id=label, va=hex(a), file_offset=off(a), bytes_hex=data(a, size).hex()))
    dispatch = {}
    for c in range(0x54, 0x7b):
        j = data(0x138800+c-0x54, 1)[0]
        target = struct.unpack('<I', data(0x1387ec+4*j, 4))[0]
        if target == 0x1387d3:
            continue
        row = dict(dispatch_target=hex(target))
        if target == 0x138655:
            j = data(0x138858+c-0x54, 1)[0]
            row['numeric_effect_target'] = hex(struct.unpack('<I', data(0x138828+4*j, 4))[0])
        dispatch[chr(c)] = row
    floats = {hex(a): dict(raw_hex=data(a, 4).hex(), value=struct.unpack('<f', data(a, 4))[0])
              for a in [0x30a9c0, 0x30aa04, 0x30aa14, 0x30aa28, 0x30a988, 0x30aaa0, 0x30aa9c]}
    names = {}
    for key, table in [('font_simple_abc', 0x3608d8), ('font_simple_texture', 0x3608c8)]:
        va = struct.unpack('<I', data(table, 4))[0]
        name = xbe[off(va):].split(b'\0', 1)[0]
        names[key] = dict(pointer_va=hex(table), value_va=hex(va), raw_hex=(name+b'\0').hex(), name=name.decode())
    assert names['font_simple_abc']['name'] == 'fe_font_simple.abc'
    assert names['font_simple_texture']['name'] == 'fe_font_simple'
    assert struct.unpack('<I', data(0x2eb080+12, 4))[0] == 0x152880
    assets = []
    fes_refs = []
    for asset in source['assets']:
        if not asset['name'].startswith('specialcasttext'):
            continue
        raw = read('extracted/jam/front_end_en/'+asset['name'])
        assert sha(raw) == asset['sha256']
        assert container[asset['container_offset']:asset['container_offset']+asset['size']] == raw
        assert bytes.fromhex(asset['bom_hex'])+b''.join(bytes.fromhex(r['raw_hex']) for r in asset['rows']) == raw
        for ref in asset['references']:
            fes = read('extracted/jam/front_end_en/'+ref['member'])
            assert sha(fes) == ref['member_sha256']
            assert fes[ref['byte_offset']:ref['byte_offset']+len(bytes.fromhex(ref['raw_hex']))] == bytes.fromhex(ref['raw_hex'])
            scrolly = re.search(rb'<SCROLLY\b[\s\S]*?></SCROLLY>', fes)[0]
            props = dict((m[1].decode(), m[2].decode()) for m in re.finditer(rb'(\w+)\s*=\s*"?([^"\s>]+)', scrolly))
            assert props['textfile'] == asset['name']
            assert {k:props[k] for k in ['leftmargin','rightmargin','linespacing','scrollspeed','userinput']} == {
                'leftmargin':'80','rightmargin':'135','linespacing':'4','scrollspeed':'10','userinput':'1'}
            fes_refs.append(dict(member=ref['member'], sha256=sha(fes), textfile=asset['name'],
                                 textfile_attribute_offset=ref['byte_offset'],
                                 attribute_raw_hex=ref['raw_hex'], scrolly_raw_hex=scrolly.hex(),
                                 parsed_source_properties=props))
        assets.append(model_rows(asset, abc))
    assert len(assets) == 9
    shao = next(a for a in assets if a['name'] == 'specialcasttextang.inf')
    assert (shao['physical_rows'], shao['runtime_display_slots'], shao['nonempty_display_slots']) == (48, 45, 32)
    assert len(shao['styled_run_markers']) == 13
    assert shao['definition_slots'][1]['red'] == 127
    assert all(a['max_stored_utf16_units'] < 80 for a in assets)
    joins = [
        dict(from_='FES <SCROLLY>', to='SCROLLY object', evidence=['fes_scrolly_dispatch','scrolly_constructor'],
             detail='0x14E288 calls 0x152500 after 0x228B8-byte allocation; constructor writes vtable 0x2EB080.'),
        dict(from_='SCROLLY attribute tokens', to='textfile handler', evidence=['fes_scrolly_dispatch','scrolly_vtable','scrolly_attributes'],
             detail='0x14E31E calls object vtable +0x0C; table contains 0x152880. Handler compares textfile then calls 0x153080.'),
        dict(from_='textfile filename', to='copied UTF-16 payload', evidence=['load_textfile'],
             detail='0x15308A calls resource lookup 0x194A60. Uses resource +0x0C size / +0x10 pointer; copies even byte length, adds NUL, skips one word, calls 0x152E80.'),
        dict(from_='copied payload', to='one record per LF-delimited source row', evidence=['scrolly_line_parser','brace_markup_parser'],
             detail='Each iteration calls markup exactly once at row start, copies words except CR until LF/NUL, and emits one NUL-terminated row unless the row was markup-only.'),
        dict(from_='STYLE_SCROLLYDEFAULT', to='persistent parser style', evidence=['style_default_lookup','copy_default_template','scrolly_line_parser'],
             detail='0x137DB1 resolves name at 0x2EF4E8, 0x137DCC stores manager +0xEC; parser reads +0xEC and copies to stack style once before the row loop.'),
        dict(from_='Tn / tn', to='saved/restored style', evidence=['brace_markup_parser','template_copy_source_ecx_dest_eax','scratch_style_allocation'],
             detail='T path 0x138740 copies current ECX to slot EAX; t path 0x13875B copies slot ECX to current EAX. Manager +0x34 contains eight allocated template pointers.'),
        dict(from_='stored row and copied style', to='text glyph constructor', evidence=['scrolly_update_and_row_render','custom_template_text_factory','text_constructor'],
             detail='0x152BCB..0x152BCF passes controller 4, row+0xA0 style, and row string to 0x1380E0; it calls 0x136AF0 with copy-string and markup-control flag zero.'),
        dict(from_='f2', to='FONT_SIMPLE assets', evidence=['brace_markup_parser','text_constructor','font_abc_names','font_texture_names'],
             detail='f reads one code unit minus 0x30 into template +0x28; constructor copies to object +0x18 and indexes table +2. Names are fe_font_simple.abc and fe_font_simple.'),
        dict(from_='SCROLLY margins and row scale', to='rectangle and metrics', evidence=['scrolly_update_and_row_render','set_text_rectangle','text_metrics','text_layout'],
             detail='Rectangle X is leftmargin..640-rightmargin, Y is 0..20*row-scale. Shared text layout compares measured extents and suppresses/fades right-edge overflow; it does not word-wrap.'),
        dict(from_='SCROLLY row render object', to='draw submission', evidence=['scrolly_draw','draw_text'],
             detail='SCROLLY vtable +8 points to 0x152DE0. It loops 512 row pointers and invokes 0x136F60 at scale 1.0. No runtime execution is claimed.'),
    ]
    controls = [
        dict(syntax='{hl f2 s1.6 r0.0 g0.0 b0.0 T0} / source T1,T2 declarations',
             policy='preserve', basis='Stateful style definition, not a disposable layout comment. Preserve exact source block and definition order.'),
        dict(syntax='{t0}, {t1}, {t2}', policy='preserve',
             basis='Stateful restore with scope through subsequent rows until next change. Preserve source order and association with name/label/value runs.'),
        dict(syntax='physical CRLF and blank rows', policy='preserve',
             basis='Known hard layout, retained for this first-biography baseline. A future reviewed wrap plan may use movable-layout only within the same styled semantic run, with row/width/count and scroll checks; not automatically authorized here.'),
        dict(syntax='other markup, escapes, literal <prefix>, added braces, controls or surrogates', policy=None,
             basis='Outside adopted source grammar. Reject authoring until consumer-specific review; the game itself is not a validator.'),
    ]
    limits = [
        'Static file-only evidence is conditional on these original English resources being selected and resident. No UI, input, process, window, game or emulator observation was performed.',
        'No source asset, protected source JSON, translation, font, build or prior report was changed. This report does not make any text distribution eligible.',
        'The game stores physical rows, not paragraphs. Semantic prose may be reviewed as a grouped source run only while retaining each original row and explicit proposed target wrapping. No reflow was performed or authorized.',
        'The row parser has no checked per-row or row-count bounds in the bounded complete routine. Limit authored payload to 79 UTF-16 code units plus NUL and at most 512 emitted display rows. These are memory-safety bounds, not visual-fit guarantees.',
        'Only one brace block is recognized at the initial current pointer. It is not a generic inline rich-text parser. No NUL/EOF check inside markup scanning and no numeric-buffer, font-index or style-slot bounds check were found.',
        'Malformed-number, unknown-opcode, unsupported glyph, missing resource and allocation-failure behavior must not be treated as supported syntax. The source-only model intentionally rejects grammar beyond these nine original biographies.',
        'Text factory passes escape parsing enabled, so backslash actions/newline and the separate leading <0.n> scale syntax can be interpreted downstream. They do not occur in the inspected biography payloads and must not be introduced casually.',
        'Exact Korean wording, glyph coverage, glyph metrics, per-row target wrapping, visual readability, controller scrolling, end-of-text reachability and runtime appearance remain unverified.',
    ]
    result = dict(schema_version=1, audit_id='character_bio_consumer_001', runtime_verified=False,
                  source_xbe_sha256=sha(xbe), protected_longtext_sha256=sha(source_bytes),
                  scope='Nine original English specialcasttext INF assets; first-biography Shao Ting priority. Credits not covered.',
                  status='STATIC_CONSUMER_BOUNDARIES_RESOLVED_RUNTIME_AND_TARGET_LAYOUT_PENDING',
                  source_files=protected, independent_font_asset_report_sha256=sha(font_report_raw),
                  style_default_source_block=style.decode(), font_simple_abc_header_hex=abc_raw[:28].hex(),
                  font_simple_metric_height=struct.unpack_from('<I',abc_raw,4)[0],
                  source_named_assets=names, fes_references=fes_refs, source_biographies=assets,
                  parser_dispatch=dispatch, constant_evidence=floats, join_chain=joins,
                  authoring_control_contract=controls,
                  capacity=dict(allocated_display_records=512, record_stride=0x114,
                                first_text_object_offset=0x7c, first_template_offset=0x11c,
                                text_storage_bytes=160, safe_payload_utf16_units=79,
                                nominal_left=80, nominal_right=505, nominal_width=425,
                                row_advance='20 * persistent_style_scale + 4',
                                max_scroll='sum of emitted row advances - 480',
                                userinput=1, requested_scrollspeed=10,
                                title_scale=f32(1.6), label_and_body_scale=1.0),
                  evidence=evidence, data_tables=tables, limits=limits,
                  checks=dict(source_asset_byte_roundtrip=True, source_container_slices=True,
                              original_xbe_identity=True, bounded_instruction_coverage=True,
                              fes_property_joins=True, all_nine_source_grammars_modeled=True,
                              shao_48_physical_45_stored_32_nonempty=True,
                              title_definition_save_restore_distinguished=True,
                              no_game_asset_or_translation_writes=True))
    for rel, digest in protected.items():
        assert sha((ROOT/rel).read_bytes()) == digest, ('Input changed during audit', rel)
    raw = (json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
    summary = make_doc(result, shao)
    if args.verify:
        assert OUT.read_bytes() == raw, 'Report differs from fresh evidence'
        assert DOC.read_bytes() == summary, 'Document differs from fresh evidence'
    else:
        assert not OUT.exists() and not DOC.exists(), 'Refusing to overwrite existing report/document'
        for path, payload in [(OUT, raw), (DOC, summary)]:
            with path.open('xb') as f:
                f.write(payload)
            assert path.read_bytes() == payload
    print(json.dumps(dict(status='PASS', verify=args.verify, evidence_ranges=len(evidence),
                          assets=len(assets), shao_stored_rows=shao['runtime_display_slots'],
                          shao_max_units=shao['max_stored_utf16_units'],
                          shao_max_width=shao['max_source_metric_width'],
                          shao_max_scroll=shao['derived_max_scroll'],
                          report_sha256=sha(raw)), indent=2))


def make_doc(r, shao):
    lines = [
        '# Character biography consumer 001', '',
        '**Static consumer resolved for the original nine English biographies. Runtime and Korean target layout remain unverified.**', '',
        'File-only audit. No UI, input, windows, processes, emulator, rendering capture or game-asset writes. New evidence generator: `workspace/scripts/analyze_character_bio_consumer_001.py`; full bounded instruction bytes, addresses, data tables, source row maps and FES joins: `work/analysis/character_bio_consumer_001.json`.', '',
        '## Decision for the first biography', '',
        'Shao Ting is `specialcasttextang.inf`, referenced by `specialcasttextwu.fes`, not a same-basename FES. It has 48 physical rows: 3 style declarations plus 45 stored display rows (32 nonempty, 13 blank spacers). There are 13 source style-run markers: name, six labels and six values. These are not 32 independent translation sentences. The game does not join their source lines into logical prose.', '',
        'For translator context, read contiguous body rows as their full source passage while retaining the original row mapping. Do not feed a concatenated paragraph into the game: the parser has no soft-wrap step. A translated semantic passage needs an explicitly reviewed row layout, source style association, blank-space policy, glyph/width checks and a later runtime check. No translation or reflow was performed here.', '',
        '## Actual call and data chain', '',
    ]
    lines += [f"- {j['from_']} → {j['to']}: {j['detail']}" for j in r['join_chain']]
    lines += [
        '', '## Brace controls and exact boundaries', '',
        '- Parser `0x138600` recognizes a block only when the current first UTF-16 word is `{`. It scans through the first `}` and returns immediately after it. It is called once per source row. Spaces before `{` prevent control recognition; a second adjacent block is copied as body text rather than recursively interpreted.',
        '- `h` consumes exactly one following UTF-16 unit: `l` sets horizontal justification 3 (left), `c` 4 (center), `r` 5 (right). `f` consumes exactly one following unit, subtracts `0x30`, and writes the numeric font family. Source `f2` selects SIMPLE.',
        '- `s`, `r`, `g`, `b`, `T` and `t` consume the following maximal sequence of ASCII digits and periods, then convert the copied ASCII number. This is not a general signed/exponent grammar. The local numeric buffer is 16 bytes with no checked bound; do not author arbitrary long or malformed numbers.',
        '- `s` writes scale. `r/g/b` multiply by 255 and truncate through `0x17A630` (`cvttss2si`), so source red 0.5 becomes 127. Existing text alpha, shadow, vertical alignment and other style state are inherited from STYLE_SCROLLYDEFAULT.',
        '- Uppercase `Tn` SAVES current style into scratch slot n. Lowercase `tn` RESTORES slot n into current style. They are not interchangeable. Eight scratch template pointers are allocated at manager `+0x34`. Source uses only 0, 1 and 2, defined before use.',
        '- The current style is initialized once, then persists across rows. A style block by itself does not allocate a displayed row. A plain blank CRLF row does allocate a row and advances its current style spacing. Definition lines and blank rows therefore have different behavior.',
        '- Additional dispatcher cases (`a`, `v`, `w/x/y/z`) are recorded in the machine-readable table but are outside the adopted biography source grammar. Unknown or malformed controls are not supported authoring syntax.', '',
        '## CRLF, row storage and hard limits', '',
        '- Loader `0x153080` copies the resource using its byte length rounded down to an even length, appends a UTF-16 NUL and skips the first word. It assumes rather than validates the BOM. Keep the source BOM and well-formed even length.',
        '- `0x152F3C..0x152FA4` copies until LF or NUL and discards CR. Other spaces, trailing spaces and quotes are copied. There is no INF key/value parser or quote/unescape layer in this path.',
        '- The object contains 512 display records at stride `0x114`. The first text buffer starts at object `+0x7C`; the following embedded template starts at `+0x11C`. This leaves 160 bytes, or 80 UTF-16 units including the terminator. Safe authoring bound: 79 payload units plus NUL per emitted row, at most 512 rows including blanks. The parser itself has no checked bound on either loop.',
        '- The 79-unit storage bound does not establish width or Hangul fit. The downstream glyph consumer reads 16-bit units, not Unicode scalar or grapheme clusters. No surrogate/combining support is claimed.', '',
        '## Font, row layout and scroll', '',
        '- Every original biography definition uses `f2`. Direct table reads bind this to `fe_font_simple.abc` and texture key `fe_font_simple`. The previously audited asset report is hash-linked. Original English SIMPLE metric height is 23; the existing SYSTEM-font candidate is not a substitute.',
        '- All nine FES SCROLLY blocks specify leftmargin=80, rightmargin=135, linespacing=4, scrollspeed=10 and userinput=1. Attributes are applied as read, and textfile calls the loader immediately. The source places textfile last; preserve that order because margins/spacing affect parsing and rendering.',
        '- Base row height is 20. Title style 0 uses scale 1.6, left alignment and black text. Label style 1 uses scale 1.0 and RGB (127,0,0). Body style 2 uses scale 1.0 and black text. Both inherit alpha 255 and shadow alpha/RGB 170/(34,34,34).',
        '- Each stored row advances `20 × scale + 4`. Thus ordinary body/blank rows advance 24; title rows advance about 36. The nominal renderer rectangle is X=80..505 (425 wide), Y=0..20×scale. Glyph height and vertical advance are separate quantities.',
        '- `0x1376F0` measures and positions glyphs but does not wrap words or shrink to fit. On overflow it uses left alignment and right-edge alpha suppression/fading (`0x137A2A..0x137A98`, multiplier `0x136470`). Long rows can lose visible content. Exact source-width metrics are retained per row; they are not Korean-layout or runtime proof.',
        '- SCROLLY update uses row-y minus scroll position, creates text objects only in the inspected 0..480 vertical interval, and releases them outside it. Blank slots influence y/scroll range despite not creating glyph objects.',
        '- User-input scrolling updates the position from available controller directions/analog input and scrollspeed, then clamps it to the computed min/max. The min initializes to 0; max is total row advance minus 480. The FES attributes named scrollposmin/max are accepted but are no-ops in the inspected handler. Do not rely on those attributes to repair capacity.',
        f"- Shao Ting source model: maximum payload {shao['max_stored_utf16_units']} UTF-16 units, maximum summed horizontal metric {shao['max_source_metric_width']:.2f} versus 425, total nominal extent {shao['total_nominal_vertical_extent']:.2f}, derived max scroll {shao['derived_max_scroll']:.2f}. These are static calculations from original source assets.", '',
        '## Adopted narrow control policy', '',
    ]
    lines += [f"- {c['syntax']}: `{c['policy']}`. {c['basis']}" for c in r['authoring_control_contract']]
    lines += ['', '## Remaining gates and limits', ''] + ['- '+x for x in r['limits']]
    lines += ['', '## Verification', '',
              f"{len(r['evidence'])} bounded instruction ranges decode in full; dispatch data tables are stored as data, not misrepresented as code. All nine original INF buffers match both protected row bytes and their exact group slices. Every FES textfile property is hash/offset verified. Source hashes are rechecked after analysis. Output writes are create-only and verified by readback.", '',
              'Reproduce without altering existing output: `python -B workspace/scripts/analyze_character_bio_consumer_001.py --verify`.', '',
              'Original XBE SHA-256: '+XBE_SHA, '',
              'Protected long-text JSON SHA-256: '+SOURCE_SHA, '']
    return '\n'.join(lines).encode('utf-8')


if __name__ == '__main__':
    main()
