"""Synthetic corruption controls; the supplied HDD is read-only."""
import json
from pathlib import Path
import runpy
import struct

ROOT = Path(__file__).absolute().parent
module = runpy.run_path(str(ROOT / 'inspect_supplied_hdd.py'))
data, identity = module['safe_identity'](ROOT / 'supplied_original' / 'xbox_hdd.qcow2')
module['require'](identity['sha256'] == module['PIN'], 'Input changed')
disk = module['Qcow'](data)
tests = []


def check_bad(name, mutate):
    value = bytearray(data)
    mutate(value)
    try:
        module['inspect'](bytes(value))
    except (ValueError, struct.error) as exc:
        tests.append({'name': name, 'rejected': True, 'reason': str(exc)})
    else:
        raise ValueError('Bad input accepted: ' + name)


def physical(guest):
    base, inner = divmod(guest, 65536)
    return disk.map[base * 65536] + inner


check_bad('backing_filename_pointer', lambda b: struct.pack_into('>Q', b, 8, 512))
check_bad('backing_filename_length', lambda b: struct.pack_into('>I', b, 16, 10))
check_bad('encrypted_image', lambda b: struct.pack_into('>I', b, 32, 1))
check_bad('internal_snapshot', lambda b: struct.pack_into('>I', b, 60, 1))
check_bad('dirty_refcounts', lambda b: struct.pack_into('>Q', b, 72, 1))
check_bad('external_data_file', lambda b: struct.pack_into('>Q', b, 72, 4))
check_bad('lazy_refcounts', lambda b: struct.pack_into('>Q', b, 80, 1))
check_bad('unknown_header_extension', lambda b: struct.pack_into('>I', b, 104, 0x44415441))
check_bad('L1_physical_alias', lambda b: struct.pack_into('>Q', b, 0x30008, struct.unpack_from('>Q', b, 0x30000)[0]))
check_bad('refcount_mismatch', lambda b: struct.pack_into('>H', b, 0x20000, 2))
check_bad('config_payload', lambda b: b.__setitem__(physical(0x1000), 65))
check_bad('FAT_cycle', lambda b: struct.pack_into('<H', b, physical(0x8CA80000 + 4096 + 2 * 2), 2))
check_bad('deleted_record', lambda b: b.__setitem__(physical(0x8CA91000), 229))
check_bad('renamed_payload', lambda b: b.__setitem__(physical(0x8CA91002), 65))
check_bad('unknown_unused_directory_bytes', lambda b: b.__setitem__(physical(0xABFB7000 + 2), 65))
check_bad('unallocated_guest_payload', lambda b: b.__setitem__(physical(0xF0000), 65))
check_bad('superblock_payload', lambda b: b.__setitem__(physical(0x80000 + 100), 65))
result = {'result': 'PASS', 'negative_controls': len(tests), 'tests': tests,
          'mutations_in_memory_only': True, 'input_sha256': identity['sha256']}
with (ROOT / 'INSPECTOR_TESTS.json').open('x', encoding='utf8') as output:
    json.dump(result, output, indent=2)
    output.write('\n')
print(json.dumps({'result': 'PASS', 'negative_controls': len(tests), 'mutations_in_memory_only': True}))
