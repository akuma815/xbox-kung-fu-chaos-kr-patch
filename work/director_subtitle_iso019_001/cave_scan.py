"""List unreferenced RenderWare ident-string spans in the ISO017 XBE .rdata (code-cave candidates).
A span = run of '@@(#)$Id: ...' strings + NUL padding; unreferenced = no 4-byte value anywhere in the XBE
(any alignment) points into [start, end)."""
import sys, re, json, hashlib
sys.dont_write_bytecode = True
from pathlib import Path
from xbe_util import Xbe
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
ORIG = ROOT / 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
PLAN = ROOT / 'work/integrated_development_image_017/candidate.expected_writes.json'
XBE_OFF, XBE_LEN = 91541504, 3653632
with open(ORIG, 'rb') as f:
    f.seek(XBE_OFF); x = bytearray(f.read(XBE_LEN))
for w in json.loads(PLAN.read_bytes())['writes']:
    if w['writer'] == 'count-loop XBE':
        o = w['offset'] - XBE_OFF; b = bytes.fromhex(w['before_hex']); assert x[o:o+len(b)] == b; x[o:o+len(b)] = bytes.fromhex(w['after_hex'])
assert hashlib.sha256(x).hexdigest() == '1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
xb = Xbe(bytes(x)); rd = xb.sec('.rdata'); R = xb.read(rd['va'], rd['rsz'])
vals = set()
for i in range(len(x) - 3):
    v = x[i] | x[i+1] << 8 | x[i+2] << 16 | x[i+3] << 24
    if rd['va'] <= v < rd['va'] + rd['rsz']: vals.add(v)
out = []
for m in re.finditer(rb'(@@\(#\)\$Id:[^\x00]*\x00+)+', R):
    a, b = rd['va'] + m.start(), rd['va'] + m.end()
    hits = sorted(v for v in vals if a <= v < b)
    if b - a >= 100 and not hits:
        out.append(dict(start=hex(a), end=hex(b), size=b - a, head=R[m.start():m.start()+40].decode('latin1'), tail=R[m.end()-40:m.end()].rstrip(b'\0').decode('latin1')[-30:]))
print(json.dumps(sorted(out, key=lambda o: -o['size']), indent=1))
