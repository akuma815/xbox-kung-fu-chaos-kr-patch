"""Independent read-only actual-image verifier. No builder imports or runtime use."""
import hashlib
import json
import struct
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
OUT = ROOT / 'build/poc_menu_001/KungFuChaos_UI63_Dev_001.iso'
OLD = ROOT / 'build/poc_hangul_001/KungFuChaos_HangulGlyph_PoC_001.iso'
RESOURCE = ROOT / 'work/menu_resource_candidate_001/global_en.group'
N, M, FIELD, S = 3478323200, 3482789888, 547200, 2048
SOURCE_HASH = '3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
OUTPUT_HASH = '26d8ab0d0c92551fc89bbc9628a0051e9108918a041ae48dadb7631252e69f7a'
RESOURCE_HASH = 'e31b4df94f76a67ce9a8171af00573086124dca92cbc613537316fb4bfc7d681'
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def parse(path):
    """Traverse each on-disc binary directory tree from raw bounded bytes."""
    total = path.stat().st_size
    entries, extents, tables = {}, [], set()
    with path.open('rb') as f:
        f.seek(65536)
        descriptor = f.read(2048)
        assert descriptor[:20] == b'MICROSOFT*XBOX*MEDIA'
        assert descriptor[-20:] == b'MICROSOFT*XBOX*MEDIA'
        root_sector, root_size = struct.unpack_from('<II', descriptor, 20)
        assert (root_sector, root_size) == (264, 10308)
        todo = [('', root_sector, root_size)]
        while todo:
            parent, sector, length = todo.pop()
            start = sector * S
            assert length > 0 and start + length <= total
            assert (sector, length) not in tables
            tables.add((sector, length))
            extents.append((start, start + length, parent or '<root>'))
            f.seek(start)
            data = f.read(length)
            pending, seen, records = [0], set(), []
            while pending:
                p = pending.pop()
                assert p not in seen and p + 14 <= length
                seen.add(p)
                left, right, sec, size, attr, namelen = struct.unpack_from('<HHIIBB', data, p)
                assert namelen and p + 14 + namelen <= length
                records.append((p, p + 14 + namelen))
                rawname = data[p+14:p+14+namelen]
                name = rawname.decode('ascii')
                assert '/' not in name and '\\' not in name and name not in ('.', '..')
                key = parent + '/' + name if parent else name
                assert key not in entries
                assert sec * S + size <= total
                item = dict(sector=sec, size=size, attributes=attr, entry_offset=start+p,
                            directory=bool(attr & 16), name_hex=rawname.hex())
                entries[key] = item
                if attr & 16:
                    todo.append((key, sec, size))
                elif size:
                    extents.append((sec*S, sec*S+size, key))
                pending.extend(q*4 for q in (left, right) if q)
            records.sort()
            assert all(a[1] <= b[0] for a,b in zip(records, records[1:]))
    extents.sort()
    assert all(a[1] <= b[0] for a,b in zip(extents, extents[1:])), 'overlapping extents'
    return entries

