"""Isolated static UI font candidate. Never writes TXD/JAM containers or an ISO."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys

import PIL
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
INPUTS = {
    'workspace/text/translation/ui_title_menu_draft_001.json': '7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f',
    'extracted/jam/global_en/fe_font_system.abc': 'd328881b3c83f849da9de93d194a6872314ad976502c35ba1ffca3799bcaaf7d',
    'extracted/jam/global_en/global_en.txd': '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194',
}
FONT = ROOT.parents[1] / 'Font/Galmuri11.ttf'
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
NATIVE_OFFSET, NATIVE_LENGTH = 913308, 131200


def sha(b):
    return hashlib.sha256(b).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(path, expected):
    data = path.read_bytes()
    require(sha(data) == expected, 'Input identity mismatch: ' + str(path))
    return data


def records(abc):
    count = struct.unpack_from('<I', abc, 24)[0]
    require(len(abc) == 28 + count * 24, 'ABC count/size mismatch')
    return [abc[28+i*24:52+i*24] for i in range(count)]


def code(r):
    return struct.unpack_from('<H', r, 22)[0]


def lookup(rs, c):
    lo, hi = 1, len(rs)-1
    while lo <= hi:
        mid = (lo+hi)//2
        if code(rs[mid]) == c:
            return rs[mid]
        if c < code(rs[mid]):
            hi = mid-1
        else:
            lo = mid+1
    return rs[0]


def rect(r, height):
    u0, v0, u1, v1 = struct.unpack_from('<4f', r)
    return (round(u0*511), round(v0*(height-1)), round(u1*511)+1, round(v1*(height-1))+1)


def bc3(image):
    b = io.BytesIO()
    image.save(b, format='DDS', pixel_format='DXT5')
    data = b.getvalue()
    require(data[:4] == b'DDS ' and data[84:88] == b'DXT5', 'Unexpected encoder format')
    require(len(data) == 128 + image.width*image.height, 'BC3 payload length')
    return data[128:]


def derive_codes(draft):
    require(len(draft['entries']) == 21, 'Draft scope changed')
    require(all(not e['selected_for_build'] and not e['distribution_eligible'] and e['human_approval'] == 'not_received' for e in draft['entries']), 'Draft approval policy changed')
    needed = sorted({ord(c) for e in draft['entries'] for c in e['draft_text']})
    additions = [c for c in needed if c not in range(32, 256)]
    require(len(additions) == 118 and sum(0xAC00 <= c <= 0xD7A3 for c in additions) == 116, 'Repertoire changed')
    require([c for c in additions if not 0xAC00 <= c <= 0xD7A3] == [0x2018, 0x2019], 'Unexpected non-Hangul additions')
    return needed, additions


def build_data():
    inputs = {p: checked(ROOT/p, h) for p, h in INPUTS.items()}
    font_bytes = checked(FONT, FONT_SHA)
    draft = json.loads(inputs['workspace/text/translation/ui_title_menu_draft_001.json'])
    needed, additions = derive_codes(draft)
    with TTFont(io.BytesIO(font_bytes)) as tt:
        cmap = tt.getBestCmap()
        require(all(c in cmap and cmap[c] != '.notdef' for c in additions), 'Missing source font CMAP glyph')
        license_text = '\n'.join(n.toUnicode() for n in tt['name'].names if n.nameID in (0, 13, 14) and n.platformID in (0, 3))
        require('OFL' in license_text or 'Open Font License' in license_text, 'Font license metadata absent')
    abc = inputs['extracted/jam/global_en/fe_font_system.abc']
    old = records(abc)
    require(len(old) == 225 and [code(r) for r in old[1:]] == list(range(32, 256)), 'Original code range')
    require(struct.unpack_from('<3I', abc, 4) == (26, 512, 256), 'ABC original dimensions/line height')
    txd = inputs['extracted/jam/global_en/global_en.txd']
    native = txd[NATIVE_OFFSET:NATIVE_OFFSET+NATIVE_LENGTH]
    require(struct.unpack_from('<2I', native) == (21, NATIVE_LENGTH-12), 'Native chunk length')
    require(struct.unpack_from('<2I', native, 12) == (1, 131164), 'Struct chunk length')
    require(struct.unpack_from('<I', native, 24)[0] == 5, 'Platform must be Xbox native')
    require(struct.unpack_from('<IHHHHBBBBI', native, 96) == (1280, 1, 0, 512, 256, 32, 1, 4, 15, 131072), 'Texture header mismatch')
    original_blocks = native[116:116+131072]
    require(sha(original_blocks) == 'f86051ca64d7886bacfb2038817760bfdab214f70fc66e92b111a3d403e3de95', 'Original blocks mismatch')
    tail = native[116+131072:]
    require(len(tail) == 12 and struct.unpack_from('<2I', tail) == (3, 0), 'Unexpected native extension')
    original_image = Image.frombytes('RGBA', (512, 256), original_blocks, 'bcn', 3)
    lower = Image.new('RGBA', (512, 256), (255, 255, 255, 0))
    font = ImageFont.truetype(io.BytesIO(font_bytes), 16)
    glyphs, new = [], []
    capacity = (512//20)*(256//28)
    require(len(additions) <= capacity, 'Lower-half slot capacity exceeded')
    for i, c in enumerate(additions):
        x, y = (i%25)*20, (i//25)*28
        tile = Image.new('RGBA', (20, 28), (255, 255, 255, 0))
        ImageDraw.Draw(tile).text((2, 5), chr(c), font=font, fill=(255, 255, 255, 255))
        box = tile.getchannel('A').getbbox()
        require(box and box[0] > 0 and box[1] > 0 and box[2] < 20 and box[3] < 28, 'Empty/clipped glyph U+%04X' % c)
        lower.paste(tile, (x, y))
        new.append(struct.pack('<4f3hH', x/511, (y+256)/511, (x+19)/511, (y+283)/511, 0, 18, 18, c))
        glyphs.append(dict(codepoint=c, character=chr(c), cell=[x, y+256, 20, 28], ink_bbox=list(box)))
    lower_blocks = bc3(lower)
    require(lower_blocks == bc3(lower), 'Encoder non-determinism')
    pixels = original_blocks + lower_blocks
    image = Image.frombytes('RGBA', (512, 512), pixels, 'bcn', 3)
    require(image.crop((0, 0, 512, 256)).tobytes() == original_image.tobytes(), 'Original top-half pixels changed')
    modified = []
    for r in old:
        r2 = bytearray(r)
        for off in (4, 12):
            struct.pack_into('<f', r2, off, struct.unpack_from('<f', r, off)[0]*255/511)
        r2 = bytes(r2)
        require(r2[:4] == r[:4] and r2[8:12] == r[8:12] and r2[16:] == r[16:], 'Original U/metrics/code changed')
        require(rect(r, 256) == rect(r2, 512), 'Original crop coordinates changed')
        require(original_image.crop(rect(r, 256)).tobytes() == image.crop(rect(r2, 512)).tobytes(), 'Original glyph crop changed')
        modified.append(r2)
    all_records = modified + new
    for r in all_records:
        x0,y0,x1,y1 = rect(r, 512)
        require(0 <= x0 < x1 <= 512 and 0 <= y0 < y1 <= 512, 'ABC UV out of bounds')
    require([code(r) for r in all_records[1:]] == sorted(set(code(r) for r in all_records[1:])), 'Unsorted or duplicate code')
    expected = {code(r): r for r in all_records[1:]}
    for c in range(65536):
        require(lookup(all_records, c) == expected.get(c, all_records[0]), 'Lookup/fallback regression')
    require(all(c in expected for c in needed), 'Draft glyph coverage failed')
    for r in new:
        require(image.crop(rect(r,512)).getchannel('A').getbbox(), 'Compressed glyph invisible')
    header = bytearray(abc[:28])
    struct.pack_into('<I', header, 12, 512)
    struct.pack_into('<H', header, 22, max(additions))
    struct.pack_into('<I', header, 24, len(all_records))
    final_abc = bytes(header) + b''.join(all_records)
    tex_header = bytearray(native[:116])
    struct.pack_into('<I', tex_header, 4, NATIVE_LENGTH-12+131072)
    struct.pack_into('<I', tex_header, 16, 92+262144)
    struct.pack_into('<H', tex_header, 106, 512)
    struct.pack_into('<I', tex_header, 112, 262144)
    final_native = bytes(tex_header) + pixels + tail
    require(len(final_native) == struct.unpack_from('<I', final_native, 4)[0]+12, 'Final native length')
    require(struct.unpack_from('<I', final_native, 16)[0] == 92+len(pixels), 'Final struct length')
    require(records(final_abc) == all_records, 'Final ABC serialization')
    png = io.BytesIO(); image.save(png, format='PNG')
    report = dict(status='STATIC_CANDIDATE_ONLY_RUNTIME_NOT_RUN', human_approval='not_received', distribution_eligible=False,
        draft_entries=21, draft_unique_characters=len(needed), new_glyphs=118, hangul=116, curly_quotes=2,
        original_records=225, final_records=343, abc_bytes=len(final_abc), native_texture_chunk_bytes=len(final_native),
        atlas=[512,512], lower_half_capacity=capacity, lower_half_unused_slots=capacity-118,
        original_bc3_bytes_preserved=131072, original_pixel_crops_equal=225, original_metrics_and_codes_preserved=225,
        cmap_coverage=118, compressed_nonempty_glyphs=118, uint16_lookup_checks=65536,
        uv_transform='V * 255 / 511 (float32); U unchanged; ABC header height 256 -> 512',
        texture='standalone RenderWare native texture chunk, NOT a TXD dictionary or JAM container',
        font=dict(name='Galmuri11',version='2.403',size=16,sha256=FONT_SHA,license='SIL OFL 1.1',license_url='https://github.com/quiple/galmuri/blob/main/ofl.md'),
        inputs=INPUTS, dependencies=dict(python=sys.version.split()[0],pillow=PIL.__version__,freetype=features.version('freetype2')),
        limitations=['Unapproved draft repertoire only; not full-corpus capacity proof.', 'No ISO or container repack; ABC 8260 bytes exceeds original 6144-byte allocation.', 'Loader, texture residency, sample filtering, layout and runtime display remain unverified.', 'UV pixel-crop equivalence is static, not proof of GPU sampling equivalence.', 'No original source, production ledger, draft or previous artifact changed.'])
    assets = {'fe_font_system.abc': final_abc, 'fe_font_system.native_texture.bin': final_native, 'atlas.bc3': pixels,
              'atlas_preview.png': png.getvalue(), 'glyph_map.json': (json.dumps(glyphs,ensure_ascii=False,indent=2)+'\n').encode('utf-8')}
    report['outputs'] = {name: dict(bytes=len(data),sha256=sha(data)) for name,data in assets.items()}
    assets['verification.json'] = (json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    # Recheck immutable inputs after rasterization, before any output is written.
    for p,h in INPUTS.items(): checked(ROOT/p,h)
    checked(FONT,FONT_SHA)
    return assets, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', default='work/font_ui_candidate_001')
    args = parser.parse_args()
    out = (ROOT/args.output_dir).resolve()
    require(out.is_relative_to((ROOT/'work').resolve()) and out != (ROOT/'work').resolve(), 'Output must be a new work/ child')
    if out.exists(): raise FileExistsError('Refuse output collision: ' + str(out))
    assets, report = build_data()
    out.mkdir(parents=True, exist_ok=False)
    for name,data in assets.items():
        with (out/name).open('xb') as f: f.write(data)
        require((out/name).read_bytes() == data, 'Output readback mismatch')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
