"""Pinned biography-002 font demand and conditional row proposal, file-only.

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
OUT = ROOT / 'work/analysis/biography_font_layout_plan_002.json'
DOC = ROOT / 'docs/biography_font_layout_plan_002.md'
FONT = ROOT.parents[1] / 'Font/Galmuri11.ttf'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
PINS = {
    'workspace/text/translation/bio_shao_draft_002.json': 'f8689cd5d9f81ee95789a842c285c03ec67ea58993f6c59a28a35cb065913b9a',
    'workspace/text/translation/bio_candi_draft_002.json': 'd3f9150043139fd919aa5b09de4353643b2b5306767d38f0dc9d3c8dab297ae3',
    'work/analysis/character_bio_consumer_001.json': 'e56de2b9b97dfdd445ebfde8ba6be418586d64843977a7d2ab780d717eea7a2c',
    'docs/character_bio_consumer_001.md': '21094c7a2cbd8fd2782e57cdaf6ff8ca6cd12d028720068c5b04585ad27e8d75',
    'work/font_expanded_candidates_002/verification.json': 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79',
    'work/font_expanded_candidates_002/simple/fe_font_simple.abc': 'c6ad5b5450f1b49aba73ec159a6abec37ba672dd16cac69382f16deda97af590',
    'work/font_expanded_candidates_002/simple/glyph_map.json': 'd3b0ea1f31b113db03d97a6f63347048235894ebb81759a2bea0d50a6c5a7609',
    'work/font_expanded_candidates_002/simple/atlas.bc3': '78161c41efc79c07968fbc714904151c3c6ea73a02c4f052eb0974e3d1cb0499',
    'workspace/scripts/build_expanded_font_candidates_002.py': 'bbe822793f704386ae928cffe01eeeaed6ef84a8ce290a889c1b05fb10e9cae3',
    'workspace/scripts/build_ui_font_candidate.py': '2243c8e9ab3e990c64ec4bbd074ec03537d761c385cceeda8e33fafd1cc6222b',
}
PINS.update({'workspace/scripts/plan_biography_font_layout_001.py': '4848ce2449f2627462d2b0c48b04ea10388d5766322ead75a6b2944bae127cdd', 'work/analysis/biography_font_layout_plan_001.json': 'd64d208f6040d001c30face1095133beceb22df81f9da2102316f1e5e1bb89d5', 'docs/biography_font_layout_plan_001.md': 'cc38f43dba64c146415c3591426bb7399dcf9d47e339c5249b51fb255fb9d1e9', 'workspace/text/translation/bio_shao_draft_001.json': '5e0aec5cda65f92ff9f338e7a174eb856ecd7be753cebb0c86b4e9350dea3709', 'workspace/text/translation/bio_candi_draft_001.json': '892d4dcdd721cc24e993bdfb68465ad5f7220cf510d645edf7b4f08bb8a1ce79'})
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
                overflow_flag_due_to_height=True)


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
    for name in ('shao', 'candi'):
        path = f'workspace/text/translation/bio_{name}_draft_002.json'
        draft = json.loads(checked(path))
        require(len(draft['entries']) == 13 and draft['logical_units'] == 13, 'Draft logical scope')
        require(not draft['selected_for_build'] and not draft['distribution_eligible'] and not draft['human_approval'], 'Draft approval drift')
        require(all(e['target_physical_rows'] is None for e in draft['entries']), 'Draft already has layout')
        codes = {ord(c) for e in draft['entries'] for c in e['draft_prose']}
        drafts[name] = draft
        demand_by_bio[name] = codes
        demand |= codes
    missing = demand - current.keys()
    require(len(demand) == 223 and len(missing) == 97 and all(0xac00 <= c <= 0xd7a3 for c in missing), 'Pinned demand drift')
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
        require(sum(r['blank_spacer'] for r in proposed) == source['blank_spacer_slots'] == 13, 'Blank structure changed')
        require([(r['prefix_token'],r['style']) for r in proposed if r['prefix_token']] == [(r['prefix_token'],r['style']) for r in source['rows'] if r['prefix_token']], 'Style transition order drift')
        nonblank = [r for r in proposed if not r['blank_spacer']]
        for e in entries:
            joined = ''.join(r['text'] for r in nonblank if r['wording_id'] == e['wording_id'])
            require(joined == e['draft_prose'], 'Final reversible join failed')
        biographies.append(dict(name=name,draft_id=draft['draft_id'],draft_path=f'workspace/text/translation/bio_{name}_draft_002.json',
                                source_asset=draft['source_asset'],source_physical_rows=source['physical_rows'],
                                source_display_rows=source['runtime_display_slots'],source_nonempty_rows=source['nonempty_display_slots'],
                                source_declarations=source['markup_events'][:3],
                                repertoire=repertoire(demand_by_bio[name]),missing_from_font002=repertoire(demand_by_bio[name]-current.keys()),
                                logical_prose_units=13,entries=entries,proposed_rows=proposed,
                                proposal_summary=dict(display_rows_including_blanks=len(proposed),nonempty_rows=len(nonblank),blank_rows=13,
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
    limits = [
        'This is an engineering proposal for exact draft-002 bytes, not an adopted layout or reinsertion input.',
        'The current serialized font002 SIMPLE is missing 97 required Hangul. Do not render missing glyphs with record-zero fallback.',
        'Potential missing-glyph metrics are exact under the pinned existing Galmuri11 transform, but no expanded font or texture was built.',
        'Raster boxes are source/diagnostic sample bounds, not a pixel-exact prediction of GPU filtering or runtime screen ink.',
        'No UI, emulator, window, input, process inspection/control, font candidate build, game INF, JAM, ISO or source reflow was performed.',
        'The three original declarations, 13 ordered style restores and all 13 blank spacers per biography remain mapped to original row IDs; the title-following blank keeps scale 1.6.',
        'Semantic, wording, presentation and runtime approvals are independent and remain absent. These 26 prose units do not increase the primary-string denominator or any approval count.',
        'This plan is pinned to revised draft-002. Any later prose/label revision requires new demand, metric and affected-row checks; equal repertoire counts do not prove equal membership.',
        'The full quad/shadow geometry can exceed the nominal vertical row rectangle; source raster ink, filtering, scrolling and end reachability still need future runtime/presentation evidence.',
    ]
    result = dict(schema_version=1,plan_id='biography_font_layout_plan_002',status='CONDITIONAL_DRAFT_002_PROPOSAL_NOT_FOR_BUILD',
                  inputs=inputs,font_input=dict(path=str(FONT),sha256=FONT_SHA,versions=version,license='SIL OFL 1.1'),
                  dependencies=deps,dependency_hashes=font_report['dependency_hashes'],script_sha256=sha(Path(__file__).read_bytes()),
                  demand_union=repertoire(demand),missing_union=repertoire(missing),
                  shared_missing_between_biographies=repertoire((demand_by_bio['shao'] & demand_by_bio['candi'])-current.keys()),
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
                  checks=dict(all_26_prose_joins_exact=True,all_source_nonblank_rows_owned_once=True,all_26_provenance_hashes_match=True,
                      all_blank_structure_preserved=True,style_restore_order_preserved=True,all_current_glyph_metrics_read_from_abc=True,
                      all_97_missing_glyphs_in_cmap=True,all_97_nonempty_and_cell_safe=True,missing_fallback_used=False,
                      independent_capacity_arithmetic=True,source_instruction_bytes_rechecked=True,no_font_or_game_output=True),
                  selected_for_build=False,human_approval=False,distribution_eligible=False,runtime_verified=False,
                  primary_string_count_delta=0,approval_count_delta=0)
    previous = json.loads(checked('work/analysis/biography_font_layout_plan_001.json'))
    old_codes = set(map(ord, previous['demand_union']['characters']))
    old_missing = set(map(ord, previous['missing_union']['characters']))
    result['revision_vs_001'] = dict(
        previous_plan='work/analysis/biography_font_layout_plan_001.json',
        previous_plan_sha256=PINS['work/analysis/biography_font_layout_plan_001.json'],
        added_demand=repertoire(demand-old_codes), removed_demand=repertoire(old_codes-demand),
        added_missing=repertoire(missing-old_missing), removed_missing=repertoire(old_missing-missing),
        caution='Equal 223 demand and 97 missing counts do not preserve membership.',
        biographies={b['name']:dict(
            previous_summary=next(x['proposal_summary'] for x in previous['biographies'] if x['name']==b['name']),
            revised_summary=b['proposal_summary']) for b in biographies})
    for path,digest in inputs.items():
        require(sha((ROOT/path).read_bytes()) == digest, 'Final source recheck failed')
    require(sha(FONT.read_bytes()) == FONT_SHA, 'Final font recheck failed')
    return result


def report(r):
    fp = r['font_plan']
    lines = ['# Biography font/layout plan 002', '',
        '**Conditional, file-only proposal for the exact two draft-002 files. Not for a product build.**', '',
        '## Discriminating result', '',
        f"The 13 Shao and 13 Candi prose units require {r['demand_union']['count']} unique glyphs ({r['demand_union']['hangul_count']} Hangul). Font002 SIMPLE lacks {r['missing_union']['count']} Hangul. All 97 exist in the pinned Galmuri11 CMAP, rasterize nonempty, and fit the existing 16px / 20x28 cell with a 20x25 sample. No fallback is used. This supports exact **conditional** metrics (bearing 0, quad width 18, advance 18), not an assertion that font002 already supports the biographies.", '',
        'Per-biography missing sets are 55 for Shao and 53 for Candi, with 11 shared. Current complete-row metrics are deliberately null where a glyph is missing. Full conditional metrics and every glyph are in the JSON.', '',
        '## Numeric budgets', '',
        f"- SIMPLE has {fp['current_records_including_fallback']} records including fallback and {fp['current_mapped_glyphs']} mapped characters. Retaining all of them and adding this demand gives {fp['potential_records_including_fallback']} records / {fp['potential_mapped_glyphs']} mapped characters.",
        f"- Existing 512x1024 atlas append region: floor(512/20) x floor((1024-256)/28) = {fp['append_region_capacity']} cells. Current 261 additions +97 = {fp['potential_appended_glyphs']}, leaving {fp['potential_unused_slots']}. No atlas enlargement is indicated by this narrow demand.",
        f"- Potential ABC size: {fp['current_abc_bytes']} -> {fp['potential_abc_bytes']} bytes (+{fp['potential_abc_delta_bytes']}); BC3 atlas size would remain 524288 bytes. These are arithmetic plans, not created assets or a residency guarantee.",
        '- Row storage: (0x11c-0x7c)/2-1 = 79 UTF16 payload units plus NUL. (0x2287c-0x7c)/0x114 = 512 display slots, including blanks. The parser has no protecting bounds checks.', '',
        '## Renderer corrections and conservative fit', '',
        '- Horizontal advance is bearing + advance, scaled. Quad width is a separate field. Original punctuation/digits retain source metrics; no all-18 approximation is used.',
        '- Independently inspected 0x136400..0x13646A positions the shadow at x+1.5 and y+1.5, using constant 0x30AA3C. This offset does not scale with the font.',
        '- SIMPLE height23 exceeds the SCROLLY row rectangle20 at both body and title scale. Therefore the overflow flag is active even on short rows. Its horizontal test uses pen positions: starts beyond505 get alpha x0; end pens beyond505 get x0.4, for main and shadow. No word wrapping occurs.',
        '- Proposals require both metric/pen fit and every full shadow quad to remain within x80..505. All proposed rows have zero horizontal fade events. This is more conservative than ignoring the shadow or measuring only the ink.',
        '- Body full quads span local y=-1.5..21.5; shadows y=0..23. Row advance is24. Neighboring full extents can overlap0.5px. This is not proof of visible ink overlap. Raster ink and historical UV sampling need actual presentation/runtime verification.',
        '- Each original blank keeps its current scale. In particular, the blank after each title advances36, not24. The three declarations do not consume display slots.', '',
        '## Exact-prose layout proposal', '',
        'Break only after an existing ASCII space, retaining that space on the preceding row. Choose the longest fitting substring. Concatenating row texts with an empty separator exactly reconstructs each draft prose. No word, punctuation or space is rewritten. No INF is emitted.', '',
        'All target rows carry their wording ID, exact UTF16 slice, whole-run original row IDs, source style, control prefix, bounds and y position. This does not claim word-level alignment to English rows. All source blank-section boundaries are retained in order.', '']
    for b in r['biographies']:
        s = b['proposal_summary']
        lines += [f"### {b['name'].title()} draft-002", '',
            f"Source: {b['source_display_rows']} display rows, {b['source_nonempty_rows']} nonempty. Proposed: {s['display_rows_including_blanks']} display rows = {s['nonempty_rows']} text +13 original blanks, plus3 non-display declarations. Total nominal advance {s['total_nominal_vertical_extent']:g}; derived maximum scroll {s['derived_max_scroll']:g}.",
            f"Maximum payload {s['max_payload_utf16_units']} UTF16 units; metric {s['max_measured_width']:g}px; full shadow right extent {s['max_shadow_quad_right_from_left']:g}px inside425, minimum clearance {s['min_horizontal_clearance']:g}px.", '']
        for e in b['entries']:
            lines += [f"- {e['wording_id']}: {len(e['proposed_row_ids'])} proposed row(s), {e['potential_unwrapped_metrics']['utf16_units']} prose units, unwrapped potential width {e['potential_unwrapped_metrics']['measured_width']:g}px."]
        lines += ['']
    delta = r['revision_vs_001']
    lines += ['## Changes from plan001', '',
        'Demand additions: '+delta['added_demand']['characters']+'. Demand removals: '+delta['removed_demand']['characters']+'.',
        'Missing-glyph additions: '+delta['added_missing']['characters']+'. Missing-glyph removals: '+delta['removed_missing']['characters']+'.',
        'The total counts stay223 and97, but membership and Candi wrapping change. Prior001 output remains unchanged.', '']
    lines += ['## Missing union', '', r['missing_union']['characters'], '',
        'The complete 223-glyph repertoire, 97 missing codepoints, per-unit membership, exact metrics and raster evidence are in `work/analysis/biography_font_layout_plan_002.json`.', '',
        '## Baseline and reassessment', '',
        '- Shao001 SHA256: '+r['inputs']['workspace/text/translation/bio_shao_draft_002.json'],
        '- Candi001 SHA256: '+r['inputs']['workspace/text/translation/bio_candi_draft_002.json'],
        '- Galmuri11 SHA256: '+FONT_SHA,
        '- SIMPLE font002 ABC SHA256: '+r['inputs'][PREFIX+'fe_font_simple.abc'], '',
        'This report is strictly pinned to the revised draft002. The unchanged count223 / missing97 hides changed glyph membership versus001. Recompute after any later wording, font source, transform, punctuation policy, style, geometry or control change.', '',
        '## Next file-only work and limits', '']
    lines += ['- '+x for x in r['limits']]
    lines += ['', 'Before any later font candidate, bind the selected wording and combined demand, rerun missing/CMAP/ink/metric checks, derive the deterministic placement from that demand, preserve source glyphs, and validate exact new ABC/texture records independently. Loading, residency, scrolling and presentation require separately authorized later evidence.', '',
        'Reproduce read-only: `python -B workspace/scripts/plan_biography_font_layout_002.py --verify`.',
        'The generator is create-only by default and refuses any existing output. No prose/draft/source/game file is modified.', '']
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
