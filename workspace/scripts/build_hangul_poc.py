"""Build development-only Hangul PoC using an immutable-source Expected Write plan."""
import argparse
import base64
from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path
import shutil
import struct
import sys

from PIL import Image, ImageDraw, ImageFont, ImageChops, features
import PIL

ROOT = Path(__file__).resolve().parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


@dataclass(frozen=True)
class Write:
    name: str
    offset: int
    before: bytes
    after: bytes


def validate_plan(plan, length):
    if len({w.name for w in plan}) != len(plan):
        raise ValueError('Duplicate writer ID')
    end = 0
    for w in sorted(plan, key=lambda x: x.offset):
        if not w.before or len(w.before) != len(w.after):
            raise ValueError('Invalid fixed-size write')
        if w.offset < end:
            raise ValueError('Overlapping writers')
        if w.offset < 0 or w.offset + len(w.before) > length:
            raise ValueError('Write out of range')
        end = w.offset + len(w.before)


def apply_bytes(source, plan):
    validate_plan(plan, len(source))
    # Verify all source expectations before applying any write.
    for w in plan:
        if source[w.offset:w.offset + len(w.before)] != w.before:
            raise ValueError('Expected source mismatch: ' + w.name)
    out = bytearray(source)
    for w in plan:
        out[w.offset:w.offset + len(w.after)] = w.after
    return bytes(out)


def lookup_record(records, code):
    lo, hi = 1, len(records) - 1
    while lo <= hi:
        middle = (lo + hi) // 2
        found = struct.unpack_from('<H', records[middle], 22)[0]
        if code == found:
            return records[middle]
        if code < found:
            hi = middle - 1
        else:
            lo = middle + 1
    return records[0]


