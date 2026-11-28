"""Bounded, read-only inspection of the single newly attached HDD.

No arbitrary paths, mounts, backing files, executables or user storage inputs.
Format references are recorded in FINAL_REPORT.md. This is not a boot test.
"""
import hashlib
import json
from pathlib import Path
import stat
import struct

ROOT = Path(__file__).absolute().parent
SOURCE = ROOT / 'supplied_original' / 'xbox_hdd.qcow2'
PIN = 'eb35d069715dfc0d37cfac086a0b73a89a02e8f12519cd8eda82ad479d1a4eed'
PARTITIONS = [('X', 0x80000, 0x2EE00000), ('Y', 0x2EE80000, 0x2EE00000),
              ('Z', 0x5DC80000, 0x2EE00000), ('C', 0x8CA80000, 0x1F400000),
              ('E', 0xABE80000, 0x131F00000)]


def require(value, message):
    if not value:
        raise ValueError(message)


def safe_identity(path):
    for component in (path, *path.parents):
        attrs = component.lstat()
        require(not getattr(attrs, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT, 'Reparse path')
    attrs = path.stat()
    require(stat.S_ISREG(attrs.st_mode) and attrs.st_nlink == 1, 'Not an independent regular file')
    require(attrs.st_size <= 64 * 1024 * 1024, 'Input too large')
    data = path.read_bytes()
    after = path.stat()
    require((attrs.st_ino, attrs.st_size, attrs.st_mtime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns), 'Input changed')
    return data, {'size': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'inode': attrs.st_ino,
                  'device': attrs.st_dev, 'hard_link_count': attrs.st_nlink, 'reparse': False}


class Qcow:
    def __init__(self, data):
        self.data = data
        require(len(data) >= 104, 'Short header')
        fields = struct.unpack_from('>IIQIIQIIQQIIQQQQII', data)
        keys = ('magic', 'version', 'backing_offset', 'backing_length', 'cluster_bits', 'virtual_size',
                'crypt_method', 'l1_size', 'l1_offset', 'refcount_offset', 'refcount_clusters',
                'snapshot_count', 'snapshot_offset', 'incompatible', 'compatible', 'autoclear',
                'refcount_order', 'header_length')
        self.header = h = dict(zip(keys, fields))
        require(h['magic'] == 0x514649FB and h['version'] == 3, 'Not supported QCOW2 v3')
        require(h['cluster_bits'] == 16 and h['virtual_size'] == 8 << 30, 'Unexpected geometry')
        require(all(h[key] == 0 for key in ('backing_offset', 'backing_length', 'crypt_method',
                                          'snapshot_count', 'snapshot_offset', 'incompatible', 'compatible', 'autoclear')),
                'Backing, encryption, snapshots or optional features rejected')
        require(h['refcount_order'] == 4 and h['header_length'] == 104, 'Unsupported header/refcounts')
        self.cluster = C = 65536
        require(len(data) % C == 0, 'Partial physical cluster')
        require(h['l1_size'] == 16 and h['refcount_clusters'] == 1, 'Unexpected table dimensions')
        self.owned = {}
        self.own(0, 'header')
        self.own(h['l1_offset'], 'L1')
        self.own(h['refcount_offset'], 'refcount_table')
        # Permit only the non-operative feature-name extension in this profile.
        offset = h['header_length']
        self.extensions = []
        while True:
            require(offset + 8 <= C, 'Header extension bounds')
            kind, size = struct.unpack_from('>II', data, offset)
            offset += 8
            if kind == 0:
                require(size == 0 and not any(data[offset:C]), 'Nonempty header remainder')
                break
            require(kind == 0x6803F857 and size % 48 == 0 and offset + size <= C, 'Unsupported header extension')
            require(not self.extensions, 'Duplicate extension')
            self.extensions.append({'type': hex(kind), 'size': size})
            offset += (size + 7) // 8 * 8
        self.refcounts = {}
        for index, (pointer,) in enumerate(struct.iter_unpack('>Q', self.physical(h['refcount_offset'], C))):
            if not pointer:
                continue
            self.own(pointer, 'refcount_block')
            for j, (value,) in enumerate(struct.iter_unpack('>H', self.physical(pointer, C))):
                if value:
                    self.refcounts[index * (C // 2) + j] = value
        mask = 0x00FFFFFFFFFFFE00
        self.map = {}
        l1 = self.physical(h['l1_offset'], C)
        require(not any(l1[h['l1_size'] * 8:]), 'Nonempty L1 padding')
        for i in range(h['l1_size']):
            word = struct.unpack_from('>Q', l1, i * 8)[0]
            require(not word & ~(mask | (1 << 63)), 'L1 reserved bits')
            pointer = word & mask
            if not pointer:
                require(word == 0, 'Invalid unallocated L1')
                continue
            require(word & (1 << 63), 'Shared L2 table rejected')
            self.own(pointer, 'L2')
            for j, (item,) in enumerate(struct.iter_unpack('>Q', self.physical(pointer, C))):
                require(not item & ~(mask | (1 << 63) | 1), 'Compressed/reserved L2 entry rejected')
                host = item & mask
                guest = (i * (C // 8) + j) * C
                if host:
                    require(item & (1 << 63) and not item & 1, 'Shared/zero preallocation rejected')
                    self.own(host, 'guest_data')
                    self.map[guest] = host
                else:
                    require(item in (0, 1), 'Invalid unallocated L2')
        expected = {offset // C: 1 for offset in self.owned}
        require(self.refcounts == expected, 'Refcounts do not exactly match metadata/data allocation')
        require(set(self.owned) == set(range(0, len(data), C)), 'Orphan/unaccounted physical cluster')

    def own(self, offset, role):
        require(offset % self.cluster == 0 and 0 <= offset < len(self.data), 'Physical alignment/bounds')
        require(offset not in self.owned, 'Physical cluster alias')
        self.owned[offset] = role

    def physical(self, offset, length):
        require(0 <= offset <= offset + length <= len(self.data), 'Physical bounds')
        return self.data[offset:offset + length]

    def read(self, offset, length):
        require(0 <= offset <= offset + length <= self.header['virtual_size'], 'Guest bounds')
        require(length <= 2 * 1024 * 1024, 'Bounded read limit')
        result = bytearray()
        while length:
            base, within = divmod(offset, self.cluster)
            base *= self.cluster
            amount = min(length, self.cluster - within)
            host = self.map.get(base)
            result += self.physical(host + within, amount) if host is not None else bytes(amount)
            offset += amount
            length -= amount
        return bytes(result)


def inspect_partition(disk, letter, start, size):
    header = disk.read(start, 4096)
    require(header[:4] == b'FATX', 'Missing FATX signature')
    serial, sectors, root = struct.unpack_from('<III', header, 4)
    require(sectors == 32 and root == 1, 'Unexpected FATX geometry')
    # This supplied image's empty partition-name/padding pattern, not a claim
    # that every FATX implementation must initialize padding identically.
    require(header[16:18] == bytes(2) and header[18:] == bytes([255]) * 4078,
            'Unexpected FATX superblock extra data')
    C = sectors * 512
    width = 2 if size // C < 65525 else 4
    fat_size = ((size // C + 1) * width + 4095) // 4096 * 4096
    fat = disk.read(start + 4096, fat_size)
    code = '<H' if width == 2 else '<I'
    values = [v[0] for v in struct.iter_unpack(code, fat)]
    endmark = (1 << (width * 8)) - 1
    require(values[0] == endmark - 7, 'Unexpected reserved FAT marker')
    data_start = start + 4096 + fat_size
    max_cluster = (size - 4096 - fat_size) // C
    require(not any(values[max_cluster + 1:]), 'Nonzero FAT padding')
    owned = set()
    tree = []
    allowed = [(start, data_start)]
    deleted = 0
    unused_formatter_slots = []

    def chain(first):
        result = []
        seen = set()
        while True:
            require(1 <= first <= max_cluster and first not in seen, 'FAT chain bounds/cycle')
            seen.add(first)
            require(len(seen) <= 1024, 'FAT chain bound exceeded')
            result.append(first)
            nxt = values[first]
            # FATX implementations use the FFF8..FFFF / FFFFFFF8..FFFFFFFF
            # terminal range, including both forms present in this input.
            if endmark - 7 <= nxt <= endmark:
                break
            first = nxt
        require(not owned.intersection(result), 'FAT crosslinked chains')
        owned.update(result)
        return result

    def visit(name, first, is_dir, file_size, depth):
        nonlocal deleted
        require(depth <= 8 and len(tree) <= 256, 'Directory bound exceeded')
        clusters = chain(first)
        if not is_dir:
            require(0 < file_size <= len(clusters) * C and len(clusters) == (file_size + C - 1) // C, 'File allocation mismatch')
        body = bytearray()
        for cluster in clusters:
            pos = data_start + (cluster - 1) * C
            allowed.append((pos, pos + C))
            body += disk.read(pos, C)
        record = {'path': name, 'directory': is_dir, 'first_cluster': first, 'clusters': clusters, 'size': file_size}
        tree.append(record)
        if not is_dir:
            payload = bytes(body[:file_size])
            require(all(value in (0, 255) for value in body[file_size:]), 'Nonblank file slack')
            record.update(sha256=hashlib.sha256(payload).hexdigest(), magic4=payload[:4].hex())
            return
        names = set()
        for offset in range(0, len(body), 64):
            entry = body[offset:offset + 64]
            n, attr = entry[:2]
            if n in (0, 255):
                for tail_offset in range(offset, len(body), 64):
                    tail = body[tail_offset:tail_offset + 64]
                    if all(value in (0, 255) for value in tail):
                        continue
                    # The two empty child directories have inert unused slots.
                    # Permit only the observed self/parent cluster pattern;
                    # never skip arbitrary bytes after a directory terminator.
                    require(name in ('E:/TDATA', 'E:/UDATA') and tail_offset in (0, 64),
                            'Unrecognized nonblank unused directory slot')
                    expected = bytearray([255] * 64)
                    expected[1] = 16
                    struct.pack_into('<I', expected, 44, first if tail_offset == 0 else 0)
                    require(tail == expected, 'Unexpected unused directory slot fields')
                    unused_formatter_slots.append({'path': name, 'offset': tail_offset,
                                                   'name_length': 255, 'attributes': 16,
                                                   'cluster': first if tail_offset == 0 else 0})
                return
            if n == 229:
                deleted += 1
                raise ValueError('Deleted directory record found')
            require(1 <= n <= 42 and not attr & 0xC0, 'Invalid directory entry')
            raw_name = bytes(entry[2:2 + n])
            require(all(32 <= value < 127 for value in raw_name), 'Non-ASCII directory name')
            child = raw_name.decode('ascii')
            require(child not in ('.', '..') and not any(c in child for c in '/\\:'), 'Unsafe directory name')
            require(child.casefold() not in names, 'Duplicate directory name')
            names.add(child.casefold())
            first_child, child_size = struct.unpack_from('<II', entry, 44)
            visit(name.rstrip('/') + '/' + child, first_child, bool(attr & 16), child_size, depth + 1)
        raise ValueError('Directory terminator not found')

    visit(letter + ':/', root, True, 0, 0)
    allocated = {i for i in range(1, max_cluster + 1) if values[i] != 0}
    require(allocated == owned, 'FAT orphan allocation')
    return {'letter': letter, 'start': start, 'size': size, 'cluster_size': C, 'fat_width': width * 8,
            'fat_bytes': fat_size, 'allocated_clusters': len(allocated), 'deleted_entries': deleted,
            'unused_formatter_slots': unused_formatter_slots, 'tree': tree}, allowed


def inspect(data, expect_dashboard=True):
    disk = Qcow(data)
    config = disk.read(0, 0x80000)
    require(config == bytes(0x600) + b'BRFR' + bytes(0x80000 - 0x604),
            'Disk config contains data beyond the BRFR signature')
    partitions, allowed = [], [(0, 0x80000)]
    for args in PARTITIONS:
        result, spans = inspect_partition(disk, *args)
        partitions.append(result)
        allowed.extend(spans)
    expected_paths = {'X': ['X:/'], 'Y': ['Y:/'], 'Z': ['Z:/'],
                      'C': ['C:/', 'C:/xboxdash.xbe'] if expect_dashboard else ['C:/'],
                      'E': ['E:/', 'E:/TDATA', 'E:/UDATA']}
    for part in partitions:
        require([item['path'] for item in part['tree']] == expected_paths[part['letter']],
                'Unexpected active files/directories in supplied clean profile')
    require(sum(len(part['unused_formatter_slots']) for part in partitions) == 4,
            'Unexpected formatter-slot count')
    allowed.sort()
    # Check every byte of every physically mapped guest cluster outside accounted
    # metadata/allocated filesystem clusters. Unmapped guest bytes are proven zero.
    outside_bytes = 0
    for guest, host in disk.map.items():
        payload = disk.physical(host, disk.cluster)
        ranges = [(max(a, guest) - guest, min(b, guest + disk.cluster) - guest)
                  for a, b in allowed if a < guest + disk.cluster and b > guest]
        cursor = 0
        for a, b in ranges:
            require(all(v in (0, 255) for v in payload[cursor:a]), 'Unexpected bytes in unallocated guest space')
            outside_bytes += max(0, a - cursor)
            cursor = max(cursor, b)
        require(all(v in (0, 255) for v in payload[cursor:]), 'Unexpected trailing free-space bytes')
        outside_bytes += len(payload) - cursor
    return {'qcow2_header': disk.header, 'header_extensions': disk.extensions,
            'physical_clusters': len(disk.owned), 'mapped_guest_clusters': len(disk.map),
            'refcounts_exact': True, 'physical_aliases': False, 'orphan_physical_clusters': False,
            'disk_config_area_zero_except_brfr': True,
            'outside_known_structures_blank_bytes_checked': outside_bytes,
            'partitions': partitions}


if __name__ == '__main__':
    data, identity = safe_identity(SOURCE)
    require(identity['sha256'] == PIN, 'Supplied input pin changed')
    result = inspect(data)
    result['source_identity'] = identity
    with (ROOT / 'QCOW_FATX_INSPECTION.json').open('x', encoding='utf8') as output:
        json.dump(result, output, indent=2)
        output.write('\n')
    print(json.dumps(result, indent=2))
