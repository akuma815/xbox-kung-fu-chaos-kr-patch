"""Exclusive new-file derivative; remove only the attached disk's dummy XBE.

Source attachment/extracted bytes are opened read-only. No mounted filesystem,
emulator, BIOS, game or prior user storage is involved.
"""
from pathlib import Path
import hashlib
import json
import os
import runpy

ROOT = Path(__file__).absolute().parent
PRIOR = ROOT.parent / 'attached_hdd_validation_001'
SOURCE = PRIOR / 'supplied_original' / 'xbox_hdd.qcow2'
OUTPUT = ROOT / 'xbox_hdd_no_dashboard.qcow2'
lib = runpy.run_path(str(PRIOR / 'inspect_supplied_hdd.py'))
require = lib['require']


def build():
    require(not OUTPUT.exists(), 'Refuse existing output')
    source, identity = lib['safe_identity'](SOURCE)
    require(identity['sha256'] == lib['PIN'], 'Source pin mismatch')
    before = lib['inspect'](source)
    disk = lib['Qcow'](source)
    cpart = next(part for part in before['partitions'] if part['letter'] == 'C')
    require(len(cpart['tree']) == 2, 'C contains additional objects')
    target = cpart['tree'][1]
    require(target['path'] == 'C:/xboxdash.xbe' and not target['directory'], 'Wrong target')
    require(target['size'] == 172032 and target['clusters'] == list(range(2, 13)), 'Unexpected target allocation')
    require(target['sha256'] == '338e6e203d9f1db5f2c1d976b8969af42049c32e1a65ac0347fbc6efcf5bd7c6', 'Target pin mismatch')
    data_start = cpart['start'] + 4096 + cpart['fat_bytes']
    require(data_start == 0x8CA91000 and cpart['cluster_size'] == 16384, 'Unexpected C geometry')
    directory = disk.read(data_start, 64)
    require(directory[0] == 12 and directory[2:14] == b'xboxdash.xbe', 'Wrong directory entry')
    specs = [(data_start, bytes([255]) * 64, 'replace only target directory entry with unused marker')]
    specs += [(cpart['start'] + 4096 + cluster * 2, bytes(2), 'free only target FAT cluster')
              for cluster in target['clusters']]
    specs += [(data_start + (cluster - 1) * 16384, bytes(16384), 'zero only target-owned payload and slack')
              for cluster in target['clusters']]
    writes = []
    for guest, new, purpose in specs:
        cursor = 0
        while cursor < len(new):
            position = guest + cursor
            base, inner = divmod(position, disk.cluster)
            base *= disk.cluster
            require(base in disk.map, 'Expected mapped target cluster')
            size = min(len(new) - cursor, disk.cluster - inner)
            physical = disk.map[base] + inner
            require(disk.owned[disk.map[base]] == 'guest_data', 'Write intersects QCOW metadata')
            old = source[physical:physical + size]
            replacement = new[cursor:cursor + size]
            require(old == disk.read(position, size), 'Physical/guest correspondence mismatch')
            writes.append({'guest_offset': position, 'physical_offset': physical, 'size': size,
                           'purpose': purpose, 'old_sha256': hashlib.sha256(old).hexdigest(),
                           'new_sha256': hashlib.sha256(replacement).hexdigest(),
                           'fill_byte': replacement[0]})
            cursor += size
    writes.sort(key=lambda item: item['physical_offset'])
    for previous, current in zip(writes, writes[1:]):
        require(previous['physical_offset'] + previous['size'] <= current['physical_offset'], 'Overlapping changes')
    result = bytearray(source)
    for item in writes:
        at, size = item['physical_offset'], item['size']
        result[at:at + size] = bytes([item['fill_byte']]) * size
    after = lib['inspect'](bytes(result), expect_dashboard=False)
    require(after['qcow2_header'] == before['qcow2_header'], 'Header changed')
    for old_part, new_part in zip(before['partitions'], after['partitions']):
        if old_part['letter'] != 'C':
            require(old_part == new_part, 'Unrelated partition changed')
    changed = 0
    cursor = 0
    for item in writes:
        at, size = item['physical_offset'], item['size']
        require(result[cursor:at] == source[cursor:at], 'Unplanned byte difference')
        changed += sum(a != b for a, b in zip(source[at:at + size], result[at:at + size]))
        cursor = at + size
    require(result[cursor:] == source[cursor:], 'Unplanned trailing difference')
    restored = bytearray(result)
    for item in writes:
        at, size = item['physical_offset'], item['size']
        restored[at:at + size] = source[at:at + size]
    require(bytes(restored) == source, 'Reverse restoration mismatch')
    with OUTPUT.open('xb') as handle:
        handle.write(result)
        handle.flush()
        os.fsync(handle.fileno())
    final, output_identity = lib['safe_identity'](OUTPUT)
    require(final == result, 'Persisted output mismatch')
    require((output_identity['device'], output_identity['inode']) != (identity['device'], identity['inode']), 'Output aliases source')
    require(lib['safe_identity'](SOURCE)[1] == identity, 'Source changed')
    require(lib['inspect'](final, expect_dashboard=False) == after, 'Persisted revalidation mismatch')
    report = {'status': 'DASHBOARD_FREE_STATIC_CANDIDATE_NOT_RUN', 'source_path': str(SOURCE),
              'source_identity': identity, 'output_path': str(OUTPUT), 'output_identity': output_identity,
              'removed': target, 'writes': writes, 'changed_bytes': changed,
              'planned_write_bytes': sum(item['size'] for item in writes),
              'unplanned_differences': 0, 'reverse_restore_exact': True, 'source_unchanged': True,
              'qcow_metadata_unchanged': True, 'unrelated_partitions_unchanged': True,
              'after': after, 'runtime_tested': False, 'boot_locking_compatible': None}
    with (ROOT / 'BUILD_VERIFICATION.json').open('x', encoding='utf8') as handle:
        json.dump(report, handle, indent=2)
        handle.write('\n')
    print(json.dumps({'status': report['status'], 'output_sha256': output_identity['sha256'],
                      'changed_bytes': changed, 'source_unchanged': True, 'unplanned_differences': 0}))


if __name__ == '__main__':
    build()