def read_json(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data)
    if path.read_bytes() != data:
        raise ValueError('Written file readback differs: ' + str(path))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', default='build/poc_hangul_001')
    args = parser.parse_args()
    out = (ROOT / args.output_dir).resolve()
    build_root = (ROOT / 'build').resolve()
    if not out.is_relative_to(build_root) or out == build_root:
        raise ValueError('Output must be a new child of project build/')
    if out.exists():
        raise FileExistsError('Refuse existing output directory: ' + str(out))
    cfg = read_json('workspace/config/poc_hangul_001.json')
    profile = read_json('workspace/config/source_profile.json')
    local = read_json('workspace/config/paths.local.json')
    source = Path(local['source_image'])
    source = source if source.is_absolute() else ROOT / source
    font_path = Path(local['poc_font'])
    if profile['profile_id'] != cfg['source_profile_id']:
        raise ValueError('Source profile mismatch')
    if source.stat().st_size != profile['source']['size_bytes'] or file_sha(source) != profile['source']['sha256']:
        raise ValueError('Source identity mismatch')
    if file_sha(font_path) != cfg['font_sha256']:
        raise ValueError('Font identity mismatch')
    if shutil.disk_usage(build_root).free < source.stat().st_size + 100_000_000:
        raise ValueError('Insufficient free space')
    print('SOURCE_AND_FONT_IDENTITY_PASS', flush=True)

    disc = read_json('work/analysis/disc_inventory.json')
    if disc['source_sha256'] != profile['source']['sha256']:
        raise ValueError('Inventory source mismatch')
    disc_index = {e['path']: e for e in disc['entries'] if e['kind'] == 'file'}
    jam = read_json('work/analysis/jam_containers.json')['containers']
    jam_index = {e['container']: e for e in jam}
    container_names = ('global_en.group', 'front_end_en.group')
    originals = {}
    with source.open('rb') as f:
        for name in container_names:
            b = (ROOT / 'extracted/disc' / name).read_bytes()
            if sha(b) != jam_index[name]['sha256']:
                raise ValueError('Container baseline mismatch')
            item = disc_index[name]
            f.seek(item['offset'])
            if f.read(item['size']) != b:
                raise ValueError('Extract does not match immutable ISO')
            originals[name] = b

    plans = {name: [] for name in container_names}

    def member(container, name):
        items = sorted(jam_index[container]['members'], key=lambda m: m['offset'])
        for i, m in enumerate(items):
            if m['name'] == name:
                end = items[i + 1]['offset'] if i + 1 < len(items) else len(originals[container])
                return m, end - m['offset']
        raise ValueError('Missing member ' + name)

    def add(container, name, offset, after):
        source_bytes = originals[container]
        before = source_bytes[offset:offset + len(after)]
        plans[container].append(Write(name, offset, before, after))

    abc_member, abc_capacity = member('global_en.group', 'fe_font_system.abc')
    abc_offset, abc_size = abc_member['offset'], abc_member['size']
    abc = originals['global_en.group'][abc_offset:abc_offset + abc_size]
    count = struct.unpack_from('<I', abc, 24)[0]
    if count != 225 or len(abc) != 28 + 24 * count or abc_size + 24 > abc_capacity:
        raise ValueError('ABC baseline/capacity mismatch')
    records = [abc[28 + 24 * i:28 + 24 * (i + 1)] for i in range(count)]
    old_codes = [struct.unpack_from('<H', r, 22)[0] for r in records[1:]]
    if old_codes != list(range(32, 256)):
        raise ValueError('Unexpected original code coverage')

    font_report = read_json('work/analysis/jam_font_previews.json')
    texture = next(t for t in font_report['textures'] if t['name'] == cfg['target_font'])
    width, height = texture['width'], texture['height']
    if (width, height, texture['xbox_format'], texture['mip_levels']) != (512, 256, 15, 1):
        raise ValueError('Unexpected texture format')
    txd_member, _ = member('global_en.group', 'global_en.txd')
    texture_offset = txd_member['offset'] + texture['pixel_data_offset_in_txd']
    old_pixels = originals['global_en.group'][texture_offset:texture_offset + texture['pixel_data_size']]
    if sha(old_pixels) != texture['pixel_data_sha256']:
        raise ValueError('Texture baseline mismatch')
    original_image = Image.frombytes('RGBA', (width, height), old_pixels, 'bcn', 3)
    x, y, w, h = cfg['glyph_slot']
    if any(v % 4 for v in (x, y, w, h)) or x + w > width or y + h > height:
        raise ValueError('Glyph block alignment/bounds invalid')
    for r in records:
        u0, v0, u1, v1 = struct.unpack_from('<4f', r)
        rect = (round(u0 * 511), round(v0 * 255), round(u1 * 511) + 1, round(v1 * 255) + 1)
        if max(rect[0], x) < min(rect[2], x + w) and max(rect[1], y) < min(rect[3], y + h):
            raise ValueError('New region overlaps an original glyph')
    if original_image.crop((x, y, x + w, y + h)).getchannel('A').getextrema() != (0, 0):
        raise ValueError('Selected blank region is not transparent')

    # Deterministic font conversion, not an artistic modification of source artwork.
    tile = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    font = ImageFont.truetype(str(font_path), cfg['font_size'])
    ImageDraw.Draw(tile).text(tuple(cfg['draw_position']), cfg['glyph'], font=font, fill=(255, 255, 255, 255))
    bbox = tile.getchannel('A').getbbox()
    if not bbox or bbox[0] <= 0 or bbox[1] <= 0 or bbox[2] >= w or bbox[3] >= h:
        raise ValueError('Glyph absent or clipped at slot edges')
    encoded = io.BytesIO()
    tile.save(encoded, format='DDS', pixel_format='DXT5')
    dds = encoded.getvalue()
    if dds[:4] != b'DDS ' or dds[84:88] != b'DXT5':
        raise ValueError('Unexpected DDS encoder output')
    new_blocks = dds[128:]
    if len(new_blocks) != w * h:
        raise ValueError('BC3 block payload length mismatch')
    repeat = io.BytesIO()
    tile.save(repeat, format='DDS', pixel_format='DXT5')
    if repeat.getvalue() != dds:
        raise ValueError('Non-deterministic block encoding')
    for row in range(h // 4):
        block_offset = ((y // 4 + row) * (width // 4) + x // 4) * 16
        start = row * (w // 4) * 16
        after = new_blocks[start:start + (w // 4) * 16]
        add('global_en.group', 'glyph-bc3-row-' + str(row), texture_offset + block_offset, after)

    code = cfg['codepoint']
    if cfg['glyph'] != chr(code) or code <= max(old_codes) or code > 0xFFFF:
        raise ValueError('New glyph code must append to uint16 sorted table')
    rec = struct.pack('<4f3hH', x / 511, y / 255, (x + w - 1) / 511, (y + h - 1) / 255, *cfg['abc_metrics'], code)
    if cfg['abc_metrics'][1] != w - 2:
        raise ValueError('Glyph UV and sprite-width convention disagree')
    add('global_en.group', 'abc-last-code', abc_offset + 22, struct.pack('<H', code))
    add('global_en.group', 'abc-record-count', abc_offset + 24, struct.pack('<I', count + 1))
    add('global_en.group', 'abc-appended-record', abc_offset + abc_size, rec)
    add('global_en.group', 'abc-member-size', abc_member['record_offset'] + 12, struct.pack('<I', abc_size + 24))

    string_member, _ = member('global_en.group', 'strings.inf')
    string_offset, string_size = string_member['offset'], string_member['size']
    string_data = originals['global_en.group'][string_offset:string_offset + string_size]
    old_line = (cfg['target_key'] + ' = "' + cfg['expected_text'] + '"').encode('utf-16le')
    if string_data.count(old_line) != 1:
        raise ValueError('Target string is not uniquely identified')
    old_value, new_value = cfg['expected_text'].encode('utf-16le'), cfg['poc_text'].encode('utf-16le')
    if len(old_value) != len(new_value):
        raise ValueError('PoC string must preserve UTF-16 byte length')
    value_position = string_data.index(old_line) + len((cfg['target_key'] + ' = "').encode('utf-16le'))
    add('global_en.group', 'title-mixed-test-text', string_offset + value_position, new_value)

    for screen in cfg['target_screens']:
        m, capacity = member('front_end_en.group', screen)
        original = originals['front_end_en.group'][m['offset']:m['offset'] + m['size']]
        old = b'<STATIC text="IDS_ATTRACT_BUTTON"'
        new = b'<STATIC textstyle="STYLE_SYSTEM" text="IDS_ATTRACT_BUTTON"'
        if original.count(old) != 1 or b'filename="video\\kfc_logo"' not in original:
            raise ValueError('Unexpected title-screen baseline')
        patched = original.replace(old, new)
        if len(patched) > capacity:
            raise ValueError('Title-screen member exceeds its original allocation')
        add('front_end_en.group', screen + '-system-style', m['offset'], patched)
        add('front_end_en.group', screen + '-member-size', m['record_offset'] + 12, struct.pack('<I', len(patched)))

    patched_containers = {name: apply_bytes(originals[name], plans[name]) for name in container_names}
    patched_global = patched_containers['global_en.group']
    final_abc = patched_global[abc_offset:abc_offset + abc_size + 24]
    if final_abc[28:abc_size] != abc[28:]:
        raise ValueError('An original ABC record changed')
    new_records = [final_abc[28 + i * 24:28 + (i + 1) * 24] for i in range(count + 1)]
    if [struct.unpack_from('<H', r, 22)[0] for r in new_records[1:]] != old_codes + [code]:
        raise ValueError('New code table is not unique and sorted')
    for old_code in old_codes:
        if lookup_record(records, old_code) != lookup_record(new_records, old_code):
            raise ValueError('Original glyph lookup changed')
    for missing in (0, 1, 31, 256, 43999, 44033, 65535):
        if lookup_record(new_records, missing) != records[0]:
            raise ValueError('Fallback regression')
    if lookup_record(new_records, code) != rec:
        raise ValueError('Hangul lookup does not resolve the new record')
    final_pixels = patched_global[texture_offset:texture_offset + len(old_pixels)]
    decoded = Image.frombytes('RGBA', (width, height), final_pixels, 'bcn', 3)
    diff = ImageChops.difference(original_image, decoded)
    # Inspect all RGBA channels independently; Image.getbbox() on RGBA can hide RGB-only differences.
    for channel in diff.split():
        outside = channel.copy()
        outside.paste(0, (x, y, x + w, y + h))
        if outside.getbbox():
            raise ValueError('Decoded pixels changed outside the glyph block allowlist')
    if not decoded.crop((x, y, x + w, y + h)).getchannel('A').getbbox():
        raise ValueError('Compressed glyph is invisible')
    for ch in cfg['poc_text']:
        if ord(ch) not in old_codes + [code]:
            raise ValueError('Unmapped PoC character: ' + repr(ch))

    iso_plan = []
    for name in container_names:
        base = disc_index[name]['offset']
        for w0 in plans[name]:
            iso_plan.append(Write(name + ':' + w0.name, base + w0.offset, w0.before, w0.after))
    iso_plan.sort(key=lambda q: q.offset)
    validate_plan(iso_plan, source.stat().st_size)
    with source.open('rb') as f:
        for item in iso_plan:
            f.seek(item.offset)
            if f.read(len(item.before)) != item.before:
                raise ValueError('Final ISO expected-source mismatch')
    print('CONTAINER_GLYPH_LOOKUP_AND_PROTECTED_PIXELS_PASS', flush=True)

    out.mkdir(parents=True)
    for name, data in patched_containers.items():
        write_new(out / 'assets' / name, data)
    decoded.save(out / 'font_system_poc_preview.png')
    decoded.crop((x, y, x + w, y + h)).save(out / 'glyph_ga_poc_preview.png')
    write_new(out / 'assets/fe_font_system.abc', final_abc)
    write_new(out / 'assets/strings.inf', patched_global[string_offset:string_offset + string_size])
    plan_json = dict(poc_id=cfg['poc_id'],source_sha256=profile['source']['sha256'],source_size=source.stat().st_size,output_size=source.stat().st_size,writes=[dict(writer=i.name,iso_offset=i.offset,size=len(i.before),before_sha256=sha(i.before),before_base64=base64.b64encode(i.before).decode(),after_sha256=sha(i.after),after_base64=base64.b64encode(i.after).decode()) for i in iso_plan])
    write_new(out / 'expected_writes.json', (json.dumps(plan_json,ensure_ascii=False,indent=2)+'\n').encode())

    temp = out / 'KungFuChaos_HangulGlyph_PoC_001.iso.partial'
    final = out / 'KungFuChaos_HangulGlyph_PoC_001.iso'
    digest = hashlib.sha256()
    source_digest = hashlib.sha256()
    block_size = 8 * 1024 * 1024
    print('BUILDING_ISOLATED_ISO', flush=True)
    with source.open('rb') as src, temp.open('xb') as dst:
        pos = 0
        while block := src.read(block_size):
            source_digest.update(block)
            patched = bytearray(block)
            for item in iso_plan:
                a, z = max(pos,item.offset), min(pos+len(block),item.offset+len(item.after))
                if a < z:
                    if block[a-pos:z-pos] != item.before[a-item.offset:z-item.offset]:
                        raise ValueError('Source changed during build')
                    patched[a-pos:z-pos] = item.after[a-item.offset:z-item.offset]
            dst.write(patched)
            digest.update(patched)
            pos += len(block)
    if source_digest.hexdigest() != profile['source']['sha256'] or pos != profile['source']['size_bytes']:
        raise ValueError('Source identity changed during build; partial artifact not promoted')

    changed_bytes = 0
    with source.open('rb') as src, temp.open('rb') as dst:
        pos = 0
        while original := src.read(block_size):
            actual = dst.read(len(original))
            expected = bytearray(original)
            for item in iso_plan:
                a,z = max(pos,item.offset),min(pos+len(original),item.offset+len(item.after))
                if a < z:
                    expected[a-pos:z-pos] = item.after[a-item.offset:z-item.offset]
                    changed_bytes += sum(a1 != b1 for a1,b1 in zip(original[a-pos:z-pos],item.after[a-item.offset:z-item.offset]))
            if actual != expected:
                raise ValueError('Unexplained final difference or missing planned write')
            pos += len(original)
        if dst.read(1) or pos != temp.stat().st_size:
            raise ValueError('Unexpected final length')
    if file_sha(temp) != digest.hexdigest():
        raise ValueError('Final ISO hash differs from build stream')
    temp.rename(final)
    report=dict(poc_id=cfg['poc_id'],status='STATIC_PASS_RUNTIME_NOT_RUN',source_sha256=profile['source']['sha256'],output_sha256=digest.hexdigest(),output_size=final.stat().st_size,write_count=len(iso_plan),changed_bytes=changed_bytes,source_unchanged=True,complete_final_diff_verified=True,original_abc_records_unchanged=count,original_codes_lookup_regression=224,new_code=code,new_record_count=count+1,fallback_tests=7,protected_pixels_outside_slot_unchanged=True,glyph_slot=cfg['glyph_slot'],glyph_metrics=cfg['abc_metrics'],glyph_ink_bbox=list(bbox),mixed_text=cfg['poc_text'],title_video_unchanged=True,translation_ledger_changed=False,dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2')),font_sha256=cfg['font_sha256'],runtime='NOT_RUN; launch only after separate coordination',limitations=cfg['limits'])
    write_new(out / 'verification.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__ == '__main__':
    main()
