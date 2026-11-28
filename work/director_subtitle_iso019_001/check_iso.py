"""Independent read-back of ISO019 through its XDVDFS directory: extract global_en.group and default.xbe,
compare with out/, parse the group's strings.inf and font, and check every new key resolves with the game's hash/search."""
import sys, struct, hashlib, json, importlib.util
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ISO = ROOT / 'build' / (sys.argv[1] if len(sys.argv) > 1 else 'poc_director_intro_sub_019') / 'KungFuChaos_Integrated1014_DirectorIntroSub_Dev_019.iso'
H = lambda b: hashlib.sha256(b).hexdigest()


def ck(c, m):
    if not c: raise ValueError(m)


def find(f, sector, size, name):
    f.seek(sector * 2048); d = f.read(size)
    def walk(o):
        if o == 0xFFFF * 4 or o >= len(d): return None
        l, r, sec, sz, attr, nl = struct.unpack_from('<HHIIBB', d, o)
        if l == 0xFFFF: return None
        n = d[o + 14:o + 14 + nl].decode('ascii')
        if n.lower() == name.lower(): return sec, sz
        return walk(l * 4) if name.lower() < n.lower() else walk(r * 4) if r else None
    return walk(0)


with open(ISO, 'rb') as f:
    f.seek(0x10000); vd = f.read(0x800); ck(vd[:20] == b'MICROSOFT*XBOX*MEDIA', 'XDVDFS')
    rs, rz = struct.unpack_from('<II', vd, 20)
    res = {}
    for n in ('global_en.group', 'default.xbe'):
        e = find(f, rs, rz, n); ck(e is not None, 'entry ' + n)
        f.seek(e[0] * 2048); res[n] = (e, f.read(e[1]))
g = res['global_en.group'][1]; x = res['default.xbe'][1]
ck(g == (HERE / 'out/global_en.group').read_bytes(), 'group bytes'); ck(x == (HERE / 'out/default.xbe').read_bytes(), 'xbe bytes')
s = importlib.util.spec_from_file_location('comp012', ROOT / 'work/integrated_development_image_012/composition.py')
comp = importlib.util.module_from_spec(s); s.loader.exec_module(comp)
mem = comp.jam.parse(g, comp.profile(g))
inf = mem['strings.inf']['data'][2:].decode('utf-16le')
# emulate the game loader: key -> hash (signed char *129), sorted unsigned, binary search
tab = {}
for line in inf.split('\r\n')[1:]:
    if not line: continue
    k, v = line.split('=', 1); k = k.rstrip(' \t'); v = v.strip(' \t')
    h = 0
    for c in k.encode(): h = (h * 129 + (c - 256 if c > 127 else c)) & 0xffffffff
    ck(h not in tab, 'hash collision ' + k); tab[h] = v[1:-1]
keys = sorted(tab)
lines = json.loads((HERE / 'out/lines.json').read_bytes())
abc = mem['fe_font_simple.abc']['data']; n = struct.unpack_from('<I', abc, 24)[0]
glyphs = {struct.unpack_from('<H', abc, 28 + 24 * i + 22)[0] for i in range(1, n)}
for l in lines:
    h = 0
    for c in l['id'].encode(): h = (h * 129 + (c - 256 if c > 127 else c)) & 0xffffffff
    ck(tab.get(h) == l['value'], 'lookup ' + l['id'])
    ck(all(ord(c) in glyphs for c in l['value'].replace('\\n', '')), 'glyph ' + l['id'])
print(json.dumps(dict(iso=str(ISO.relative_to(ROOT)), group_entry=res['global_en.group'][0], xbe_entry=res['default.xbe'][0],
                      group_sha256=H(g), xbe_sha256=H(x), table_keys=len(tab), new_keys_resolved=len(lines), simple_glyphs=len(glyphs),
                      result='PASS'), indent=1))
