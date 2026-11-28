"""Pinned all-nine biography font demand and conditional row proposals, file-only.

No font, INF, container or image is emitted. All prose is copied, not rewritten.
Only create-only JSON/Markdown outputs are allowed; --verify is read-only.
"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import math
import struct
import sys

import capstone
import fontTools
import PIL
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/analysis/biography_font_layout_plan_005.json'
DOC = ROOT / 'docs/biography_font_layout_plan_005.md'
FONT = ROOT.parents[1] / 'Font/Galmuri11.ttf'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
PINS = {'work/analysis/character_bio_consumer_001.json': 'e56de2b9b97dfdd445ebfde8ba6be418586d64843977a7d2ab780d717eea7a2c',
 'docs/character_bio_consumer_001.md': '21094c7a2cbd8fd2782e57cdaf6ff8ca6cd12d028720068c5b04585ad27e8d75',
 'work/font_expanded_candidates_002/verification.json': 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79',
 'work/font_expanded_candidates_002/simple/fe_font_simple.abc': 'c6ad5b5450f1b49aba73ec159a6abec37ba672dd16cac69382f16deda97af590',
 'work/font_expanded_candidates_002/simple/glyph_map.json': 'd3b0ea1f31b113db03d97a6f63347048235894ebb81759a2bea0d50a6c5a7609',
 'work/font_expanded_candidates_002/simple/atlas.bc3': '78161c41efc79c07968fbc714904151c3c6ea73a02c4f052eb0974e3d1cb0499',
 'workspace/scripts/build_expanded_font_candidates_002.py': 'bbe822793f704386ae928cffe01eeeaed6ef84a8ce290a889c1b05fb10e9cae3',
 'workspace/scripts/build_ui_font_candidate.py': '2243c8e9ab3e990c64ec4bbd074ec03537d761c385cceeda8e33fafd1cc6222b',
 'work/analysis/character_bio_context_001.json': 'a3904392a1a7c75bbdff4062e20a48e21538ecbd328edbc94a6fa4add58e6667',
 'work/analysis/character_bio_context_002.json': '645c035605f17126ba6ae0b4b4fffae8f1638724db33b84b94c353d6d267f06f',
 'work/analysis/biography_font_layout_plan_001.json': 'd64d208f6040d001c30face1095133beceb22df81f9da2102316f1e5e1bb89d5',
 'work/analysis/biography_font_layout_plan_002.json': '23d61f6703b3d0ca3c9c6d39c7738887d79af5112a13a64a4cd38d682ad336b2',
 'docs/biography_font_layout_plan_003.md': 'b0175888979f415cce4949781f5f592ffc830fb978fd944e56a91f56520d74ad',
 'workspace/scripts/plan_biography_font_layout_001.py': '4848ce2449f2627462d2b0c48b04ea10388d5766322ead75a6b2944bae127cdd',
 'workspace/scripts/plan_biography_font_layout_002.py': '0a16aa9ab131f082833aa22eed65cf41234606606ba2e10fa4f1f69a44106e8c',
 'workspace/scripts/report_biography_font_layout_003.py': '4ca7c733d9c52956a3b699e87b9a08f76b5262f63d3e2a5389db44bca1c14f63',
 'docs/biography_font_layout_plan_001.md': 'cc38f43dba64c146415c3591426bb7399dcf9d47e339c5249b51fb255fb9d1e9',
 'docs/biography_font_layout_plan_002.md': 'e5e395652f24d92238879179982db28c327e8c09cd1cf8e2b971359baf5b0a57',
 'tests/verify_biography_font_layout_plans_001.py': 'e8090d83f8ba17da02b12f6e52a568a9712e292aabaf6d7e56f1e29dd1a223bd',
 'workspace/text/translation/bio_shao_draft_002.json': 'f8689cd5d9f81ee95789a842c285c03ec67ea58993f6c59a28a35cb065913b9a',
 'workspace/text/translation/bio_candi_draft_002.json': 'd3f9150043139fd919aa5b09de4353643b2b5306767d38f0dc9d3c8dab297ae3',
 'workspace/text/translation/bio_luc_draft_001.json': '456344b35bfe44c3b31e3d6dadcd6f2259bca0e4c29121360626a8773bca5d2c',
 'workspace/text/translation/bio_cap_draft_001.json': 'd8c37260f8e3c530b51773474fe25a368458c8151230ec729cb1421d1f15bd8a',
 'workspace/text/translation/bio_lam_draft_001.json': '2f009b595d65afa7ca77f0d021f070d4f8dc1c5219fc54d39680435e28fd7a8b',
 'workspace/text/translation/bio_nin_draft_001.json': 'c96e55b1b9cb5b81d9f9146b7ee6f0fef5e3dca46dc877934b06ef9e6a7de2d5',
 'workspace/text/translation/bio_cho_draft_001.json': 'd25dc45432cfda073e717f8024b40503ab1e9551878de2f55b364c56fa95270d',
 'workspace/text/translation/bio_chi_draft_001.json': '8f555e7acaf87568104c0abadf50178c24f7e9cd3e483aa686c57bd72425ede3',
 'workspace/text/translation/bio_xui_draft_001.json': '2d0d4dcfee47a463f9b3db0f1f6b3600531160ce109e7b8a9099dcc368dc2876',
 'workspace/text/translation/bio_cap_draft_002.json': 'd567b0eefc94d578ec0f12262a99777c083ce2c819fc1e6668f5978c26b5d9d5',
 'workspace/text/translation/bio_chi_draft_002.json': 'db38f16ecef1f017bf883e171252e94ad8a0920634afca50118c83b73cafbd7b',
 'work/analysis/biography_font_layout_plan_004.json': '41620793e1200ecbfd0ca1282db2b32951ecdc428cb267d36aca86e5f6509f7c',
 'docs/biography_font_layout_plan_004.md': 'b5bf24ba82d558302d66cf7c6fe5a2ab9c7962f15a0feeced429ec90de17dea9',
 'workspace/scripts/plan_biography_font_layout_004.py': 'a517a965edba1371af40456d9d63534debd5ead1cd88a34acf42ffeb4efc9730',
 'tests/verify_biography_font_layout_plan_004.py': 'b76d5e340bbf066e229b0967e77112d1d22383fa8d2660b2bf3eab13ed421a81'}
DRAFT_PATHS = {'shao': 'workspace/text/translation/bio_shao_draft_002.json',
 'candi': 'workspace/text/translation/bio_candi_draft_002.json',
 'luc': 'workspace/text/translation/bio_luc_draft_001.json',
 'cap': 'workspace/text/translation/bio_cap_draft_002.json',
 'lam': 'workspace/text/translation/bio_lam_draft_001.json',
 'nin': 'workspace/text/translation/bio_nin_draft_001.json',
 'cho': 'workspace/text/translation/bio_cho_draft_001.json',
 'chi': 'workspace/text/translation/bio_chi_draft_002.json',
 'xui': 'workspace/text/translation/bio_xui_draft_001.json'}
PREFIX = 'work/font_expanded_candidates_002/simple/'


def require(test, message):
    if not test:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def js(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf8')


def repertoire(codes):
    codes = sorted(set(codes))
    return dict(count=len(codes), hangul_count=sum(0xac00 <= c <= 0xd7a3 for c in codes),
                characters=''.join(map(chr, codes)), codepoints=[f'U+{c:04X}' for c in codes])


def glyph_records(data):
    count = struct.unpack_from('<I', data, 24)[0]
    require(len(data) == 28 + count * 24, 'ABC length/count mismatch')
    rows = []
    for i in range(count):
        u0, v0, u1, v1, bearing, quad, advance, code = struct.unpack_from('<4f3hH', data, 28 + 24*i)
        rows.append(dict(record_index=i, codepoint=code, bearing=bearing,
                         quad_width=quad, advance=advance, uv=[u0, v0, u1, v1]))
    require([r['codepoint'] for r in rows[1:]] == sorted(set(r['codepoint'] for r in rows[1:])), 'ABC ordering')
    return rows


def measure(text, scale, metrics):
    """Exact stored metric fields and binary32 pen stores; missing never falls back."""
    require(all(ord(c) in metrics for c in text), 'Unestablished target metric')
    require(all(32 <= ord(c) <= 0xffff and not 0xd800 <= ord(c) <= 0xdfff for c in text), 'Unsupported UTF16')
    require(not any(c in text for c in '{}\\<>\r\n\t'), 'Unreviewed control syntax')
    pen = 80.0
    left = 80.0
    right = 80.0
    quad_right = 80.0
    fades = []
    exact_sum = 0
    for i, c in enumerate(text):
        m = metrics[ord(c)]
        exact_sum += m['bearing'] + m['advance']
        pen = f32(pen + m['bearing'] * scale)
        left = min(left, pen)
        qr = pen + f32(m['quad_width'] * scale)
        quad_right = max(quad_right, qr)
        right = max(right, f32(pen + 1.5) + f32(m['quad_width'] * scale))
        alpha = 0.0 if pen > 505.0 else 1.0
        pen = f32(pen + m['advance'] * scale)
        if pen > 505.0:
            alpha *= f32(0.4)
        if alpha != 1.0:
            fades.append(dict(character_index=i, codepoint=f'U+{ord(c):04X}', multiplier=alpha))
    return dict(utf16_units=len(text.encode('utf-16le'))//2,
                measured_width=f32(exact_sum*scale), final_pen_from_left=pen-80.0,
                quad_left_from_left=left-80.0, quad_right_from_left=quad_right-80.0,
                shadow_quad_right_from_left=right-80.0, right_clearance=505.0-right,
                horizontal_fade_events=fades, horizontal_fit=not fades and left >= 80.0 and right <= 505.0,
                vertical_metric_height=f32(23.0*scale), row_rectangle_height=f32(20.0*scale),
                overflow_flag_due_to_height=True,
                measured_text_size=[f32(exact_sum*scale),f32(23*scale)],
                nominal_row_rectangle=[425,f32(20*scale)],
                main_quad_y_local=[f32((f32(20*scale)-f32(23*scale))/2),f32((f32(20*scale)-f32(23*scale))/2)+f32(23*scale)],
                shadow_quad_y_local=[f32((f32(20*scale)-f32(23*scale))/2+1.5),f32((f32(20*scale)-f32(23*scale))/2+1.5)+f32(23*scale)],
                vertical_rectangle_fit=False,actual_screen_ink_bounds_established=False)


def wrap_proposal(text, scale, metrics):
    """Greedy existing-space boundaries; keep every space in its exact text slice."""
    rows = []
    start = 0
    while start < len(text):
        best = None
        for end in range(start+1, len(text)+1):
            if end != len(text) and text[end-1] != ' ':
                continue
            piece = text[start:end]
            m = measure(piece, scale, metrics)
            if m['utf16_units'] <= 79 and m['horizontal_fit'] and m['measured_width'] <= 425:
                best = (end, piece, m)
        require(best is not None, 'No existing-space boundary fits; do not split or rewrite prose automatically')
        end, piece, m = best
        rows.append(dict(text=piece, prose_span_utf16=[start, end], metrics=m))
        start = end
    require(''.join(r['text'] for r in rows) == text, 'Prose reversible join failed')
    require(all(r['text'].strip() for r in rows), 'Accidental blank target row')
    return rows


def analyze():
    inputs = {}

    def checked(rel, expected=None):
        raw = (ROOT/rel).read_bytes()
        expected = expected or PINS[rel]
        require(sha(raw) == expected, 'Input baseline drift: '+rel)
        inputs[rel] = expected
        return raw

    for path in PINS:
        checked(path)
    consumer = json.loads(checked('work/analysis/character_bio_consumer_001.json'))
    for path, digest in consumer['source_files'].items():
        checked(path, digest)
    xbe = checked('extracted/disc/default.xbe', consumer['source_xbe_sha256'])
    font_report = json.loads(checked('work/font_expanded_candidates_002/verification.json'))
    abc = checked(PREFIX+'fe_font_simple.abc')
    records = glyph_records(abc)
    current = {r['codepoint']: r for r in records[1:]}
    require(len(records) == 486, 'font002 SIMPLE record baseline')
    require(struct.unpack_from('<3I', abc, 4) == (23, 512, 1024), 'SIMPLE profile drift')
    drafts = {}
    demand = set()
    demand_by_bio = {}
    for name,path in DRAFT_PATHS.items():
        draft = json.loads(checked(path))
        expected_units = 15 if name == 'chi' else 13
        require(len(draft['entries']) == expected_units and draft['logical_units'] == expected_units, 'Draft logical scope')
        context = json.loads(checked(draft['source_context'], draft['source_context_sha256']))
        groups = [context['logical_units']]+[p['logical_units'] for p in context.get('additional_profiles',[])] if 'logical_units' in context else [p['logical_units'] for p in context['profiles']]
        context_units = {u['context_unit_id']:u for group in groups for u in group}
        for entry in draft['entries']:
            unit = context_units[entry['context_unit_id']]
            require(entry['original_row_ids'] == unit['original_row_ids'] and entry['source_raw_sha256'] == unit['raw_sha256'], 'Context unit provenance drift')
        require(not draft['selected_for_build'] and not draft['distribution_eligible'] and not draft['human_approval'], 'Draft approval drift')
        require(all(e['target_physical_rows'] is None for e in draft['entries']), 'Draft already has layout')
        codes = {ord(c) for e in draft['entries'] for c in e['draft_prose']}
        drafts[name] = draft
        demand_by_bio[name] = codes
        demand |= codes
    missing = demand - current.keys()
    require(len(drafts) == 9 and sum(len(d['entries']) for d in drafts.values()) == 119, 'Nine-profile scope')
    require(len(demand) == 485 and len(missing) == 267 and all(0xac00 <= c <= 0xd7a3 for c in missing), 'Pinned demand drift')
    fontbytes = FONT.read_bytes()
    require(sha(fontbytes) == FONT_SHA, 'Galmuri input drift')
    deps = dict(python=sys.version.split()[0], pillow=PIL.__version__, freetype=features.version('freetype2'), fonttools=fontTools.__version__)
    require(deps == font_report['dependencies'], 'Rasterization dependency drift')
    for path, digest in font_report['dependency_hashes'].items():
        require(sha(Path(path).read_bytes()) == digest, 'Dependency binary drift: '+path)
    with TTFont(io.BytesIO(fontbytes)) as tt:
        cmap = tt.getBestCmap()
        require(all(c in cmap and cmap[c] != '.notdef' for c in missing), 'Missing Galmuri CMAP: no layout permitted')
        version = sorted({n.toUnicode() for n in tt['name'].names if n.nameID == 5})
    rasterizer = ImageFont.truetype(io.BytesIO(fontbytes), 16)
    glyphmap = {g['codepoint']:g for g in json.loads(checked(PREFIX+'glyph_map.json'))}
    atlas = Image.frombytes('RGBA', (512, 1024), checked(PREFIX+'atlas.bc3'), 'bcn', 3)
    glyph_evidence = []
    potential = {c:dict(m) for c,m in current.items()}
    for c in sorted(demand):
        entry = dict(codepoint=f'U+{c:04X}', character=chr(c), present_in_font002=c in current)
        if c not in current or c in glyphmap:
            require(c in cmap and cmap[c] != '.notdef', 'CMAP absent: '+entry['codepoint'])
            image = Image.new('RGBA', (60,84), (255,255,255,0))
            ImageDraw.Draw(image).text((22,33), chr(c), font=rasterizer, fill=(255,255,255,255))
            full = image.getchannel('A').getbbox()
            require(full is not None, 'Empty glyph')
            box = [v-(20 if i%2 == 0 else 28) for i,v in enumerate(full)]
            require(0 < box[0] < box[2] < 20 and 0 < box[1] < box[3] < 25, 'Clipped glyph')
            tile = image.crop((20,28,40,56))
            entry.update(cmap_glyph=cmap[c], raster_ink_bbox=box,
                         alpha_tile_sha256=sha(tile.getchannel('A').tobytes()),
                         source_font_checked=True, fallback_used=False)
            if c in current:
                g = glyphmap[c]
                require(box == g['ink_bbox'], 'Existing glyph raster box differs')
                x,y,w,h = g['sample']
                require(list(atlas.crop((x,y,x+w,y+h)).getchannel('A').getbbox()) == box, 'Existing BC3 ink bound differs')
                require((current[c]['bearing'],current[c]['quad_width'],current[c]['advance']) == (0,18,18), 'Existing generated metric drift')
            else:
                potential[c] = dict(bearing=0, quad_width=18, advance=18)
        entry['metrics'] = {key: potential[c][key] for key in ('bearing','quad_width','advance')}
        entry['metric_status'] = 'serialized_font002' if c in current else 'conditional_exact_existing_Galmuri_profile_not_built'
        glyph_evidence.append(entry)

    # Verify bounded source bytes independently, then add the unreported shadow routine.
    base = struct.unpack_from('<I', xbe, 0x104)[0]
    count, section_va = struct.unpack_from('<II', xbe, 0x11c)
    sections = [struct.unpack_from('<9I', xbe, section_va-base+56*i) for i in range(count)]

    def offset(va, length=1):
        for s in sections:
            if s[1] <= va and va+length <= s[1]+s[4]:
                return s[3]+va-s[1]
        raise ValueError('Unmapped source range')

    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []
    for e in consumer['evidence']:
        start,end = int(e['va_start'],16),int(e['va_end_exclusive'],16)
        raw = xbe[offset(start,end-start):offset(start,end-start)+end-start]
        require(raw.hex() == e['bytes_hex'], 'Consumer bytes drift: '+e['id'])
        decoded = list(md.disasm(raw,start))
        require(sum(i.size for i in decoded) == len(raw), 'Incomplete instruction decode')
        if e['id'] in ('text_metrics','text_layout','glyph_alpha_multiplier','glyph_utf16_geometry','scrolly_line_parser','scrolly_constructor'):
            evidence.append(dict(id=e['id'],va_start=e['va_start'],va_end_exclusive=e['va_end_exclusive'],bytes_sha256=sha(raw),source_evidence_file='work/analysis/character_bio_consumer_001.json'))
    start,end = 0x136400,0x13646a
    raw = xbe[offset(start,end-start):offset(start,end-start)+end-start]
    decoded = list(md.disasm(raw,start))
    require(sum(i.size for i in decoded) == len(raw) and decoded[-1].mnemonic == 'ret', 'Shadow routine bounds')
    evidence.append(dict(id='glyph_position_and_shadow_001',va_start=hex(start),va_end_exclusive=hex(end),file_offset=offset(start),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in decoded]))
    shadow_bytes = xbe[offset(0x30aa3c,4):offset(0x30aa3c,4)+4]
    require(struct.unpack('<f',shadow_bytes)[0] == 1.5, 'Shadow constant drift')
    require((0x11c-0x7c)//2-1 == 79 and (0x2287c-0x7c)//0x114 == 512, 'Independent row capacity arithmetic')

    biographies = []
    for name,draft in drafts.items():
        source = next(b for b in consumer['source_biographies'] if b['name'] == draft['source_asset'])
        source_rows = {r['source_row_id']:r for r in source['rows']}
        owner = {}
        entries = []
        proposed = []
        firsts = {}
        for e in draft['entries']:
            original = [source_rows[key] for key in e['original_row_ids']]
            require(all(not r['blank_spacer'] for r in original), 'Blank included in prose unit')
            require(sha(b''.join(bytes.fromhex(r['source_raw_hex']) for r in original)) == e['source_raw_sha256'], 'Original row provenance changed')
            require(all(r['style'] == original[0]['style'] for r in original), 'Unit crosses style state')
            require([r['display_slot'] for r in original] == list(range(original[0]['display_slot'],original[-1]['display_slot']+1)), 'Non-contiguous unit')
            require(original[0]['prefix_token'] is not None and all(r['prefix_token'] is None for r in original[1:]), 'Style transition changed')
            for r in original:
                require(r['source_row_id'] not in owner, 'Duplicated original mapping')
                owner[r['source_row_id']] = e['wording_id']
            text = e['draft_prose']
            scale = original[0]['style']['scale']
            missing_here = set(map(ord,text))-current.keys()
            splits = wrap_proposal(text,scale,potential)
            for i,r in enumerate(splits):
                r.update(proposal_row_id=f"{e['wording_id']}:row-{i+1:02d}",wording_id=e['wording_id'],
                         original_row_ids=e['original_row_ids'],source_mapping_kind='whole_semantic_run_not_word_alignment',
                         prefix_token=original[0]['prefix_token'] if i == 0 else None,style=original[0]['style'],
                         blank_spacer=False,conditional_on_missing_font_metrics=True)
            firsts[e['original_row_ids'][0]] = splits
            entries.append(dict(wording_id=e['wording_id'],draft_prose=text,
                                prose_sha256=sha(text.encode('utf8')),original_row_ids=e['original_row_ids'],
                                repertoire=repertoire(map(ord,text)),missing_from_font002=repertoire(missing_here),
                                current_font_complete_metrics=measure(text,scale,current) if not missing_here else None,
                                current_metric_status='COMPLETE' if not missing_here else 'BLOCKED_MISSING_GLYPHS_NO_FALLBACK',
                                potential_unwrapped_metrics=measure(text,scale,potential),
                                proposed_row_ids=[r['proposal_row_id'] for r in splits],
                                reversible_join='Concatenate row text in order with the empty separator; no space is removed, inserted or normalized.'))
        require(set(owner) == {r['source_row_id'] for r in source['rows'] if not r['blank_spacer']}, 'Incomplete source ownership')
        for r in source['rows']:
            if r['blank_spacer']:
                proposed.append(dict(proposal_row_id=name+':blank:'+r['source_row_id'].split('@')[1],
                                     original_row_ids=[r['source_row_id']],source_raw_hex=r['source_raw_hex'],text='',
                                     prefix_token=r['prefix_token'],style=r['style'],blank_spacer=True))
            elif r['source_row_id'] in firsts:
                proposed.extend(firsts[r['source_row_id']])
        y = 0.0
        for i,r in enumerate(proposed):
            r['display_slot'] = i
            r['y_before'] = y
            r['y_advance'] = f32(20*r['style']['scale']+4)
            y = f32(y+20*r['style']['scale']+4)
            r['y_after'] = y
        require(len(proposed) <= 512, 'Proposed slot overflow')
        require(sum(r['blank_spacer'] for r in proposed) == source['blank_spacer_slots'], 'Blank structure changed')
        require([(r['original_row_ids'][0],r['style']) for r in proposed if r['blank_spacer']] == [(r['source_row_id'],r['style']) for r in source['rows'] if r['blank_spacer']], 'Blank order/style changed')
        require([(r['prefix_token'],r['style']) for r in proposed if r['prefix_token']] == [(r['prefix_token'],r['style']) for r in source['rows'] if r['prefix_token']], 'Style transition order drift')
        nonblank = [r for r in proposed if not r['blank_spacer']]
        for e in entries:
            joined = ''.join(r['text'] for r in nonblank if r['wording_id'] == e['wording_id'])
            require(joined == e['draft_prose'], 'Final reversible join failed')
        biographies.append(dict(name=name,draft_id=draft['draft_id'],draft_path=DRAFT_PATHS[name],
                                source_asset=draft['source_asset'],source_physical_rows=source['physical_rows'],
                                source_display_rows=source['runtime_display_slots'],source_nonempty_rows=source['nonempty_display_slots'],
                                source_declarations=source['markup_events'][:3],
                                repertoire=repertoire(demand_by_bio[name]),missing_from_font002=repertoire(demand_by_bio[name]-current.keys()),
                                logical_prose_units=len(entries),entries=entries,proposed_rows=proposed,
                                proposal_summary=dict(display_rows_including_blanks=len(proposed),nonempty_rows=len(nonblank),blank_rows=source['blank_spacer_slots'],
                                    physical_rows_with_three_declarations=len(proposed)+3,total_nominal_vertical_extent=y,derived_max_scroll=y-480,
                                    max_payload_utf16_units=max(r['metrics']['utf16_units'] for r in nonblank),
                                    max_measured_width=max(r['metrics']['measured_width'] for r in nonblank),
                                    max_shadow_quad_right_from_left=max(r['metrics']['shadow_quad_right_from_left'] for r in nonblank),
                                    min_horizontal_clearance=min(r['metrics']['right_clearance'] for r in nonblank),
                                    horizontal_fade_events=sum(len(r['metrics']['horizontal_fade_events']) for r in nonblank))))

    additions_in_font002 = len(current)-224
    capacity = (512//20)*((1024-256)//28)
    require(additions_in_font002 == 261 and capacity == 675, 'Independent atlas arithmetic')
    potential_additions = additions_in_font002+len(missing)
    limits = ['This is a conditional engineering proposal for nine exact pinned draft files, not an adopted layout or reinsertion input.', 'Current serialized font002 SIMPLE lacks 267 required Hangul. Missing characters never use fallback metrics or record zero.', 'Potential missing-glyph metrics are exact under the pinned existing Galmuri11 transform, but no expanded font/texture was built.', 'All nine profiles are covered: chi has 15 prose units; each of the other eight, including shao, has 13. Total 119.', 'Source blank counts are chi=15, xui=14, others=13, total120. They remain in their original order, style and section positions.', 'Raster boxes are source/diagnostic sample bounds, not pixel-exact GPU filtering or actual runtime screen-ink bounds.', 'No UI, emulator, window, input, process inspection/control, font candidate, game INF, JAM, ISO or source reflow was performed.', 'Wording, semantic, presentation, build-input eligibility and runtime decisions remain separate; no approval is granted.', 'This demand concerns nine biographies plus preserved font002 supply only. The separately handled primary244/audit008 corpus is neither read nor merged here. No global primary-string denominator or approval count is changed.', 'Any later independent-review change to a draft, font source/transform, source control, consumer or geometry requires affected demand and layout to be recomputed in a new version. Current input drift stops the script.', 'Full quad/shadow vertical extents exceed the nominal row rectangle. Ink overlap, filtering, scrolling and final-row reachability need future runtime/presentation evidence.', 'Existing atlas capacity is an arithmetic design budget, not a proven target maximum texture height, loading or residency limit.']
    result = dict(schema_version=1,plan_id='biography_font_layout_plan_005',status='CONDITIONAL_NINE_PROFILE_PROPOSAL_NOT_FOR_BUILD',
                  inputs=inputs,font_input=dict(path=str(FONT),sha256=FONT_SHA,versions=version,license='SIL OFL 1.1'),
                  dependencies=deps,dependency_hashes=font_report['dependency_hashes'],script_sha256=sha(Path(__file__).read_bytes()),
                  demand_union=repertoire(demand),missing_union=repertoire(missing),
                  profile_count=9,logical_prose_unit_count=119,
                  per_profile_demand={name:dict(demand=repertoire(codes),missing=repertoire(codes-current.keys())) for name,codes in demand_by_bio.items()},
                  glyph_metrics_and_raster_checks=glyph_evidence,
                  font_plan=dict(current_mapped_glyphs=len(current),current_records_including_fallback=len(records),
                      current_appended_glyphs=additions_in_font002,potential_new_glyphs=len(missing),
                      potential_mapped_glyphs=len(current)+len(missing),potential_records_including_fallback=len(records)+len(missing),
                      potential_appended_glyphs=potential_additions,existing_atlas=[512,1024],original_region_height=256,
                      allocation_cell=[20,28],sample=[20,25],font_pixel_size=16,draw_origin=[2,5],bearing=0,quad_width=18,advance=18,
                      append_region_capacity=capacity,potential_unused_slots=capacity-potential_additions,
                      current_abc_bytes=len(abc),potential_abc_bytes=28+24*(len(records)+len(missing)),potential_abc_delta_bytes=24*len(missing),
                      atlas_bc3_bytes_current_and_potential=512*1024,
                      placement_policy='Later derive deterministic union placement from selected inputs. Preserve all 224 original mapped characters and current scope; sorted repacking may relocate prior generated glyphs and must revalidate their UV/pixels. No layout/ABC/atlas was emitted here.',
                      same_atlas_capacity_pass=potential_additions <= capacity,
                      height_options_if_needed=[dict(height=h,capacity=(512//20)*((h-256)//28),fits=potential_additions <= (512//20)*((h-256)//28),bc3_bytes=512*h,runtime_supported_height_unproven=True) for h in (512,1024,2048)],
                      no_claim_of_actual_loading_or_residency=True),
                  renderer=dict(width=425,left=80,right=505,safe_payload_utf16=79,max_display_rows=512,
                      width_formula='float32(scale * sum(ABC.bearing + ABC.advance)); not quad width and not TTF advance',
                      pen_formula='Start 80; add bearing*scale and store binary32; place quad; add advance*scale and store binary32.',
                      shadow_offset=dict(x=1.5,y=1.5,scaled_with_font=False,constant_va='0x30aa3c',bytes_hex=shadow_bytes.hex()),
                      horizontal_fade='With overflow flag: if glyph-start pen >505 multiply both alphas by 0; then after advance if pen >505 multiply current alphas by float32(0.4). Equality is permitted. No wrap or shrink.',
                      overflow_height='SIMPLE measured height 23*scale exceeds rectangle 20*scale, so the overflow branch is active even for horizontally fitting rows.',
                      vertical_middle='Local main-quad top = (20*scale - 23*scale)/2, approximately -1.5*scale; shadow adds unscaled 1.5.',
                      body_full_quad_span=[-1.5,21.5],body_shadow_span=[0.0,23.0],body_row_advance=24,
                      full_quad_overlap_warning='Adjacent body rows have a possible 0.5px overlap in full quad extents including shadow, not proof of visible ink overlap.',
                      row_advance='20*scale+4; blanks inherit persistent style',evidence=evidence),
                  layout_policy=dict(algorithm='Greedy longest fitting exact substring ending after an existing ASCII space, or at end of prose; no arbitrary token splits.',
                      fit='Each row <=79 UTF16 units; aggregate metric and every pen <=425; every full quad and +1.5px shadow inside 425px horizontal rectangle.',
                      reversible_join='Empty-string concatenation of each unit\'s ordered target row texts exactly reproduces draft_prose, including spaces.',
                      mapping='Each target row links all original rows of its semantic run; this is not invented word-level source alignment. Blank rows retain one-to-one IDs.',
                      declarations='Preserve exact three source declaration blocks and their order when a separately authorized future reinsertion is developed.',
                      no_source_reflow=True),
                  biographies=biographies,limits=limits,
                  checks=dict(all_119_prose_joins_exact=True,all_source_nonblank_rows_owned_once=True,all_119_provenance_hashes_match=True,
                      all_blank_structure_preserved=True,style_restore_order_preserved=True,all_current_glyph_metrics_read_from_abc=True,
                      all_267_missing_glyphs_in_cmap=True,all_267_nonempty_and_cell_safe=True,missing_fallback_used=False,
                      independent_capacity_arithmetic=True,source_instruction_bytes_rechecked=True,no_font_or_game_output=True),
                  selected_for_build=False,human_approval=False,distribution_eligible=False,runtime_verified=False,
                  primary_string_count_delta=0,approval_count_delta=0)
    previous = json.loads(checked('work/analysis/biography_font_layout_plan_002.json'))
    previous_demand = set(map(ord,previous['demand_union']['characters']))
    previous_missing = set(map(ord,previous['missing_union']['characters']))
    require(previous_demand <= demand and previous_missing <= missing, 'Existing two-profile coverage dropped')
    result['scope_extension_vs_plan002'] = dict(previous_plan='work/analysis/biography_font_layout_plan_002.json',
        previous_profiles=2,current_profiles=9,previous_units=26,current_units=119,
        added_demand=repertoire(demand-previous_demand),added_missing=repertoire(missing-previous_missing))
    result['aggregate'] = dict(source_physical_rows=sum(b['source_physical_rows'] for b in biographies),
        source_display_rows=sum(b['source_display_rows'] for b in biographies),
        source_nonempty_rows=sum(b['source_nonempty_rows'] for b in biographies),
        blank_rows=sum(b['proposal_summary']['blank_rows'] for b in biographies),
        proposed_display_rows=sum(b['proposal_summary']['display_rows_including_blanks'] for b in biographies),
        proposed_nonempty_rows=sum(b['proposal_summary']['nonempty_rows'] for b in biographies),
        max_payload_utf16_units=max(b['proposal_summary']['max_payload_utf16_units'] for b in biographies),
        max_measured_width=max(b['proposal_summary']['max_measured_width'] for b in biographies),
        max_shadow_quad_right_from_left=max(b['proposal_summary']['max_shadow_quad_right_from_left'] for b in biographies),
        horizontal_fade_events=sum(b['proposal_summary']['horizontal_fade_events'] for b in biographies))
    require(result['aggregate']['source_physical_rows'] == 434 and result['aggregate']['source_nonempty_rows'] == 287 and result['aggregate']['blank_rows'] == 120, 'Full source coverage')
    previous004 = json.loads(checked('work/analysis/biography_font_layout_plan_004.json'))
    prior_demand = set(map(ord,previous004['demand_union']['characters']))
    prior_missing = set(map(ord,previous004['missing_union']['characters']))
    changed_units = []
    for name in ('cap','chi'):
        historical_path = 'workspace/text/translation/bio_'+name+'_draft_001.json'
        historical = json.loads(checked(historical_path))
        before = {e['context_unit_id']:e for e in historical['entries']}
        for after in drafts[name]['entries']:
            prior = before[after['context_unit_id']]
            require(prior['original_row_ids'] == after['original_row_ids'] and prior['source_raw_sha256'] == after['source_raw_sha256'], 'Revision changed source mapping')
            if prior['draft_prose'] != after['draft_prose']:
                changed_units.append(dict(profile=name,context_unit_id=after['context_unit_id'],previous_wording_id=prior['wording_id'],current_wording_id=after['wording_id'],previous_prose_sha256=sha(prior['draft_prose'].encode('utf8')),current_prose_sha256=sha(after['draft_prose'].encode('utf8'))))
    require(len(changed_units) == 2, 'Unexpected cap/chi changed prose scope')
    result['revision_vs_plan004'] = dict(previous_plan='work/analysis/biography_font_layout_plan_004.json',
        previous_plan_sha256=PINS['work/analysis/biography_font_layout_plan_004.json'],
        historical_input_paths=['workspace/text/translation/bio_cap_draft_001.json','workspace/text/translation/bio_chi_draft_001.json'],
        historical_inputs_not_used_for_current_demand=True,changed_prose_units=changed_units,
        added_demand=repertoire(demand-prior_demand),removed_demand=repertoire(prior_demand-demand),
        added_missing=repertoire(missing-prior_missing),removed_missing=repertoire(prior_missing-missing),
        previous_potential_appended_glyphs=previous004['font_plan']['potential_appended_glyphs'],current_potential_appended_glyphs=potential_additions)
    for path,digest in inputs.items():
        require(sha((ROOT/path).read_bytes()) == digest, 'Final source recheck failed')
    require(sha(FONT.read_bytes()) == FONT_SHA, 'Final font recheck failed')
    return result


def report(r):
    fp = r['font_plan']
    total = r['aggregate']
    lines = ['# Nine-profile biography font/layout plan 005', '',
        '**Conditional file-only plan. No font/game candidate, approval or runtime claim.**', '',
        '## Scope and discriminating result', '',
        'All nine current biography drafts are pinned: Shao002, Candi002, cap002, chi002, and luc/lam/nin/cho/xui001. chi (Monkey) has 15 prose units; each of the other eight, including Shao, has 13. This is 119 semantic units, not runtime rows or additional primary strings.', '',
        f"Complete biography demand: {r['demand_union']['count']} glyphs ({r['demand_union']['hangul_count']} Hangul). Current standalone SIMPLE font002 lacks {r['missing_union']['count']} Hangul. All missing characters are present in the pinned Galmuri11 CMAP, produce nonempty raster ink, and fit the existing cell/sample. No fallback was used.", '',
        f"The existing font002 additions plus these biographies require {fp['potential_appended_glyphs']} of {fp['append_region_capacity']} append cells, leaving {fp['potential_unused_slots']}. The existing 512 x 1024 atlas is sufficient for this measured scope; enlargement is not indicated. This is not a global-game glyph closure claim or a proven hardware texture limit.", '',
        f"Compared with the earlier two-profile plan002, this adds {r['scope_extension_vs_plan002']['added_demand']['count']} demand glyphs and {r['scope_extension_vs_plan002']['added_missing']['count']} missing glyphs. The primary244/audit008 analysis remains separate and was not read or merged.", '',
        '## Font and numeric budgets', '',
        '- Font source: pinned Galmuri11, size 16, draw origin (2,5), allocation cell 20 x 28, sampled rectangle 20 x 25; metric height 23. Missing-glyph conditional ABC metrics are bearing 0, quad width 18, advance 18. Existing Latin/punctuation and mapped glyph metrics are read from ABC, not replaced by a uniform estimate.',
        f"- Current font002: {fp['current_mapped_glyphs']} mapped glyphs / {fp['current_records_including_fallback']} records including fallback. Potential preserved union: {fp['potential_mapped_glyphs']} glyphs / {fp['potential_records_including_fallback']} records.",
        f"- Append capacity: floor(512/20) x floor((1024-256)/28) = {fp['append_region_capacity']}. Current 261 + missing 267 = {fp['potential_appended_glyphs']}. Spare {fp['potential_unused_slots']}.",
        f"- ABC: {fp['current_abc_bytes']} -> {fp['potential_abc_bytes']} bytes (+{fp['potential_abc_delta_bytes']}). BC3 atlas remains 524288 bytes under the same-height plan. No such output was built.",
        '- Arithmetic height options are recorded in JSON only as design capacities: height512 has225 cells, height1024 has675, height2048 has1600. Only1024 is needed here. These values do not establish runtime support, residency or a maximum texture height.',
        '- Row storage: (0x11c-0x7c)/2-1 = 79 UTF-16 payload units plus NUL. (0x2287c-0x7c)/0x114 = 512 display records per biography, including blank rows. The parser does not enforce those bounds.', '',
        '## Horizontal and vertical geometry', '',
        '- Measured width is scale x sum(ABC bearing + advance), with binary32 stores. Quad width and shadow extent are separate. Every proposed row checks both the measured/pen extent and every full quad plus shadow within x80..505 (425px).',
        '- Independently rechecked 0x136400..0x13646A places the shadow at (+1.5,+1.5), using 0x30AA3C. The offset does not scale with the font.',
        '- SIMPLE measured height is 23 x scale; SCROLLY rectangle height is 20 x scale. Therefore the overflow flag is active even when horizontal width fits. With that flag, a glyph-start pen >505 gets alpha x0; after its advance, a pen >505 gets current alpha x0.4. Equality is allowed. Both main and shadow alphas change. The renderer does not wrap or shrink.',
        '- Body H x V geometry: nominal rectangle 425 x 20; measured height23. Main quad local y=-1.5..21.5; shadow y=0..23. Body row advance24 means a possible0.5px overlap of full neighboring quad extents, not proof of visible ink overlap.',
        '- Title geometry: nominal rectangle 425 x about32; measured height about36.8. Main local y about-2.4..34.4; shadow about-0.9..35.9. Stored scale is float32(1.6). Its following original blank keeps that scale and advances36, not24.',
        '- JSON records actual conditional measured width x height, nominal rectangle, main/shadow vertical bounds and the height-overflow flag for every row. It explicitly does not claim vertical-rectangle fit or pixel-exact runtime ink bounds. Historical UV sampling, filtering, readability and scrolling remain later checks.', '',
        '## Reversible row proposals', '',
        'Each unit is split only after an existing ASCII space or at its end, using the longest fitting exact substring. Spaces remain on their original side of the split. Empty-separator concatenation exactly reconstructs draft_prose. No punctuation, word or space is normalized. A token that cannot fit fails instead of being rewritten or silently split.', '',
        'Every proposed row links its wording ID, exact UTF-16 span, original source row IDs, source style, prefix control and numeric geometry. Original-row mapping is to the whole semantic run, not invented word alignment. All three declarations per profile and every style-restore order remain preserved.', '',
        'Source blank counts are chi15, xui14 and13 for each other profile. Their original section boundaries, order, IDs and inherited styles are retained; they are not regenerated from a constant.', '',
        '| Profile / draft | Prose units | Source text + blanks | Proposed text + blanks | Max UTF-16 | Max width / shadow-right px | Total row advance / scroll max |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for b in r['biographies']:
        p = b['proposal_summary']
        lines.append(f"| {b['draft_id']} | {b['logical_prose_units']} | {b['source_nonempty_rows']} + {p['blank_rows']} | {p['nonempty_rows']} + {p['blank_rows']} | {p['max_payload_utf16_units']} | {p['max_measured_width']:g} / {p['max_shadow_quad_right_from_left']:g} | {p['total_nominal_vertical_extent']:g} / {p['derived_max_scroll']:g} |")
    lines += ['',f"All {r['logical_prose_unit_count']} prose joins are exact. Source coverage is {total['source_physical_rows']} physical rows: 27 non-display declaration rows, {total['source_nonempty_rows']} nonempty display rows and {total['blank_rows']} blanks. Proposed display rows total {total['proposed_display_rows']} across the nine independent biographies; the 512 limit applies to each profile, not this sum. Horizontal fade events: {total['horizontal_fade_events']}.", '',
        '## Complete demand and missing set', '',
        'The JSON contains all485 demand characters/codepoints, all267 missing characters/codepoints, per-profile and per-unit membership, exact current/conditional metrics, CMAP names and raster ink-box/alpha hashes. Complete current-font metrics are null for units with any missing glyph rather than using fallback widths.', '',
        'Missing union:', '',r['missing_union']['characters'],'',
        '## Pinned draft files', '']
    for b in r['biographies']:
        lines.append('- '+b['draft_path']+': '+r['inputs'][b['draft_path']])
    change = r['revision_vs_plan004']
    lines += ['', '## Changes from published plan004', '',
        'cap002 and chi002 replace cap001 and chi001 for the current demand only. Both001 files remain hash-pinned historical inputs and are not combined into the current repertoire.',
        'Exactly two prose units changed: cap film_history_value and chi life_history_value. Source row IDs and raw provenance did not change.',
        'Demand removed: '+change['removed_demand']['characters']+'. Missing repertoire removed: '+change['removed_missing']['characters']+'. No new glyph demand was introduced.',
        'Thus plan004 demand487 / missing268 / append529 becomes plan005 demand485 / missing267 / append528, leaving147 of675 cells. These are measured consequences of the supplied revisions, not font-driven wording changes.', '']
    lines += ['', 'Font SHA256: '+r['font_input']['sha256'], '',
        'SIMPLE font002 ABC SHA256: '+r['inputs'][PREFIX+'fe_font_simple.abc'], '',
        'All input hashes are checked before analysis and again before output. A changed draft stops generation; reviews may continue independently, but any revised wording needs a new pinned demand/layout run. Previously written plans001/002/004 and corrected report003 remain unchanged.', '',
        '## Limits and next work', '']
    lines += ['- '+item for item in r['limits']]
    lines += ['',
        'Before any later font build, fix the selected wording and combined selected demand, derive deterministic glyph placement, preserve original character supply, validate the new ABC/texture independently and reassess affected UV/pixels. Separate runtime evidence must establish loading, residency, filtering, scrolling and last-row reachability.', '',
        'Reproduce read-only: `python -B workspace/scripts/plan_biography_font_layout_005.py --verify`.',
        'Independent check: `python -B tests/verify_biography_font_layout_plan_005.py`.', '']
    return '\n'.join(lines).encode('utf8')


def self_test():
    m = {ord('a'):dict(bearing=0,quad_width=18,advance=18),ord(' '):dict(bearing=0,quad_width=1,advance=6)}
    require(measure('a'*23,1,m)['horizontal_fit'], '23-glyph boundary')
    require(not measure('a'*24,1,m)['horizontal_fit'], '24-glyph overflow')
    require(len(wrap_proposal('a '*40,1,m)) > 1, 'Wrap exercise')
    for bad in ('b','a'*80):
        try:
            wrap_proposal(bad,1,m)
        except ValueError:
            pass
        else:
            raise ValueError('Missing/oversized token accepted')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args = parser.parse_args()
    self_test()
    if not args.verify:
        require(not OUT.exists() and not DOC.exists(), 'Refuse existing output; use --verify')
    result = analyze()
    outputs = {OUT:js(result),DOC:report(result)}
    for path,data in outputs.items():
        if args.verify:
            require(path.read_bytes() == data, 'Reproduction mismatch: '+str(path))
        else:
            with path.open('xb') as f:
                f.write(data)
            require(path.read_bytes() == data, 'Write/readback mismatch')
    print(json.dumps(dict(verified=args.verify,demand=result['demand_union']['count'],missing=result['missing_union']['count'],
                          biographies={b['name']:b['proposal_summary'] for b in result['biographies']},
                          outputs={str(p.relative_to(ROOT)):sha(d) for p,d in outputs.items()}),ensure_ascii=True))


if __name__ == '__main__':
    main()