def main():
    assert SRC.stat().st_size == N and OUT.stat().st_size == M
    resource = RESOURCE.read_bytes()
    assert len(resource) == M-N and hashlib.sha256(resource).hexdigest() == RESOURCE_HASH
    before, after = bytes.fromhex('e3b6010000482000'), bytes.fromhex('60ea190000284400')
    source_sha, output_sha = hashlib.sha256(), hashlib.sha256()
    changes = []
    with SRC.open('rb') as a, OUT.open('rb') as b:
        pos = 0
        while pos < N:
            x = a.read(min(8*1024*1024, N-pos)); y = b.read(len(x))
            assert x and len(x) == len(y)
            source_sha.update(x); output_sha.update(y)
            if x != y:
                for i, (u,v) in enumerate(zip(x,y)):
                    if u != v:
                        changes.append(dict(offset=pos+i, before=u, after=v))
                        assert FIELD <= pos+i < FIELD+8
            pos += len(x)
        tail = b.read()
        assert tail == resource
        output_sha.update(tail)
        a.seek(FIELD); b.seek(FIELD)
        assert a.read(8) == before and b.read(8) == after
    assert source_sha.hexdigest() == SOURCE_HASH and output_sha.hexdigest() == OUTPUT_HASH
    print('PASS complete prefix and append; source/output full hashes', flush=True)
    src, dst = parse(SRC), parse(OUT)
    assert src.keys() == dst.keys()
    assert sum(not v['directory'] for v in src.values()) == 400
    assert sum(v['directory'] for v in src.values()) == 23
    target = 'global_en.group'
    assert src[target]['entry_offset'] == 547196
    assert (src[target]['sector'], src[target]['size']) == (112355, 2115584)
    assert (dst[target]['sector'], dst[target]['size']) == (1698400, 4466688)
    files = []
    with SRC.open('rb') as a, OUT.open('rb') as b:
        for key, item in sorted(src.items()):
            if key == target:
                assert all(item[k] == dst[key][k] for k in item if k not in ('sector','size'))
                continue
            assert item == dst[key], key
            if item['directory']:
                continue
            a.seek(item['sector']*S); b.seek(dst[key]['sector']*S)
            remaining = item['size']; h1 = hashlib.sha256(); h2 = hashlib.sha256()
            while remaining:
                x = a.read(min(8*1024*1024,remaining)); y = b.read(len(x))
                assert x and x == y, key
                remaining -= len(x); h1.update(x); h2.update(y)
            assert h1.digest() == h2.digest()
            files.append(dict(path=key,size=item['size'],source_sha256=h1.hexdigest(),output_sha256=h2.hexdigest()))
        a.seek(src[target]['sector']*S)
        old_group_hash = hashlib.sha256(a.read(src[target]['size'])).hexdigest()
    assert len(files) == 399
    assert old_group_hash == 'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8'
    print('PASS independent XDVDFS parse and 399 complete unchanged files', flush=True)
    old_hash = sha(OLD)
    assert old_hash == '193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd'
    with OUT.open('rb') as f:
        f.seek(32768); pvd = f.read(2048)
    assert pvd[:7] == b'\x01CD001\x01'
    le = struct.unpack_from('<I',pvd,80)[0]; be = struct.unpack_from('>I',pvd,84)[0]
    assert le == be == 1698400 and pvd[156:190] == bytes(34)
    writes = json.loads((ROOT/'build/poc_menu_001/expected_writes.json').read_text())
    assert writes['source_size'] == N and writes['output_size'] == M and writes['sector_size'] == S
    assert len(writes['writes']) == len(writes['appends']) == 1
    w, ap = writes['writes'][0], writes['appends'][0]
    assert (w['offset'],w['size'],w['before_hex'],w['after_hex']) == (FIELD,8,before.hex(),after.hex())
    assert (ap['offset'],ap['size'],ap['sha256'],ap['padding']) == (N,M-N,RESOURCE_HASH,0)
    assert writes['protected_ranges'] == [[0,FIELD],[FIELD+8,N]]
    marker = (ROOT/'build/poc_menu_001/NON_DISTRIBUTABLE.txt').read_text()
    assert 'DO NOT DISTRIBUTE ISO' in marker and '63 unapproved' in marker and 'NO RUNTIME PASS' in marker
    assert not [p for p in (ROOT/'dist').rglob('*') if p.is_file() and p.name not in ('README.md','.gitkeep')]
    report = dict(status='PASS_STATIC_ONLY_NON_DISTRIBUTABLE',timestamp_utc=datetime.now(timezone.utc).isoformat(),
        independent_builder_imports=False,verifier_sha256=sha(Path(__file__)),source_sha256=source_sha.hexdigest(),
        output_sha256=output_sha.hexdigest(),old_poc_sha256=old_hash,source_bytes=N,output_bytes=M,
        prefix_compared_bytes=N,append_compared_bytes=len(resource),actual_prefix_changes=changes,
        field_before_hex=before.hex(),field_after_hex=after.hex(),source_group_sha256=old_group_hash,
        append_sha256=RESOURCE_HASH,source_group=src[target],output_group=dst[target],files=400,directories=23,
        unchanged_files=files,expected_writes_exact_coverage=True,non_distribution_marker_present=True,
        dist_payload_files=0,pvd_volume_sectors=le,physical_sectors=M//S,pvd_root_record_zero=True,
        geometry_acceptance='UNVERIFIED: append extends beyond preserved ISO9660 PVD volume length',
        runtime_verified=False,release_eligible=False,
        limits=['63 unapproved drafts; no semantic/human approval inferred',
                'No UI, emulator, window, focus, input, or ISO boot performed',
                'Loader acceptance, JAM relocation/references, allocation/residency unverified',
                'Font upload/texture sizes/rendering, SIMPLE lock-key route, clipping and interaction unverified',
                'Storage warnings and Korean title video excluded'])
    dest = ROOT/'qa/logs/poc_menu_independent_001.json'
    with dest.open('x',encoding='utf-8') as f: json.dump(report,f,indent=2)
    print('PASS all independent static checks; NOT runtime verified',flush=True)

if __name__ == '__main__': main()
