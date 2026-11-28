# SPDX-License-Identifier: LGPL-2.0-or-later
# Adapted from xemu hw/xbox/eeprom_generation.c and eeprom_generation.h,
# commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee.
# Upstream copyright (c) 2020 Mike Davis, (c) 2024 Ryan Wendland.
# Local Python adaptation: 2026. See NOTICE.md for provenance and scope.
"""Create one inert synthetic R1 EEPROM candidate, exclusively in this package.

No input EEPROM, disk, configuration, firmware, account, or network is used.
This is an offline format fixture, not a boot/locking compatibility assertion.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import unittest

MASK = 0xFFFFFFFF
STANDARD_IV = (0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0)
R1_INNER = (0x72127625, 0x336472B9, 0xBE609BEA, 0xF55E226B, 0x99958DAC)
R1_OUTER = (0x76441D41, 0x4DE82659, 0x2E8EF85E, 0xB256FACA, 0xC4FE2DE8)
USER_DEFAULTS = bytes.fromhex(
    '00000000 474d5400 42535400 00000000 00000000 0a050002 '
    '03050001 00000000 00000000 00000000 c4ffffff'
)
ROOT = Path(__file__).absolute().parent
OUTPUT = ROOT / 'test_eeprom_r1.bin'


def rol(value: int, bits: int) -> int:
    return ((value << bits) | (value >> (32 - bits))) & MASK


def sha1_with_state(data: bytes, iv=STANDARD_IV, prefix_bytes=0) -> bytes:
    if prefix_bytes < 0 or prefix_bytes % 64:
        raise ValueError('SHA-1 prefix must end at a complete block')
    message = data + b'\x80'
    message += bytes((56 - len(message) % 64) % 64)
    message += struct.pack('>Q', (prefix_bytes + len(data)) * 8)
    state = list(iv)
    for base in range(0, len(message), 64):
        words = list(struct.unpack_from('>16I', message, base))
        for t in range(16, 80):
            words.append(rol(words[t - 3] ^ words[t - 8] ^ words[t - 14] ^ words[t - 16], 1))
        a, b, c, d, e = state
        for t in range(80):
            if t < 20:
                f, k = (b & c) | ((~b) & d), 0x5A827999
            elif t < 40:
                f, k = b ^ c ^ d, 0x6ED9EBA1
            elif t < 60:
                f, k = (b & c) | (b & d) | (c & d), 0x8F1BBCDC
            else:
                f, k = b ^ c ^ d, 0xCA62C1D6
            a, b, c, d, e = (rol(a, 5) + f + e + k + words[t]) & MASK, a, rol(b, 30), c, d
        state = [(x + y) & MASK for x, y in zip(state, (a, b, c, d, e))]
    return struct.pack('>5I', *state)


def xbox_hash_r1(data: bytes) -> bytes:
    return sha1_with_state(sha1_with_state(data, R1_INNER, 64), R1_OUTER, 64)


def rc4(data: bytes, key: bytes) -> bytes:
    if not key:
        raise ValueError('RC4 key cannot be empty')
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) & 255
        s[i], s[j] = s[j], s[i]
    i = j = 0
    out = bytearray()
    for value in data:
        i = (i + 1) & 255
        j = (j + s[i]) & 255
        s[i], s[j] = s[j], s[i]
        out.append(value ^ s[(s[i] + s[j]) & 255])
    return bytes(out)


def xbox_crc(data: bytes) -> int:
    if len(data) % 4:
        raise ValueError('CRC region length must be a multiple of 4')
    high = low = 0
    for (value,) in struct.iter_unpack('<I', data):
        total = (high << 32) | low
        high = (total + value) >> 32
        low = (low + value) & MASK
    return (~(high + low)) & MASK


def build_candidate(random_bytes=os.urandom) -> bytes:
    """Random fields exist only in this local, unused emulator-test fixture."""
    data = bytearray(256)
    struct.pack_into('<I', data, 0x2C, 1)  # North American game region.
    struct.pack_into('<I', data, 0x58, 0x00400100)  # NTSC-M.
    for offset, length in ((0x14, 8), (0x1C, 16), (0x48, 16), (0x43, 3), (0x34, 12)):
        value = random_bytes(length)
        if not isinstance(value, bytes) or len(value) != length:
            raise ValueError('Wrong random-data length/type')
        data[offset:offset + length] = value
    data[0x40:0x43] = b'\x00\x50\xF2'
    data[0x34:0x40] = bytes(48 + (value % 10) for value in data[0x34:0x40])
    if len(USER_DEFAULTS) != 44:
        raise ValueError('Incorrect upstream user defaults length')
    data[0x64:0x90] = USER_DEFAULTS
    struct.pack_into('<I', data, 0x90, 1)  # English.
    struct.pack_into('<I', data, 0x30, xbox_crc(bytes(data[0x34:0x60])))
    struct.pack_into('<I', data, 0x60, xbox_crc(bytes(data[0x64:0xC0])))
    data[:20] = xbox_hash_r1(bytes(data[0x14:0x30]))
    data[0x14:0x30] = rc4(bytes(data[0x14:0x30]), xbox_hash_r1(bytes(data[:20])))
    if len(data) != 256:
        raise ValueError('Incorrect final size')
    return bytes(data)


def check_ancestors(path: Path) -> None:
    for ancestor in reversed(path.parents):
        attrs = ancestor.lstat()
        if getattr(attrs, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('Reparse point in output ancestors')


def create_once() -> dict:
    check_ancestors(OUTPUT)
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise FileExistsError('Refuse an existing output')
    candidate = build_candidate()
    # O_EXCL on a newly named file; never open any existing EEPROM for write.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0)
    fd = os.open(OUTPUT, flags, 0o600)
    with os.fdopen(fd, 'wb') as handle:
        handle.write(candidate)
        handle.flush()
        os.fsync(handle.fileno())
    check_ancestors(OUTPUT)
    attrs = OUTPUT.lstat()
    if not stat.S_ISREG(attrs.st_mode) or attrs.st_nlink != 1:
        raise ValueError('Unexpected output file kind or hard links')
    if getattr(attrs, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError('Unexpected reparse point')
    if OUTPUT.read_bytes() != candidate:
        raise ValueError('Read-back mismatch')
    return {
        'file': OUTPUT.name, 'size': len(candidate),
        'sha256': hashlib.sha256(candidate).hexdigest(),
        'variant': 'R1', 'inert_synthetic_test_data': True,
        'created_exclusively': True, 'hard_link_count': attrs.st_nlink,
        'reparse_point': False, 'input_eeprom': None, 'input_hdd': None,
        'runtime_tested': False, 'boot_compatible': None, 'locking_compatible': None,
    }


class PrimitiveTests(unittest.TestCase):
    def test_sha1_against_stdlib(self):
        for size in (0, 1, 20, 28, 55, 56, 63, 64, 65, 119, 120, 128, 1000):
            value = bytes(index % 251 for index in range(size))
            self.assertEqual(sha1_with_state(value), hashlib.sha1(value).digest())

    def test_custom_state_dimensions_and_guard(self):
        # This is not an independent custom-state correctness oracle. That check
        # belongs to the separately implemented verifier.
        self.assertEqual(len(xbox_hash_r1(bytes(28))), 20)
        with self.assertRaises(ValueError):
            sha1_with_state(b'', prefix_bytes=1)

    def test_rc4_known_vectors(self):
        for plain, key, expected in (
            (b'Plaintext', b'Key', 'bbf316e8d940af0ad3'),
            (b'pedia', b'Wiki', '1021bf0420'),
            (b'Attack at dawn', b'Secret', '45a01f645fc35b383552544b9bf5'),
        ):
            self.assertEqual(rc4(plain, key).hex(), expected)
            self.assertEqual(rc4(bytes.fromhex(expected), key), plain)
        with self.assertRaises(ValueError):
            rc4(b'a', b'')

    def test_crc_carry(self):
        self.assertEqual(xbox_crc(bytes(4)), MASK)
        self.assertEqual(xbox_crc(struct.pack('<II', MASK, 1)), 0xFFFFFFFE)
        self.assertEqual(xbox_crc(struct.pack('<III', MASK, MASK, MASK)), 0)
        with self.assertRaises(ValueError):
            xbox_crc(b'1')

    def test_synthetic_memory_candidate(self):
        value = build_candidate(lambda n: bytes(range(n)))
        self.assertEqual(len(value), 256)
        security = rc4(value[20:48], xbox_hash_r1(value[:20]))
        self.assertEqual(security[24:], struct.pack('<I', 1))
        self.assertEqual(xbox_hash_r1(security), value[:20])
        self.assertEqual(value[0xC0:], bytes(64))
        with self.assertRaises(ValueError):
            build_candidate(lambda n: b'')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--self-test', action='store_true')
    group.add_argument('--create', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PrimitiveTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():
            raise SystemExit(1)
    else:
        print(json.dumps(create_once(), indent=2))


if __name__ == '__main__':
    main()
