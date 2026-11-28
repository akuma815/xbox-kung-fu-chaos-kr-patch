"""Independent, read-only all-nine biography checks; imports no plan generator."""
from pathlib import Path
import hashlib
import io
import json
import struct

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def close(a,b):
    assert abs(a-b) < 0.0001, (a,b)


def validate(version, expected_sha, expected_demand, expected_missing):
    raw = (ROOT/f'work/analysis/biography_font_layout_plan_{version}.json').read_bytes()
    assert digest(raw) == expected_sha
    plan = json.loads(raw)
    source = json.loads((ROOT/'work/analysis/character_bio_consumer_001.json').read_text('utf8'))
    abc = (ROOT/'work/font_expanded_candidates_002/simple/fe_font_simple.abc').read_bytes()
    count = struct.unpack_from('<I',abc,24)[0]
    assert len(abc) == 28+24*count and count == 486
    actual = {struct.unpack_from('<H',abc,i+22)[0]:struct.unpack_from('<3h',abc,i+16) for i in range(52,len(abc),24)}
    potential = dict(actual)
    font_bytes = Path(plan['font_input']['path']).read_bytes()
    assert digest(font_bytes) == plan['font_input']['sha256']
    with TTFont(io.BytesIO(font_bytes)) as font:
        cmap = font.getBestCmap()
    rasterizer = ImageFont.truetype(io.BytesIO(font_bytes),16)
    raster_checks = 0
    for glyph in plan['glyph_metrics_and_raster_checks']:
        code = int(glyph['codepoint'][2:],16)
        metrics = tuple(glyph['metrics'][k] for k in ('bearing','quad_width','advance'))
        if glyph['present_in_font002']:
            assert actual[code] == metrics
        else:
            assert code not in actual and metrics == (0,18,18)
            assert code in cmap and cmap[code] != '.notdef'
            canvas = Image.new('L',(60,84),0)
            ImageDraw.Draw(canvas).text((22,33),chr(code),font=rasterizer,fill=255)
            full = canvas.getbbox()
            assert full is not None
            box = [full[0]-20,full[1]-28,full[2]-20,full[3]-28]
            assert 0 < box[0] < box[2] < 20 and 0 < box[1] < box[3] < 25
            assert box == glyph['raster_ink_bbox']
            assert digest(canvas.crop((20,28,40,56)).tobytes()) == glyph['alpha_tile_sha256']
            potential[code] = metrics
            raster_checks += 1
    checks = dict(logical_units=0,prose_joins=0,nonblank_rows=0,blank_rows=0,source_links=0,current_metric_blocks=0,section_order_checks=0)
    demand = set()
    assert len(plan['biographies']) == 9
    for bio in plan['biographies']:
        draft = json.loads((ROOT/bio['draft_path']).read_text('utf8'))
        entries = {e['wording_id']:e for e in draft['entries']}
        expected_units = 15 if bio['name'] == 'chi' else 13
        expected_blanks = 15 if bio['name'] == 'chi' else 14 if bio['name'] == 'xui' else 13
        assert len(entries) == expected_units == bio['logical_prose_units']
        original = next(s for s in source['source_biographies'] if s['name'] == bio['source_asset'])
        source_rows = {s['source_row_id']:s for s in original['rows']}
        rows = bio['proposed_rows']
        assert [(r['original_row_ids'][0],r['style']) for r in rows if r['blank_spacer']] == [(r['source_row_id'],r['style']) for r in original['rows'] if r['blank_spacer']]
        assert [r['prefix_token'] for r in rows if r['prefix_token']] == [r['prefix_token'] for r in original['rows'] if r['prefix_token']]
        assert sum(r['blank_spacer'] for r in rows) == expected_blanks
        assert bio['source_declarations'] == original['markup_events'][:3]
        owner = {}
        asset = (ROOT/'extracted/jam/front_end_en'/bio['source_asset']).read_bytes()
        assert asset[:2] == b'\xff\xfe' and len(asset) % 2 == 0
        for entry in bio['entries']:
            checks['logical_units'] += 1
            pieces = [r for r in rows if r.get('wording_id') == entry['wording_id']]
            text = entry['draft_prose']
            assert ''.join(r['text'] for r in pieces).encode('utf8') == entries[entry['wording_id']]['draft_prose'].encode('utf8') == text.encode('utf8')
            checks['prose_joins'] += 1
            position = 0
            for piece in pieces:
                start,end = piece['prose_span_utf16']
                assert start == position and piece['text'] == text[start:end]
                position = end
            assert position == len(text.encode('utf-16le'))//2
            demand.update(map(ord,text))
            missing = set(map(ord,text))-actual.keys()
            assert (entry['current_font_complete_metrics'] is None) == bool(missing)
            checks['current_metric_blocks'] += bool(missing)
            source_chunks = []
            for sid in entry['original_row_ids']:
                source_row = source_rows[sid]
                raw_row = bytes.fromhex(source_row['source_raw_hex'])
                offset = source_row['source_offset']
                assert asset[offset:offset+len(raw_row)] == raw_row
                assert sid not in owner
                owner[sid] = entry['wording_id']
                source_chunks.append(raw_row)
                checks['source_links'] += 1
            assert digest(b''.join(source_chunks)) == entries[entry['wording_id']]['source_raw_sha256']
        assert len(owner) == bio['source_nonempty_rows']
        # Verify each blank's section position, not merely its order among blanks.
        original_sequence = []
        target_sequence = []
        for row in original['rows']:
            event = ('blank',row['source_row_id']) if row['blank_spacer'] else ('unit',owner[row['source_row_id']])
            if not original_sequence or original_sequence[-1] != event:
                original_sequence.append(event)
        for row in rows:
            event = ('blank',row['original_row_ids'][0]) if row['blank_spacer'] else ('unit',row['wording_id'])
            if not target_sequence or target_sequence[-1] != event:
                target_sequence.append(event)
        assert original_sequence == target_sequence
        checks['section_order_checks'] += 1
        y = 0
        for row in rows:
            assert row['y_before'] == y
            scale = row['style']['scale']
            assert scale in (1.0,struct.unpack('<f',struct.pack('<f',1.6))[0])
            advance = 36 if scale > 1 else 24
            y += advance
            assert row['y_advance'] == advance and row['y_after'] == y
            if row['blank_spacer']:
                checks['blank_rows'] += 1
                continue
            checks['nonblank_rows'] += 1
            text = row['text']
            assert len(text.encode('utf-16le'))//2 <= 79
            width = sum(potential[ord(c)][0]+potential[ord(c)][2] for c in text)*scale
            close(width,row['metrics']['measured_width'])
            assert width <= 425
            pen = right = 0
            for c in text:
                bearing,quad,step = potential[ord(c)]
                pen += bearing*scale
                assert pen >= 0
                right = max(right,pen+quad*scale+1.5)
                pen += step*scale
                assert pen <= 425
            assert right <= 425
            close(right,row['metrics']['shadow_quad_right_from_left'])
            assert not row['metrics']['horizontal_fade_events']
            assert row['metrics']['overflow_flag_due_to_height'] and not row['metrics']['vertical_rectangle_fit']
            close(row['metrics']['measured_text_size'][0],width)
            close(row['metrics']['measured_text_size'][1],23*scale)
            close(row['metrics']['nominal_row_rectangle'][1],20*scale)
            top = (20*scale-23*scale)/2
            for expected,actual_bound in zip([top,top+23*scale],row['metrics']['main_quad_y_local']):
                close(expected,actual_bound)
            for expected,actual_bound in zip([top+1.5,top+1.5+23*scale],row['metrics']['shadow_quad_y_local']):
                close(expected,actual_bound)
        assert len(rows) <= 512
        assert y == bio['proposal_summary']['total_nominal_vertical_extent']
        assert y-480 == bio['proposal_summary']['derived_max_scroll']
    assert checks['logical_units'] == checks['prose_joins'] == 119
    assert checks['blank_rows'] == 120 and checks['source_links'] == 287
    assert set(map(ord,plan['demand_union']['characters'])) == demand
    assert set(map(ord,plan['missing_union']['characters'])) == demand-actual.keys()
    assert len(demand) == expected_demand and len(demand-actual.keys()) == expected_missing == raster_checks
    fp = plan['font_plan']
    assert fp['append_region_capacity'] == (512//20)*((1024-256)//28) == 675
    assert fp['potential_appended_glyphs'] == 261+expected_missing <= 675
    assert fp['potential_records_including_fallback'] == len(actual)+expected_missing+1
    assert fp['potential_abc_bytes'] == 28+24*(len(actual)+expected_missing+1)
    assert not plan['selected_for_build'] and not plan['human_approval'] and not plan['runtime_verified']
    assert plan['primary_string_count_delta'] == plan['approval_count_delta'] == 0
    for path,digest_expected in plan['inputs'].items():
        assert digest((ROOT/path).read_bytes()) == digest_expected
    return dict(version=version,status='PASS',checks=checks,missing_rasters_rechecked=raster_checks,
                source_hashes_rechecked=len(plan['inputs']),no_writes=True)


if __name__ == '__main__':
    print(json.dumps(validate('004','41620793e1200ecbfd0ca1282db2b32951ecdc428cb267d36aca86e5f6509f7c',487,268),ensure_ascii=True))
