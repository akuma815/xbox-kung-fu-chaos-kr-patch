"""XBE helpers: section table, VA<->file, disassembly."""
import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32


class Xbe:
    def __init__(self, data):
        self.d = bytearray(data)
        self.base = struct.unpack_from('<I', data, 0x104)[0]
        n = struct.unpack_from('<I', data, 0x11C)[0]; sh = struct.unpack_from('<I', data, 0x120)[0] - self.base
        self.secs = []
        for i in range(n):
            o = sh + 56 * i
            flags, va, vsz, raw, rsz, nameaddr = struct.unpack_from('<6I', data, o)
            name = bytes(data[nameaddr - self.base:nameaddr - self.base + 16]).split(b'\0')[0].decode()
            self.secs.append(dict(name=name, flags=flags, va=va, vsz=vsz, raw=raw, rsz=rsz, hdr=o, digest_off=o + 36))

    def off(self, va):
        for s in self.secs:
            if s['va'] <= va < s['va'] + s['rsz']:
                return s['raw'] + va - s['va']
        raise ValueError(hex(va))

    def sec(self, name):
        return next(s for s in self.secs if s['name'] == name)

    def read(self, va, n):
        o = self.off(va); return bytes(self.d[o:o + n])

    def write(self, va, b):
        o = self.off(va); self.d[o:o + len(b)] = b

    def dis(self, va, n=64, count=0):
        md = Cs(CS_ARCH_X86, CS_MODE_32)
        return [f'{i.address:08X}: {i.bytes.hex():<20} {i.mnemonic} {i.op_str}' for i in md.disasm(self.read(va, n), va, count)]
