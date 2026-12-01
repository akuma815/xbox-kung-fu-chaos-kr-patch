"""Build global_en.group for ISO019 = ISO017's global_en.group (014 output) with exactly three member changes:
  strings.inf          + 66 new lines  KEY = "value"  (KEY = speech name, e.g. ang_intro_adv_10), appended at the end
  fe_font_simple.abc   <- out/glyphs (998 -> 1021 records)
  global_en.txd        fe_font_simple native texture payload <- out/glyphs (same size)
Repacked with the established jam005.pack (member order kept, 2048 alignment). Output: out/global_en.group, out/strings.inf
"""
import sys, json, hashlib, struct, importlib.util, re
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = lambda b: hashlib.sha256(b).hexdigest()


def ck(c, m):
    if not c: raise ValueError(m)


s = importlib.util.spec_from_file_location('comp012', ROOT / 'work/integrated_development_image_012/composition.py')
comp = importlib.util.module_from_spec(s); s.loader.exec_module(comp)

BASE = ROOT / 'work/integrated_development_image_014/global_en.group'
BASE_SHA = 'f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15'   # = global_en.group inside ISO017
G = HERE / 'out/glyphs'


def hash129(key):
    h = 0
    for c in key.encode('ascii'):
        h = (h * 129 + (c - 256 if c > 127 else c)) & 0xffffffff
    return h


def main():
    src = BASE.read_bytes(); ck(H(src) == BASE_SHA, 'base group identity')
    prof = comp.profile(src); mem = comp.jam.parse(src, prof)
    inf = mem['strings.inf']['data']; ck(inf[:2] == b'\xff\xfe', 'BOM')
    text = inf[2:].decode('utf-16le'); ck(text.endswith('\r\n'), 'CRLF end')
    keys = [re.match(r'([A-Za-z0-9_]+) += "', l)[1] for l in text.split('\r\n')[1:] if l]
    ck(len(keys) == 1115, 'existing key count')
    lines = json.loads((HERE / 'out/lines.json').read_bytes())
    new = [l['id'] for l in lines]
    ck(len(new) == 1240 and len(set(new)) == 1240 and not set(new) & set(keys), 'new key set')
    # v7 stacked subtitles: kfc_sub_mix = writable buffer (composite UTF-16 text at +0, hook state header at +0x500),
    # kfc_sub_sep = the newline token copied between two lines
    extra = [('kfc_sub_mix', '.' * 720), ('kfc_sub_sep', '\\n')]
    hs = [hash129(k) for k in keys + new + [k for k, _ in extra]]; ck(len(set(hs)) == len(hs), 'key hash collision')
    for l in lines:
        ck('"' not in l['value'] and '\r' not in l['value'] and len(l['id']) < 64, 'value/key grammar ' + l['id'])
    top2 = sorted((len(l['value']) for l in lines), reverse=True)[:2]
    # v9: composite = training instruction (existing IDS_*_SUB text) + 2 voice lines; header 0x80 bytes at +0x500 (v10: +0x78 front-end object, v11: +0x7C flag)
    instr = max(len(m[1]) for m in re.finditer(r'IDS_\w*_SUB\w* += "([^"]*)"', text))
    ck(sum(top2) + instr + 2 * len(extra[1][1]) < 0x500 // 2 - 1 and 0x500 + 0x84 <= 2 * len(extra[0][1]), 'mix buffer capacity')
    add = ''.join(f'{l["id"]} = "{l["value"]}"\r\n' for l in lines) + ''.join(f'{k} = "{v}"\r\n' for k, v in extra)
    newinf = inf + add.encode('utf-16le')
    # glyph assets
    abc = (G / 'fe_font_simple.abc').read_bytes()
    nt = (G / 'fe_font_simple.native_texture.bin').read_bytes()
    txd = mem['global_en.txd']['data']; ns = comp.natives(txd); a, z = ns['fe_font_simple']
    old_payload = (ROOT / 'work/lifeup_added_glyph_001/assets/simple/fe_font_simple.native_texture.bin').read_bytes()[24:-12]
    ck(txd[a:z] == old_payload, 'TXD native = ISO017 SIMPLE')
    ck(len(nt[24:-12]) == z - a and nt[24:24 + 92] == txd[a:a + 92], 'native size/header')
    newtxd = txd[:a] + nt[24:-12] + txd[z:]
    ck(mem['fe_font_simple.abc']['data'] == (ROOT / 'work/lifeup_added_glyph_001/assets/simple/fe_font_simple.abc').read_bytes(), 'ABC = ISO017 SIMPLE')
    # v2: STYLE_HUD_SUBTITLE only -> FontScale 1.0 (pixel-exact SIMPLE), Wonk false (no jitter)
    fs = mem['fontstyle.txt']['data']; ck(fs[:2] != b'\xff\xfe', 'fontstyle ascii')
    a = fs.index(b'CFontStyleTemplate STYLE_HUD_SUBTITLE'); z = fs.index(b'}', a)
    blk = fs[a:z]
    ck(blk.count(b'FontScale ( 0.9 )') == 1 and blk.count(b'Wonk ( true )') == 1, 'subtitle style block')
    newfs = fs[:a] + blk.replace(b'FontScale ( 0.9 )', b'FontScale ( 1.0 )').replace(b'Wonk ( true )', b'Wonk ( false )') + fs[z:]
    # v13: island-scene composites use STYLE_PAYOFF_INTRO_OUTRO (style index 38, SIMPLE x1.5) -> no glyph jitter either
    a = newfs.index(b'CFontStyleTemplate STYLE_PAYOFF_INTRO_OUTRO'); z = newfs.index(b'}', a); blk = newfs[a:z]
    ck(blk.count(b'FontScale ( 1.5 )') == 1 and blk.count(b'Wonk ( true )') == 1 and b'FONT_SIMPLE' in blk, 'payoff style block')
    newfs = newfs[:a] + blk.replace(b'Wonk ( true )', b'Wonk ( false )') + newfs[z:]
    repl = {'strings.inf': newinf, 'fe_font_simple.abc': abc, 'global_en.txd': newtxd, 'fontstyle.txt': newfs}
    out, writes, body = comp.jam.pack(src, repl, prof)
    after = comp.jam.parse(out, prof)
    ck([n for n in mem if mem[n]['data'] != after[n]['data']] == [n for n in mem if n in repl], 'exactly the replaced members changed')
    o = HERE / 'out'
    for n, b in [('global_en.group', out), ('strings.inf', newinf)]:
        p = o / n; ck(not p.exists(), 'exists ' + n); p.write_bytes(b); ck(p.read_bytes() == b, 'readback')
    rep = dict(base_sha256=BASE_SHA, output_sha256=H(out), output_bytes=len(out), members=len(mem), changed=list(repl),
               strings_inf=dict(bytes=len(newinf), sha256=H(newinf), old_keys=1115, new_keys=len(new)),
               abc_sha256=H(abc), txd_sha256=H(newtxd))
    (o / 'group_report.json').write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
