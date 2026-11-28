"""File-only full dictionary integration. Does not write game containers or images."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = 'extracted/jam/global_en/global_en.txd'
SOURCE_SHA = '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
GROUP_SHA = 'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8'
XBE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
TARGETS = {'fe_font_ornate': 61, 'fe_font_simple': 68}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def js(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def u32(data, offset):
    return struct.unpack_from('<I', data, offset)[0]

def checked(path, expected):
    data = (ROOT / path).read_bytes()
    require(sha(data) == expected, 'Input hash mismatch: ' + path)
    return data

def chunks(data, start, end):
    require(0 <= start <= end <= len(data), 'Chunk range outside buffer')
    result = []
    while start < end:
        require(start + 12 <= end, 'Truncated chunk header')
        kind, size, version = struct.unpack_from('<III', data, start)
        stop = start + 12 + size
        require(stop <= end, 'Truncated/overlong chunk payload')
        result.append(dict(start=start, end=stop, kind=kind, version=version))
        start = stop
    require(start == end, 'Unexplained chunk tail')
    return result

def native(data):
    root = chunks(data, 0, len(data))
    require(len(root) == 1 and root[0]['kind'] == 21, 'Expected exactly one native chunk')
    inner = chunks(data, 12, len(data))
    require(len(inner) == 2 and [x['kind'] for x in inner] == [1, 3], 'Native struct/extension shape')
    require(inner[0]['start'] == 12 and inner[1]['end'] - inner[1]['start'] == 12, 'Native extension shape')
    require(len(data) >= 128 and u32(data, 24) == 5, 'Xbox native platform/header')
    namebytes = data[32:64]
    require(b'\0' in namebytes, 'Unterminated native name')
    name = namebytes.split(b'\0', 1)[0].decode('ascii')
    require(name, 'Empty native name')
    w, h = struct.unpack_from('<HH', data, 104)
    require(w > 0 and h > 0 and w & (w - 1) == 0 and h & (h - 1) == 0, 'Power-of-two dimensions')
    require(data[108:112] == bytes([32, 1, 4, 15]), 'Source BC3 one-mip profile')
    payload_size = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16
    require(u32(data, 112) == payload_size, 'BC3 declared size/dimension mismatch')
    require(inner[0]['end'] == 116 + payload_size, 'Native mip stream end mismatch')
    require(len(data) == 128 + payload_size, 'Native length mismatch')
    require(root[0]['version'] == inner[0]['version'] == inner[1]['version'] == 0x0c02ffff, 'Native chunk version')
    return dict(name=name, width=w, height=h, payload_size=payload_size,
                payload_sha256=sha(data[116:116 + payload_size]),
                native_sha256=sha(data), native_bytes=len(data), extension_offset=116 + payload_size)

def dictionary(data, expected_count=73):
    root = chunks(data, 0, len(data))
    require(len(root) == 1 and root[0]['kind'] == 22 and root[0]['version'] == 0x0c02ffff, 'TXD outer framing')
    children = chunks(data, 12, len(data))
    require(len(children) == expected_count + 2, 'TXD child population')
    require(children[0]['kind'] == 1 and children[0]['end'] == 28, 'Dictionary struct')
    require(children[-1]['kind'] == 3 and children[-1]['end'] - children[-1]['start'] == 12, 'Dictionary extension')
    require(u32(data, 24) == expected_count, 'Exact count/device field')
    textures = []
    for index, chunk in enumerate(children[1:-1]):
        require(chunk['kind'] == 21, 'Unexpected dictionary child')
        info = native(data[chunk['start']:chunk['end']])
        textures.append(dict(index=index, **chunk, **info))
    require(len({x['name'] for x in textures}) == expected_count, 'Duplicate texture name')
    require(b''.join(data[x['start']:x['end']] for x in children) == data[12:], 'Structural round trip')
    return children, textures

def check_replacement(source, replacement, name):
    a, b = native(source), native(replacement)
    require(a['name'] == b['name'] == name, 'Replacement name mismatch')
    require((b['width'], b['height']) == (512, 2048), 'Final004 atlas dimensions')
    # Only chunk lengths, height, mip size and compressed pixels may differ.
    for start, end in [(0, 4), (8, 16), (20, 106), (108, 112)]:
        require(source[start:end] == replacement[start:end], 'Protected native header changed')
    require(source[-12:] == replacement[-12:], 'Native extension changed')
    require(replacement[116:116+a['payload_size']] == source[116:116+a['payload_size']], 'Original compressed rows changed')
    return b

def make_plan(source, replacements):
    children, textures = dictionary(source)
    if replacements:
        require(set(replacements) == set(TARGETS), 'Both and only target replacements required')
    by_start = {t['start']: t for t in textures}
    for name, index in TARGETS.items():
        require(textures[index]['name'] == name, 'Source target identity/order mismatch')
    spans = []
    offset = 12
    for child in children:
        old = source[child['start']:child['end']]
        item = by_start.get(child['start'])
        name = item['name'] if item else None
        after = replacements.get(name, old)
        changed = name in replacements
        if changed:
            check_replacement(old, after, name)
        spans.append(dict(source_offset=child['start'], source_size=len(old),
                          output_offset=offset, output_size=len(after),
                          name=name, mode='replace_native' if changed else 'copy_source',
                          source_sha256=sha(old), output_sha256=sha(after)))
        offset += len(after)
    require(offset - 12 < 0x80000000, 'Dictionary signed size overflow')
    header = source[:4] + struct.pack('<I', offset - 12) + source[8:12]
    return [dict(source_offset=0, source_size=12, output_offset=0, output_size=12,
                 name=None, mode='root_length', source_sha256=sha(source[:12]), output_sha256=sha(header),
                 before_hex=source[:12].hex(), after_hex=header.hex())] + spans

def assemble(source, replacements, plan):
    src_cursor = out_cursor = 0
    result = bytearray()
    for span in plan:
        require(span['source_offset'] == src_cursor and span['output_offset'] == out_cursor, 'Plan gap/overlap/order')
        size, count = span['source_size'], span['output_size']
        require(size > 0 and count > 0 and src_cursor + size <= len(source), 'Plan input bounds')
        before = source[src_cursor:src_cursor + size]
        require(sha(before) == span['source_sha256'], 'Plan source identity')
        if span['mode'] == 'copy_source':
            data = before
        elif span['mode'] == 'root_length':
            require(src_cursor == 0 and before.hex() == span['before_hex'], 'Plan header identity')
            data = bytes.fromhex(span['after_hex'])
        elif span['mode'] == 'replace_native':
            require(span['name'] in TARGETS, 'Plan unauthorized writer')
            data = replacements[span['name']]
        else:
            raise ValueError('Unknown plan writer')
        require(len(data) == count and sha(data) == span['output_sha256'], 'Plan output identity')
        result.extend(data)
        src_cursor += size
        out_cursor += count
    require(src_cursor == len(source) and out_cursor == len(result), 'Unexplained final bytes')
    result = bytes(result)
    verify_plan(source, result, replacements, plan)
    return result

def verify_plan(source, result, replacements, plan):
    require(plan == make_plan(source, replacements), 'Plan not independently derived from immutable source')
    oldchildren, oldtex = dictionary(source)
    newchildren, newtex = dictionary(result)
    require([x['name'] for x in oldtex] == [x['name'] for x in newtex], 'Texture order changed')
    require(source[:4] + source[8:12] == result[:4] + result[8:12], 'Protected root bytes')
    rebuilt = bytearray(source[:12])
    for before, after, span in zip(oldchildren, newchildren, plan[1:]):
        a = source[before['start']:before['end']]
        b = result[after['start']:after['end']]
        require(span['source_offset'] == before['start'] and span['output_offset'] == after['start'], 'Plan structural offsets')
        require(len(b) == span['output_size'] and sha(b) == span['output_sha256'], 'Final plan bytes')
        expected = replacements[span['name']] if span['mode'] == 'replace_native' else a
        require(b == expected, 'Unexplained final difference')
        rebuilt.extend(a)
    require(bytes(rebuilt) == source, 'Source structural inverse')
    require(result[:12] == bytes.fromhex(plan[0]['after_hex']), 'Unexplained root difference')

def abc(data):
    require(len(data) >= 28, 'ABC header')
    n = u32(data, 24)
    require(1 <= n <= 65537 and len(data) == 28 + 24 * n, 'ABC exact record extent')
    rows = [data[28 + 24*i:52 + 24*i] for i in range(n)]
    codes = [struct.unpack_from('<H', row, 22)[0] for row in rows[1:]]
    require(codes == sorted(set(codes)), 'ABC duplicate/unsorted codepoints')
    require(struct.unpack_from('<HH', data, 20) == (min(codes), max(codes)), 'ABC min/max')
    for row in rows:
        uv = struct.unpack_from('<4f', row)
        require(all(math.isfinite(v) and 0 <= v <= 1 for v in uv), 'ABC invalid UV')
        require(uv[0] < uv[2] and uv[1] < uv[3], 'ABC empty UV')
    return rows, dict(zip(codes, rows[1:]))

def validate_font(family, assets, manifest, original_native):
    name = 'fe_font_' + family
    rows, codes = abc(assets[name + '.abc'])
    ninfo = check_replacement(original_native, assets[name + '.native_texture.bin'], name)
    child, tex = dictionary(assets[name + '.txd'], 1)
    require(tex[0]['name'] == name, 'Standalone dictionary wrong family')
    require(assets[name + '.txd'][tex[0]['start']:tex[0]['end']] == assets[name + '.native_texture.bin'], 'Standalone/native mismatch')
    require(assets['atlas.bc3'] == assets[name + '.native_texture.bin'][116:-12], 'Atlas/native mismatch')
    data = assets[name + '.abc']
    w, h = u32(data, 8), u32(data, 12)
    require((w, h) == (ninfo['width'], ninfo['height']), 'ABC/native dimensions')
    glyphmap = json.loads(assets['glyph_map.json'])
    mapped = {g['codepoint']: g for g in glyphmap}
    require(len(mapped) == len(glyphmap) and set(codes) == set(range(32, 256)) | set(mapped), 'ABC/glyph-map population mismatch')
    sourcepath = f'work/{family}_expanded_candidate_003/assets'
    previous_abc = (ROOT/sourcepath/(name+'.abc')).read_bytes()
    previous_map = json.loads((ROOT/sourcepath/'glyph_map.json').read_text(encoding='utf-8'))
    priorrows, priorcodes = abc(previous_abc)
    require(rows[0] == priorrows[0] and data[:20] == previous_abc[:20], 'Inherited fallback/header mismatch')
    require(all(codes.get(c) == row for c, row in priorcodes.items()), 'Inherited003 record mismatch')
    require(all(mapped.get(g['codepoint']) == g for g in previous_map), 'Inherited003 glyph map changed')
    added = sorted(set(codes) - set(priorcodes))
    require(added == sorted(manifest['coverage']['new_codepoints']), 'Manifest/ABC new codepoint mismatch')
    require(len(rows) == (937 if family == 'simple' else 553), 'Final004 record population')
    require(len(added) == (20 if family == 'simple' else 41), 'Final004 additions')
    require(manifest['profile']['atlas'] == [w, h] and manifest['coverage']['missing_after'] == 0, 'Manifest profile/coverage')
    allocations = []
    supports = []
    for cp, g in mapped.items():
        require(g['character'] == chr(cp), 'Glyph character/codepoint mismatch')
        x, y, width, height = g['allocation']
        require(0 <= x < x+width <= w and 0 <= y < y+height <= h, 'Glyph allocation bounds')
        for a, b, c, d in allocations:
            require(x+width <= a or a+c <= x or y+height <= b or b+d <= y, 'Glyph allocation overlap')
        allocations.append((x, y, width, height))
        uv = struct.unpack_from('<4f', codes[cp])
        # Actual sampler coordinates are W*U / H*V. Never infer them as (W-1)*U.
        sx, sy, ex, ey = [uv[0]*w, uv[1]*h, uv[2]*w, uv[3]*h]
        support = [max(0, math.floor(sx-.5)), max(0, math.floor(sy-.5)), min(w, math.floor(ex-.5)+2), min(h, math.floor(ey-.5)+2)]
        require(support[0] < support[2] and support[1] < support[3], 'Empty actual sampling support')
        if cp in added:
            gx, gy, gw, gh = g['sample']
            expected = struct.pack('<4f', gx/(w-1), gy/(h-1), (gx+gw-1)/(w-1), (gy+gh-1)/(h-1))
            require(codes[cp][:16] == expected, 'New ABC/map UV profile mismatch')
        supports.append(dict(codepoint=cp, pixel_endpoints_WU_HV=[sx, sy, ex, ey], linear_support=support))
    return dict(records=len(rows), appended_map_cells=len(mapped), additions=len(added),
                native=ninfo, abc_sha256=sha(data), abc_bytes=len(data), actual_sampling_supports=supports)

def bind_source():
    source = checked(SOURCE, SOURCE_SHA)
    group = checked('extracted/disc/global_en.group', GROUP_SHA)
    count = u32(group, 0x220)
    found = []
    for i in range(count):
        off = 0x22c + 28*i
        ns = off + u32(group, off+4)
        name = group[ns:group.index(0, ns, u32(group, 4))].decode('ascii')
        if name == 'global_en.txd':
            start, size = u32(group, off+8)*2048, u32(group, off+12)
            require(group[start:start+size] == source, 'Immutable group/source TXD binding')
            found.append(dict(member_index=i, record_offset=off, offset=start, size=size))
    require(len(found) == 1, 'Source member identity count')
    return source, found[0]

def build(binding):
    require(binding['status'] == 'FINAL004_INPUTS_INDEPENDENTLY_REVIEWED', 'Independent review gate not satisfied')
    inputs = binding['inputs']
    require(inputs.get(SOURCE) == SOURCE_SHA, 'Source binding missing')
    data = {p: checked(p, h) for p, h in inputs.items()}
    source, group_binding = bind_source()
    _, tex = dictionary(source)
    by_name = {t['name']: source[t['start']:t['end']] for t in tex}
    replacements = {}
    outputs = {}
    fonts = {}
    for family in ('ornate', 'simple'):
        rec = binding['families'][family]
        manifest = json.loads(data[rec['manifest_path']])
        require(manifest['candidate_id'] == family+'_expanded_candidate_004', 'Wrong final font manifest')
        require(manifest['runtime_verified'] is False and manifest['distribution_eligible'] is False, 'Font claim changed')
        require(inputs.get(manifest['audit_path']) == manifest['audit_sha256'] and inputs.get(manifest['catalog_path']) == manifest['catalog_sha256'], 'Font audit/catalog binding')
        assets = {}
        for name in ('fe_font_'+family+'.abc', 'fe_font_'+family+'.txd', 'fe_font_'+family+'.native_texture.bin', 'atlas.bc3', 'glyph_map.json'):
            path = rec['asset_dir']+'/'+name
            assets[name] = data[path]
            require(sha(assets[name]) == manifest['payload_hashes'][name] and len(assets[name]) == manifest['payload_sizes'][name], 'Font manifest payload mismatch')
        review_bytes = data[rec['independent_review_path']]
        review = json.loads(review_bytes)
        require(review['status'].startswith('PASS'), 'Font independent review failed/pending')
        # Review must identify the exact final manifest, rather than a prior candidate.
        require(inputs[rec['manifest_path']].encode('ascii') in review_bytes, 'Review does not bind final manifest')
        fonts[family] = validate_font(family, assets, manifest, by_name['fe_font_'+family])
        replacements['fe_font_'+family] = assets['fe_font_'+family+'.native_texture.bin']
        outputs['fe_font_'+family+'.abc'] = assets['fe_font_'+family+'.abc']
    plan = make_plan(source, replacements)
    result = assemble(source, replacements, plan)
    outputs['global_en.txd'] = result
    roundtrip = assemble(source, {}, make_plan(source, {}))
    require(roundtrip == source, 'Unchanged dictionary reconstruction failed')
    # A second independent placement iteration must reproduce the exact bytes.
    require(assemble(source, replacements, make_plan(source, replacements)) == result, 'Nondeterministic dictionary assembly')
    old_native_bytes = sum(native(by_name[name])['payload_size'] for name in TARGETS)
    new_native_bytes = sum(native(replacements[name])['payload_size'] for name in TARGETS)
    delta = new_native_bytes - old_native_bytes
    report = dict(candidate_id='expanded_font_dictionary_004', status='PASS_STATIC_DEVELOPMENT_ONLY',
                  runtime_status='NOT_VERIFIED', runtime_verified=False, distribution_eligible=False,
                  human_approval=False, selected_for_game_build=False,
                  glyph_supply_scope=['FONT_SIMPLE final004', 'FONT_ORNATE final004'],
                  excluded_font_families=['FONT_SYSTEM', 'FONT_NUMBER'],
                  audit014_system_warning_records_not_supported_by_this_option=6,
                  text_reinserted=False, all667_known_routes_supported=False,
                  source_path=SOURCE, source_sha256=SOURCE_SHA, source_group_binding=group_binding,
                  source_bytes=len(source), output_bytes=len(result), growth_bytes=len(result)-len(source),
                  texture_count=73, replaced_textures=2, byte_identical_non_target_textures=71,
                  mapping={name:dict(texture_index=index, abc_name=name+'.abc') for name,index in TARGETS.items()},
                  inputs=inputs, input_binding_sha256=sha(js(binding)),
                  producer_sha256=sha(Path(__file__).read_bytes()),
                  verifier_sha256=sha(Path(__file__).with_name('verify_dictionary.py').read_bytes()),
                  payload_hashes={n:sha(b) for n,b in outputs.items()}, payload_sizes={n:len(b) for n,b in outputs.items()},
                  fonts=fonts, write_plan=plan, unchanged_roundtrip_sha256=sha(roundtrip),
                  checks=['Full73 dictionary preserves texture order and names', 'All75 children fully consumed; 73 native one-mip readers exhaust exact structs',
                          '71 non-target native chunks and non-native children byte-identical', 'Every final output span explained; no gap/overlap/tail',
                          'Both ABC files bind exact reviewed glyph-map/native sources and inherited003 rows', 'Full source structural inverse',
                          'Second in-memory assembly byte-identical', 'Separate ABC files only; no JAM or ISO produced'],
                  size_and_allocation_model=dict(source_dictionary_bytes=len(source), output_dictionary_bytes=len(result),
                      dictionary_staging_2048_aligned_source=(len(source)+2047)//2048*2048,
                      dictionary_staging_2048_aligned_output=(len(result)+2047)//2048*2048,
                      serialized_and_staging_delta_bytes=len(result)-len(source),
                      target_bc3_source_bytes=old_native_bytes, target_bc3_output_bytes=new_native_bytes,
                      target_bc3_payload_delta_bytes=delta, resource_header_bytes_per_texture=20, resource_header_delta_bytes=0,
                      conditional_staging_plus_compressed_resource_delta_bytes=2*delta,
                      conditional_subtotal_not_peak_memory=True, allocator_overhead_and_fragmentation_unknown=True,
                      actual_2048_gpu_acceptance=False, free_memory_known=False),
                  limits=['Local non-distributable development assets, not a game build or release.',
                          'No runtime language/residency, Xbox2048 upload, memory feasibility, layout, filtering or transition proof.',
                          'Existing frozen source003 native header/format identity preserved; added004 glyph quality is separate reviewer scope.',
                          'Any later JAM build must compactly repack directory-order members and update exact sizes/sectors; standalone TXDs are not dictionaries.'])
    for p,h in inputs.items(): checked(p,h)
    outputs['write_plan.json'] = js(plan)
    outputs['verification.json'] = js(report)
    return outputs, report

def write_create_only(output, files):
    output = output.resolve()
    require(output.is_relative_to((ROOT/'work').resolve()) and output != (ROOT/'work').resolve(), 'Output must be a work child')
    require(not output.exists(), 'Refuse output collision')
    output.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        require(Path(name).name == name, 'Output file name')
        with (output/name).open('xb') as f:
            f.write(data)
        require((output/name).read_bytes() == data, 'Full output readback: '+name)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--binding', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    binding = json.loads((ROOT/args.binding).read_text(encoding='utf-8'))
    files, report = build(binding)
    write_create_only(ROOT/args.output, files)
    print(json.dumps({k:report[k] for k in ('status','output_bytes','growth_bytes','payload_hashes','runtime_status')}))

if __name__ == '__main__':
    main()
