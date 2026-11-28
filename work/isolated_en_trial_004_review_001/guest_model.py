"""Independent reviewer fake: an in-memory model of the guest's group-loader control flow.

Invented addresses and bytes only. No socket, emulator, process or OS handle.

Model (from the reviewer's own disassembly of the ISO017 XBE slice):
  dispatcher 0x175118..0x17525B: EBP = 0x3824C0 + job*0x54, EBX = descriptor,
  call 0x1947A0 at 0x175205 (return 0x17520A).
  0x1947A0 type-4 branch: 0x1947BC mov eax,[ebx+0xc] ; 0x1947BF lea ecx,[esp+0x10]
  ... call 0x1F54B0 at 0x1947E4 (return 0x1947E9).
  0x1F54B0: per texture, call [0x393730] at 0x1F558C, return 0x1F5592 (add esp,0xc).
Program order per type-4 descriptor: TXD site once, READER once per texture, DICT once.
"""
from collections import namedtuple

READER = 0x1F5592
DICT = 0x1947E9
TXD = 0x1947BF
ENTRY = 0x1D8CB0
JOBS = 0x382480
CURSOR0 = 0x3824C0
COUNT = 0x382478
ORDER = ('eax', 'ecx', 'edx', 'ebx', 'esp', 'ebp', 'esi', 'edi', 'eip')  # i386 g order

Txd = namedtuple('Txd', 'job name hash length textures')


def frame(data):
    return b'$' + data + b'#' + ('%02x' % (sum(data) & 255)).encode()


def iso017_txds(order=None):
    """ISO017 shape: 8 character groups (1-3 textures), global_common (200), global_en (73)."""
    chars = ['lam', 'ninja', 'samurai', 'spanky', 'lucy', 'chi', 'captain', 'xui']
    out = []
    jobs = order if order is not None else list(range(8))
    for j in jobs:
        out.append(Txd(j, 'global_%s_offline.group' % chars[j], 0xA0000000 + j,
                       40000 + j, ['c%d_t%d' % (j, k) for k in range(1 + j % 3)]))
    out.append(Txd(8, 'global_common.group', 0xE5020657, 2623872,
                   ['common_%03d' % k for k in range(200)]))
    out.append(Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, en_names()))
    return out


def en_names(index=68, total=73):
    names = ['en_%02d' % k for k in range(total)]
    if index is not None:
        names[index] = 'fe_font_simple'
    return names


