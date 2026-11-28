"""Add the Hangul syllables the director intro subtitles need to the SIMPLE font.

Base: work/lifeup_added_glyph_001/assets/simple (= SIMPLE inside ISO017, verified by hash).
Reuses the established helpers (allocator, rasterizer, BC3 cell writers) unchanged.
Output: out/glyphs/{fe_font_simple.abc, atlas.bc3, fe_font_simple.native_texture.bin, glyph_map.json, preview.png, report.json}
"""
import sys, json, io, struct
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIFE = ROOT / 'work/lifeup_added_glyph_001'
sys.path.insert(0, str(LIFE))
from helpers import *            # need, sha, records, cp, lookup, support, native, slot_xy, allocate, raster, encode_bc3, writers, apply_writes, png
from decode_rgba import decode_bc3
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

BASE = LIFE / 'assets/simple'
BASE_ABC_SHA = 'f0f78229cbc5262efae1459246716aeddc8a0aae69f929318bb597d4eb6a8941'   # SIMPLE in ISO017
FONT = Path(r'G:\Downloads\Korean Traslate Project\Font\Galmuri11.ttf')
FONT_SHA = '2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
DRAFTS = [ROOT / 'workspace/text/translation' / n for n in ('director_intro_speech_draft_001.json', 'director_speech_draft_002.json', 'director_speech_draft_003.json', 'character_speech_draft_001.json')]


def all_lines():
    out = []
    for p in DRAFTS:
        out += [l for l in json.loads(p.read_bytes())['lines'] if l['ko'].strip()]
    ids = [l['id'] for l in out]
    assert len(ids) == len(set(ids)), 'duplicate ids across drafts'
    return out
P = dict(json.loads((LIFE / 'profiles.json').read_bytes())['simple'])
OUT = HERE / 'out/glyphs'


def main():
    oldabc = checked(BASE / 'fe_font_simple.abc', BASE_ABC_SHA)
    fb = checked(FONT, FONT_SHA)
    old = records(oldabc)
    have = {cp(r) for r in old}
    text = ''.join(l['ko'] for l in all_lines())
    codes = sorted({ord(c) for c in text if ord(c) not in have and c != '\n'})
    need(all(0xAC00 <= c <= 0xD7A3 for c in codes), 'Non-Hangul missing: ' + ''.join(chr(c) for c in codes if not 0xAC00 <= c <= 0xD7A3))
    with TTFont(io.BytesIO(fb)) as tt:
        cmap = tt.getBestCmap()
    gm = json.loads((BASE / 'glyph_map.json').read_bytes())
    p = dict(P, prior_slots=[g['slot'] for g in gm], delta=len(codes))
    slots, reserved, free = allocate(p, old)
    p['protected_slots'] = [g['slot'] for g in reserved]
    src = (BASE / 'atlas.bc3').read_bytes()
    before = Image.frombytes('RGBA', (512, 2048), src, 'bcn', 3)
    need(before.tobytes() == decode_bc3(src, 512, 2048), 'Source decode')
    font = ImageFont.truetype(io.BytesIO(fb), p['size'])
    new, newmap, ws, tiles = [], [], [], []
    for c, s in zip(codes, slots):
        x, y = slot_xy(p, s); w, h = p['cw'], p['ch']
        need(before.crop((x, y, x + w, y + h)).getchannel('A').getbbox() is None, 'Nonempty allocation')
        tile, box = raster(font, c, cmap, p); tiles.append(tile)
        new.append(struct.pack('<4f3hH', x / 511, y / 2047, (x + w - 1) / 511, (y + p['sh'] - 1) / 2047, 0, w - 2, w - 2, c))
        newmap.append(dict(codepoint=c, character=chr(c), slot=s, allocation=[x, y, w, h], sample=[x, y, w, p['sh']], ink_bbox=box, cmap_glyph=cmap[c], provenance='director_subtitle_iso019_001'))
        ws.extend(writers(src, p, s, encode_bc3(tile), c))
    pix = apply_writes(src, ws, p, slots)
    im = Image.frombytes('RGBA', (512, 2048), pix, 'bcn', 3)
    need(im.tobytes() == decode_bc3(pix, 512, 2048), 'Final decode')
    final = [old[0]] + sorted(old[1:] + new, key=cp)
    m = {cp(r): r for r in final[1:]}
    for i, r in enumerate(old):       # every inherited record and its sampled pixels unchanged
        need((final[0] if i == 0 else m[cp(r)]) == r, 'Old ABC mutation')
        box = support(r); need(before.crop(box).tobytes() == im.crop(box).tobytes(), 'Old sampled RGBA mutation')
    errs = []
    for g, t in zip(newmap, tiles):
        x, y, w, h = g['allocation']; a = t.getchannel('A').tobytes(); b = im.crop((x, y, x + w, y + h)).getchannel('A').tobytes()
        need(all(bool(v) == bool(z) for v, z in zip(a, b)), 'Ink loss'); e = max(abs(v - z) for v, z in zip(a, b)); need(e <= 64, 'Alpha error'); errs.append(e)
    for c in range(65536):
        try: got = lookup(final, c)
        except ValueError: got = None
        need(got == m.get(c), 'Lookup equivalence')
    hdr = bytearray(oldabc[:28]); struct.pack_into('<H', hdr, 22, max(m)); struct.pack_into('<I', hdr, 24, len(final))
    abc = bytes(hdr) + b''.join(final)
    need(records(abc) == final and abc[:22] == oldabc[:22], 'ABC serialization')
    ns = (BASE / 'fe_font_simple.native_texture.bin').read_bytes(); need(native(ns, 'simple') == src, 'Native source')
    nt = ns[:116] + pix + ns[-12:]; need(native(nt, 'simple') == pix, 'Native final')
    # every line rendered with the final ABC: no missing glyph
    for c in {ord(c) for c in text if c != '\n'}: lookup(final, c)
    # preview: new glyphs (decoded from BC3) enlarged
    chart = Image.new('RGB', (40 + 64 * min(len(codes), 12), 40 + 100 * ((len(codes) + 11) // 12)), '#f0f0f0'); d = ImageDraw.Draw(chart)
    for i, g in enumerate(newmap):
        x, y, w, h = g['allocation']; t = im.crop((x, y, x + w, y + h)).getchannel('A').resize((w * 2, h * 2), Image.Resampling.NEAREST)
        cx, cy = 20 + 64 * (i % 12), 20 + 100 * (i // 12); chart.paste((10, 10, 10), (cx, cy), t); d.text((cx, cy + 62), 'U+%04X' % g['codepoint'], fill='black')
    OUT.mkdir(parents=True, exist_ok=False)
    files = {'fe_font_simple.abc': abc, 'atlas.bc3': pix, 'fe_font_simple.native_texture.bin': nt,
             'glyph_map.json': (json.dumps(gm + newmap, ensure_ascii=False, indent=1) + '\n').encode(), 'preview.png': png(chart)}
    rep = dict(base_abc_sha256=BASE_ABC_SHA, font_sha256=FONT_SHA, added=''.join(map(chr, codes)), added_count=len(codes), slots=slots,
               records=f'{len(old)} -> {len(final)}', remaining_safe_slots=free, max_alpha_error=max(errs), abc_size=len(abc),
               outputs={k: sha(v) for k, v in files.items()})
    files['report.json'] = (json.dumps(rep, ensure_ascii=False, indent=1) + '\n').encode()
    for k, v in files.items():
        (OUT / k).write_bytes(v); need((OUT / k).read_bytes() == v, 'Readback ' + k)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
