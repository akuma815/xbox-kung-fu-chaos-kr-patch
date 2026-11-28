"""Assemble ISO019 from the immutable original ISO + ISO017's frozen write graph, with:
  * global_en.group directory entry -> new group appended at ISO017's end (sector 1702601)
  * default.xbe: ISO017's XBE writes replaced by the diff original->out/default.xbe (hook build), if present
  * append out/global_en.group at byte 3,486,926,848
Then verify against the actual ISO017: identical everywhere except the directory entry, the XBE slice and the new tail.
usage: python -B iso.py <output_dir_name>
"""
import sys, json, hashlib, struct, os
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = lambda b: hashlib.sha256(b).hexdigest()
ORIG = ROOT / 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
ORIG_SHA, ORIG_SIZE = '3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2', 3478323200
PLAN = ROOT / 'work/integrated_development_image_017/candidate.expected_writes.json'
PLAN_SHA = '80d64efec47ad4a1935938cf3bb88c80c80098e6516c9f2d9bab8a1e16858c3f'
ISO17 = ROOT / 'build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
ISO17_SIZE = 3486926848
XBE_OFF, XBE_LEN = 91541504, 3653632
DIR_ENTRY = 547200
CH = 8 << 20


def ck(c, m):
    if not c: raise ValueError(m)


def fhash(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(CH), b''): h.update(b)
    return h.hexdigest()


def main():
    name = sys.argv[1]
    outdir = ROOT / 'build' / name; ck(not outdir.exists(), 'output dir exists');
    ck(fhash(ORIG) == ORIG_SHA, 'original identity')
    ck(H(PLAN.read_bytes()) == PLAN_SHA, '017 plan identity')
    plan = json.loads(PLAN.read_bytes())
    group = (HERE / 'out/global_en.group').read_bytes(); ck(len(group) % 2048 == 0, 'group alignment')
    sector = ISO17_SIZE // 2048
    writes = []
    with open(ORIG, 'rb') as f:
        f.seek(XBE_OFF); oxbe = f.read(XBE_LEN)
    for w in plan['writes']:
        if w['writer'] == 'count-loop XBE':
            ck(XBE_OFF <= w['offset'] < XBE_OFF + XBE_LEN, 'xbe write range'); continue
        if w['offset'] == DIR_ENTRY:
            ck(w['writer'] == 'global_en.group directory', 'dir writer')
            w = dict(w, after_hex=struct.pack('<II', sector, len(group)).hex(), writer='global_en.group directory (019)')
        writes.append(w)
    # XBE: 017 XBE (= original + 017 xbe writes) or our hooked XBE
    x17 = bytearray(oxbe)
    for w in plan['writes']:
        if w['writer'] == 'count-loop XBE':
            o = w['offset'] - XBE_OFF; b = bytes.fromhex(w['before_hex']); ck(x17[o:o + len(b)] == b, 'xbe pre'); x17[o:o + len(b)] = bytes.fromhex(w['after_hex'])
    ck(H(x17) == '1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce', '017 XBE reconstruction')
    xp = HERE / 'out/default.xbe'
    xbe = xp.read_bytes() if xp.exists() else bytes(x17); ck(len(xbe) == XBE_LEN, 'xbe size')
    i = 0
    while i < XBE_LEN:      # diff runs original -> final XBE
        if oxbe[i] != xbe[i]:
            j = i
            while j < XBE_LEN and oxbe[j] != xbe[j]: j += 1
            writes.append(dict(writer='default.xbe (019)', offset=XBE_OFF + i, before_hex=oxbe[i:j].hex(), after_hex=xbe[i:j].hex())); i = j
        else: i += 1
    writes.sort(key=lambda w: w['offset'])
    inputs = {k: ROOT / v[0].replace('\\', '/') for k, v in plan['selected_inputs'].items()}
    intro = json.loads((ROOT / 'workspace/text/translation/nc_intro_iso017_development_selection_001.json').read_bytes())
    inputs['video/nc_intro_en.wmv'] = ROOT / intro['payload']['path']
    appends = []
    for a in plan['appends']:
        raw = bytes(a['size']) if a['writer'].endswith('sector padding') else inputs[a['writer']].read_bytes()
        ck(len(raw) == a['size'] and H(raw) == a['sha256'], 'append ' + a['writer']); appends.append(raw)
    ck(plan['appends'][-1]['offset'] + plan['appends'][-1]['size'] == ISO17_SIZE, '017 EOF')
    appends.append(group)
    total = ISO17_SIZE + len(group)
    outdir.mkdir(parents=True)
    target = outdir / 'KungFuChaos_Integrated1014_DirectorIntroSub_Dev_019.iso'
    h = hashlib.sha256(); n = 0
    with open(ORIG, 'rb') as src, open(target, 'xb') as dst:
        def send(b):
            nonlocal n; dst.write(b); h.update(b); n += len(b)
        cur = 0
        for w in writes:
            o = w['offset']; before = bytes.fromhex(w['before_hex']); after = bytes.fromhex(w['after_hex'])
            ck(o >= cur and len(before) == len(after), 'writer order/size')
            src.seek(cur)
            while cur < o:
                b = src.read(min(CH, o - cur)); send(b); cur += len(b)
            ck(src.read(len(before)) == before, 'preimage @%d' % o); send(after); cur += len(after)
        src.seek(cur)
        while cur < ORIG_SIZE:
            b = src.read(min(CH, ORIG_SIZE - cur)); send(b); cur += len(b)
        for raw in appends: send(raw)
        dst.flush(); os.fsync(dst.fileno())
    ck(n == total, 'size')
    # verify vs actual ISO017: allowed differences only
    allowed = [(DIR_ENTRY, DIR_ENTRY + 8), (XBE_OFF, XBE_OFF + XBE_LEN)]
    diffs = []
    with open(ISO17, 'rb') as a, open(target, 'rb') as b:
        pos = 0
        while pos < ISO17_SIZE:
            x = a.read(CH); y = b.read(len(x))
            if x != y:
                for k in range(len(x)):
                    if x[k] != y[k]:
                        p = pos + k; ck(any(s <= p < e for s, e in allowed), 'unexpected diff vs 017 @%d' % p); diffs.append(p)
            pos += len(x)
        ck(b.read() == group, 'tail = new group')
    rep = dict(iso=str(target.relative_to(ROOT)), bytes=total, sha256=h.hexdigest(), group_sha256=H(group), group_sector=sector,
               xbe_sha256=H(xbe), xbe_is_017=bytes(xbe) == bytes(x17), diff_bytes_vs_017_in_place=len(diffs),
               diff_ranges_allowed=['dir entry 547200..547208', 'XBE slice'], runtime='NOT_RUN')
    (outdir / (target.stem + '.verification.json')).write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