class Guest:
    """GDB-RSP fake driven by a program model, with strict command checking."""

    def __init__(self, txds, *, job_count=16, zero=(), fragment=False, mem_override=None,
                 reg_override=None, step_override=None, end='timeout', vcpu=b'1',
                 allowed_traps=(READER, DICT, TXD)):
        self.txds = list(txds)
        self.fragment = fragment
        self.zero = set(zero)              # program indices whose first 's' is zero progress
        self.reg_override = reg_override or {}   # program index -> dict of regs
        self.step_override = step_override or {}  # program index -> dict of regs after step
        self.end = end
        self.vcpu = vcpu
        self.allowed = {('%s1,%x,1' % (z, pc)).encode() for z in 'Zz' for pc in allowed_traps}
        self.mem = {}
        self.traps = set()
        self.pending = b''
        self.buffer = b''
        self.commands = []
        self.closed = 0
        self.violations = []
        self.read_log = []
        self.stopped_sites = []
        self.wrapper_owner = {}
        self.ext_offset = 0x40
        self._build(job_count)
        for a, v in (mem_override or {}).items():
            self.put(a, v)
        self.pos = -1          # index into self.program of current stop (-1 = entry)
        self.passed = True     # current site already executed (stepped or trap absent)
        self.zero_used = set()
        self.regs = self._regs_entry()

    # ---------------- memory ----------------
    def put(self, a, data):
        if isinstance(data, int):
            data = data.to_bytes(4, 'little')
        for i, b in enumerate(data):
            self.mem[a + i] = b

    def _build(self, job_count):
        self.put(READER, b'\x83\xc4\x0c')
        self.put(DICT, b'\x8d\x54\x24\x30')
        self.put(TXD - 3, b'\x8b\x43\x0c\x8d\x4c\x24\x10')
        self.put(COUNT, job_count)
        self.put(0x393730, 0x207220)
        self.put(0x393670, self.ext_offset)
        self.program = []
        self.slot = []
        self.desc_of = []
        seen = {}
        for k, t in enumerate(self.txds):
            occ = seen.get(t.job, 0)
            seen[t.job] = occ + 1
            slot = t.job * 64 + occ
            self.slot.append(slot)
            cursor = CURSOR0 + t.job * 0x54
            rec = JOBS + t.job * 0x54
            self.put(rec, (t.name.encode() + b'\0').ljust(0x40, b'\0'))
            group = 0x10000000 + slot * 0x10000
            base = group + 0x1000
            desc = base  # TXD is descriptor 0 in both inspected groups
            self.desc_of.append(desc)
            self.put(cursor, group)
            self.put(cursor + 0xC, b'\0\0')
            self.put(group + 0x220, 58)
            self.put(group + 0x224, base)
            self.put(desc, t.hash)
            self.put(desc + 8, 2)
            self.put(desc + 12, t.length)
            self.put(desc + 0x10, 0)
            self.put(desc + 20, b'\x04\0')
            loader_esp = 0x00D00000 - slot * 0x1000
            p = loader_esp - 0x50   # reader-return ESP: 0x1947BF ESP=E-0x18, reader ESP=E-0x68
            stream = 0x02000000 + slot * 0x100
            dict_obj = 0x02800000 + slot * 0x100
            self.put(p, stream)
            self.put(p + 4, p + 0x20)
            self.put(p + 8, 0x1234)
            self.put(p + 0x2C, DICT)
            self.put(p + 0x68, 0x17520A)
            common = dict(ebx=desc, ebp=cursor, edi=0x00777000, edx=0)
            self.program.append(('TXD', k, None, dict(common, eip=TXD, eax=t.length, ecx=0x11,
                                                      esp=loader_esp, esi=0x03000000 + slot)))
            for i, name in enumerate(t.textures):
                self.program.append(('READER', k, i, dict(common, eip=READER, eax=1, ecx=0x22,
                                                          esp=p, esi=dict_obj, edi=stream)))
            self.program.append(('DICT', k, None, dict(common, eip=DICT, eax=dict_obj, ecx=0x33,
                                                       esp=p + 0x30, esi=dict_obj, edi=stream)))
            self.txds[k] = t._replace()
            setattr(self, 'p_%d' % k, p)

    def _texture(self, k, i):
        t = self.txds[k]
        p = getattr(self, 'p_%d' % k)
        w = self.wrapper_addr(k, i)
        self.wrapper_owner[w] = (k, i)
        raster = w + 0x80
        self.put(p + 0x20, w)
        self.put(w, raster)
        self.put(w + 4, 0)
        self.put(w + 0x54, 1)
        self.put(w + 0x10, (t.textures[i].encode() + b'\0').ljust(15, b'\0')[:15])
        if t.textures[i] == 'fe_font_simple':
            self.put(raster + 0xC, 512)
            self.put(raster + 0x10, 2048)
            self.put(raster + 0x14, 32)
            ext = raster + self.ext_offset
            native = 0x05000000 + self.slot[k] * 0x100
            self.put(ext, native)
            self.put(ext + 0x11, b'\x0f')
            self.put(ext + 0x14, b'\x01')
            for off, val in ((0, 0x00040001), (8, 0), (12, 0x1234), (16, 0x5678)):
                self.put(native + off, val)

    def wrapper_addr(self, k, i):
        return 0x20000000 + self.slot[k] * 0x10000 + i * 0x100

    # ---------------- registers ----------------
    def _regs_entry(self):
        return dict(eax=0, ecx=0, edx=0, ebx=0, esp=0x00E00000, ebp=0, esi=0, edi=0, eip=ENTRY)

    def packet(self):
        data = bytearray(344)
        for n, k in enumerate(ORDER):
            data[n * 4:n * 4 + 4] = (self.regs[k] & 0xFFFFFFFF).to_bytes(4, 'little')
        data[36:40] = (0x202).to_bytes(4, 'little')
        return data.hex().encode()

    def _enter(self, idx):
        kind, k, i, regs = self.program[idx]
        self.pos = idx
        self.passed = False
        self.regs = dict(regs)
        self.regs.update(self.reg_override.get(idx, {}))
        if kind == 'READER':
            self._texture(k, i)
        self.stopped_sites.append((kind, k, i))

    def _site_pc(self, idx):
        return {'TXD': TXD, 'READER': READER, 'DICT': DICT}[self.program[idx][0]]

    def cont(self):
        if self.pos >= 0 and not self.passed and self._site_pc(self.pos) in self.traps:
            # QEMU TCG: breakpoint at current PC is re-reported without retiring it.
            self.stopped_sites.append(('REHIT',) + self.program[self.pos][1:3])
            return b'T05thread:%s;' % self.vcpu
        start = self.pos + 1
        for idx in range(start, len(self.program)):
            if self._site_pc(idx) in self.traps:
                self._enter(idx)
                return b'T05thread:%s;' % self.vcpu
        self.pos = len(self.program)
        return None if self.end == 'timeout' else b'W00'

    def step(self):
        if self.pos < 0 or self.pos >= len(self.program):
            self.violations.append('step_outside_program')
            return None
        pc = self._site_pc(self.pos)
        if pc in self.traps:
            self.violations.append('step_with_trap_installed')
        if self.pos in self.zero and self.pos not in self.zero_used:
            self.zero_used.add(self.pos)
            return b'T05thread:%s;' % self.vcpu
        kind = self.program[self.pos][0]
        if kind == 'TXD':
            self.regs['eip'] += 4
            self.regs['ecx'] = (self.regs['esp'] + 0x10) & 0xFFFFFFFF
        elif kind == 'READER':
            self.regs['eip'] += 3
            self.regs['esp'] += 12
        else:
            self.violations.append('step_at_dict')
            self.regs['eip'] += 4
            self.regs['edx'] = self.regs['esp'] + 0x30
        self.regs.update(self.step_override.get(self.pos, {}))
        self.passed = True
        return b'T05thread:%s;' % self.vcpu

    # ---------------- wire ----------------
    def send(self, data, timeout):
        if data == b'+':
            return 1
        n = min(len(data), 3) if self.fragment else len(data)
        self.pending += data[:n]
        if b'#' not in self.pending or len(self.pending.split(b'#')[-1]) < 2:
            return n
        cmd = self.pending[1:-3]
        self.pending = b''
        self.commands.append(cmd)
        answer = self.handle(cmd)
        self.buffer = b'+' + (frame(answer) if answer is not None else b'')
        return n

    def handle(self, cmd):
        if cmd == b'qqemu.PhyMemMode':
            return b'0'
        if cmd == b'qqemu.sstep':
            return b'0x7'
        if cmd == b'g':
            return self.packet()
        if cmd == b'c':
            return self.cont()
        if cmd == b's':
            return self.step()
        if cmd[:2] in (b'Z1', b'z1'):
            if cmd not in self.allowed:
                self.violations.append('trap_outside_set:' + cmd.decode())
                return b'E01'
            pc = int(cmd.split(b',')[1], 16)
            if cmd[:1] == b'Z':
                if pc in self.traps:
                    self.violations.append('double_insert')
                self.traps.add(pc)
            else:
                if pc not in self.traps:
                    self.violations.append('remove_absent')
                self.traps.discard(pc)
            return b'OK'
        if cmd[:1] == b'm':
            a, l = (int(v, 16) for v in cmd[1:].split(b','))
            self.read_log.append((a, l, self.pos))
            try:
                return bytes(self.mem[a + i] for i in range(l)).hex().encode()
            except KeyError:
                return b'E14'
        self.violations.append('forbidden:' + repr(cmd))
        return b''

    def recv(self, cap, timeout):
        if not self.buffer:
            raise TimeoutError('guest model: no reply')
        data = self.buffer[:cap]
        self.buffer = self.buffer[cap:]
        return data

    def close(self, timeout):
        self.closed += 1

    # ---------------- helpers for assertions ----------------
    def wrapper_reads(self):
        """(address slot, texture_i) for every read that touched a wrapper/raster region."""
        out = set()
        for a, l, _ in self.read_log:
            for w, owner in self.wrapper_owner.items():
                if w <= a < w + 0x100:
                    out.add((self.slot[owner[0]], owner[1]))
        return out
