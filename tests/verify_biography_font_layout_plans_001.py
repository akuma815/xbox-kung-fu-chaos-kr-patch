"""Read-only independent checks of the two conditional biography plans.

Does not import either generator. No game files, font candidates or UI operations.
"""
from pathlib import Path
import hashlib
import io
import json
import struct

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
PLAN_HASHES = {
    '001': 'd64d208f6040d001c30face1095133beceb22df81f9da2102316f1e5e1bb89d5',
    '002': '23d61f6703b3d0ca3c9c6d39c7738887d79af5112a13a64a4cd38d682ad336b2',
}


def validate(version):
    raw = (ROOT/f'work/analysis/biography_font_layout_plan_{version}.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PLAN_HASHES[version]
    plan = json.loads(raw)
    consumer = json.loads((ROOT/'work/analysis/character_bio_consumer_001.json').read_text('utf8'))
    abc = (ROOT/'work/font_expanded_candidates_002/simple/fe_font_simple.abc').read_bytes()
    actual = {struct.unpack_from('<H',abc,i+22)[0]:struct.unpack_from('<3h',abc,i+16) for i in range(52,len(abc),24)}
    potential = dict(actual)
    font_bytes = Path(plan['font_input']['path']).read_bytes()
    assert hashlib.sha256(font_bytes).hexdigest() == plan['font_input']['sha256']
    with TTFont(io.BytesIO(font_bytes)) as font:
        cmap = font.getBestCmap()
    for glyph in plan['glyph_metrics_and_raster_checks']:
        code = int(glyph['codepoint'][2:],16)
        metrics = tuple(glyph['metrics'][k] for k in ('bearing','quad_width','advance'))
        if glyph['present_in_font002']:
            assert actual[code] == metrics
        else:
            assert code not in actual and metrics == (0,18,18)
            assert code in cmap and cmap[code] != '.notdef'
            potential[code] = metrics
    checks = dict(logical_units=0,prose_joins=0,nonblank_rows=0,blank_rows=0,source_links=0,current_metric_blocks=0)
    demand = set()
    for bio in plan['biographies']:
        draft = json.loads((ROOT/bio['draft_path']).read_text('utf8'))
        entries = {e['wording_id']:e for e in draft['entries']}
        source = next(s for s in consumer['source_biographies'] if s['name'] == bio['source_asset'])
        source_rows = {s['source_row_id']:s for s in source['rows']}
        rows = bio['proposed_rows']
        assert [(x['original_row_ids'][0],x['style']) for x in rows if x['blank_spacer']] == [(x['source_row_id'],x['style']) for x in source['rows'] if x['blank_spacer']]
        assert [x['prefix_token'] for x in rows if x['prefix_token']] == [x['prefix_token'] for x in source['rows'] if x['prefix_token']]
        seen = []
        asset = (ROOT/'extracted/jam/front_end_en'/bio['source_asset']).read_bytes()
        for entry in bio['entries']:
            checks['logical_units'] += 1
            pieces = [x for x in rows if x.get('wording_id') == entry['wording_id']]
            text = entry['draft_prose']
            assert ''.join(x['text'] for x in pieces) == entries[entry['wording_id']]['draft_prose'] == text
            checks['prose_joins'] += 1
            position = 0
            for piece in pieces:
                start,end = piece['prose_span_utf16']
                assert start == position and piece['text'] == text[start:end]
                position = end
            demand.update(map(ord,text))
            missing = set(map(ord,text)) - actual.keys()
            assert (entry['current_font_complete_metrics'] is None) == bool(missing)
            checks['current_metric_blocks'] += bool(missing)
            for sid in entry['original_row_ids']:
                source_row = source_rows[sid]
                raw_row = bytes.fromhex(source_row['source_raw_hex'])
                offset = source_row['source_offset']
                assert asset[offset:offset+len(raw_row)] == raw_row
                seen.append(sid)
                checks['source_links'] += 1
        assert len(seen) == len(set(seen)) == bio['source_nonempty_rows']
        y = 0
        for row in rows:
            assert row['y_before'] == y
            scale = row['style']['scale']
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
            assert abs(width-row['metrics']['measured_width']) < 1e-4 and width <= 425
            pen = right = 0
            for c in text:
                bearing,quad,step = potential[ord(c)]
                pen += bearing*scale
                right = max(right,pen+quad*scale+1.5)
                pen += step*scale
                assert pen <= 425
            assert right <= 425 and abs(right-row['metrics']['shadow_quad_right_from_left']) < 1e-4
            assert not row['metrics']['horizontal_fade_events']
        assert len(rows) <= 512
        assert y == bio['proposal_summary']['total_nominal_vertical_extent']
        assert y-480 == bio['proposal_summary']['derived_max_scroll']
    assert checks['logical_units'] == checks['prose_joins'] == 26
    assert checks['blank_rows'] == 26 and checks['nonblank_rows'] == 45 and checks['source_links'] == 65
    assert set(map(ord,plan['demand_union']['characters'])) == demand
    assert set(map(ord,plan['missing_union']['characters'])) == demand-actual.keys()
    assert len(demand) == 223 and len(demand-actual.keys()) == 97
    fp = plan['font_plan']
    assert fp['append_region_capacity'] == (512//20)*((1024-256)//28) == 675
    assert fp['potential_appended_glyphs'] == 261+97 == 358
    assert fp['potential_records_including_fallback'] == len(actual)+97+1 == 583
    assert fp['potential_abc_bytes'] == 28+24*583 == 14020
    assert not plan['selected_for_build'] and not plan['human_approval'] and not plan['runtime_verified']
    assert plan['primary_string_count_delta'] == plan['approval_count_delta'] == 0
    for path,digest in plan['inputs'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest
    return dict(version=version,status='PASS',checks=checks,source_hashes_rechecked=len(plan['inputs']),no_writes=True)


if __name__ == '__main__':
    print(json.dumps([validate(v) for v in PLAN_HASHES],ensure_ascii=True))
