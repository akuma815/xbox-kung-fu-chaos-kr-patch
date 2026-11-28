"""Read-only repeatable verification of this exact synthetic-data package.

No storage discovery, network, generator execution, or writes. Run without -O.
"""
import hashlib
import json
from pathlib import Path
import runpy
import stat
import struct
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    require(sys.flags.optimize == 0, 'Optimization disables independent assertions; use normal Python')
    root = Path(__file__).absolute().parent
    for path in (root, *root.parents):
        attrs = path.lstat()
        require(not getattr(attrs, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT, 'Reparse ancestor')
    freeze_path = root / 'PACKAGE_FREEZE.json'
    attrs = freeze_path.lstat()
    require(stat.S_ISREG(attrs.st_mode) and attrs.st_nlink == 1, 'Manifest file kind or hard links')
    require(not getattr(attrs, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT, 'Manifest reparse point')
    freeze = json.loads(freeze_path.read_text(encoding='utf8'))
    for relative, expected in freeze['files'].items():
        parsed = Path(relative)
        require(not parsed.is_absolute() and '..' not in parsed.parts and ':' not in relative, 'Unsafe manifest path')
        path = root / parsed
        for component in (path, *path.parents):
            attrs = component.lstat()
            require(not getattr(attrs, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT, 'Package reparse point')
        attrs = path.lstat()
        require(stat.S_ISREG(attrs.st_mode) and attrs.st_nlink == 1, 'Package file kind or hard links')
        content = path.read_bytes()
        require(len(content) == expected['size'], 'Package file size mismatch: ' + relative)
        require(hashlib.sha256(content).hexdigest() == expected['sha256'], 'Package file hash mismatch: ' + relative)
    independent = runpy.run_path(str(root / 'independent_verification' / 'verify_independent.py'))
    primitive_count = independent['primitives']()
    candidate = (root / 'test_eeprom_r1.bin').read_bytes()
    require(hashlib.sha256(candidate).hexdigest() == '05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62', 'Candidate pin mismatch')
    check = independent['check']
    require(not check(candidate), 'Independent candidate validation failed')
    negative_count = 0
    for index in range(256):
        for bit in range(8):
            value = bytearray(candidate)
            value[index] ^= 1 << bit
            require(bool(check(bytes(value))), 'Undetected bit corruption')
            negative_count += 1
    for value in (candidate[:-1], candidate + b'\x00', bytes(256), bytes([255]) * 256):
        require(bool(check(value)), 'Undetected length/blank corruption')
        negative_count += 1
    for offset in (52, 64, 70, 88, 92, 100, 144, 191, 192, 255):
        value = bytearray(candidate)
        value[offset] ^= 0x80
        struct.pack_into('<I', value, 48, independent['crc'](value[52:96]))
        struct.pack_into('<I', value, 96, independent['crc'](value[100:192]))
        require(bool(check(value)), 'Undetected repaired-CRC semantic corruption')
        negative_count += 1
    require(primitive_count == 32 and negative_count == 2062, 'Unexpected coverage count')
    print(json.dumps({'result': 'OFFLINE_STATIC_PASS', 'pinned_files': len(freeze['files']),
                      'primitive_tests': primitive_count, 'negative_tests': negative_count,
                      'writes': False, 'hdd_ready': False, 'runtime_tested': False}))


if __name__ == '__main__':
    main()
