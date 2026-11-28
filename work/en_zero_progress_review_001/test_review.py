"""Independent reviewer tests for en_zero_progress_probe_001 (offline, invented bytes).

No socket, process, emulator or real RAM.  Uses its own full 344-byte register
model (all 50 annex registers, non-zero filler) instead of the author's fakes.
"""
import copy
import hashlib
import importlib.util
import json
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANNEX = (HERE.parent / 'isolated_xemu_launch_003/i386-32bit.xml').read_bytes()
CAND_SHA = '01d379c625fe2f053045339bd9aa651a9d5e5b236861dabfb90d2ff11377be92'
BASE_SHA = 'd949be25cab3a38403b57574bec0c84d37d4bf1310518fefc30667cdec7d554b'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CAND = load('probe_candidate', HERE / 'candidate/probe.py')
BASE = load('probe_baseline', HERE / 'baseline/probe.py')
READER, DICT, ENTRY = CAND.READER, CAND.DICT, CAND.ENTRY
NEW_FIELD = 'full_register_packet_identical_to_stop'

LAYOUT = []
_o = 0
for _r in ET.fromstring(ANNEX).findall('reg'):
    _s = int(_r.attrib['bitsize']) // 8
    LAYOUT.append((_r.attrib['name'], _o, _s))
    _o += _s
assert _o == 344
OFF = {n: (o, s) for n, o, s in LAYOUT}

P = 0x100000; W = 0x200000; R = 0x210000; GROUP = 0x220000; DESC = 0x230000
SEL = dict(esp=P, eax=1, ebx=DESC, ebp=0x3824c0, esi=0x240000, edi=0x250000)


def frame(d):
    return b'$' + d + b'#' + ('%02x' % (sum(d) & 255)).encode()


class RegFile:
    def __init__(self, seed):
        self.b = bytearray(344)
        for i in range(344):  # deterministic non-zero filler in every register
            self.b[i] = (seed * 131 + i * 17 + 1) % 255 + 1

    def set(self, name, v):
        o, s = OFF[name]
        self.b[o:o + s] = v.to_bytes(s, 'little')

    def get(self, name):
        o, s = OFF[name]
        return int.from_bytes(self.b[o:o + s], 'little')

    def flip(self, name, mask=1):
        o, _ = OFF[name]
        self.b[o] ^= mask


class Chan:
    """Independent fake RSP target.

    plan: {(hit_index, s_attempt): mode}. modes:
      ok        ADD ESP,12 retired: eip+3, esp+12, eflags changes
      zero      nothing retired (byte-identical register file)
      eflags/xmm/seg/fpu/cr2/mxcsr   eip unchanged, one other byte changes
      handler   interrupt-handler entry (eip elsewhere, esp-12)
      esp_only  eip unchanged, esp+12
      eip4      eip+4
    late: {(hit_index, s_attempt)}: clock jumps past deadline after that g reply.
    """

    def __init__(self, names=('fe_font_simple',), plan=None, fault=None, override=None,
                 regs_at=None, late=None, late_value=66., upper_g=False, frag=False,
                 tick=0.):
        self.names = list(names); self.plan = plan or {}; self.fault = fault
        self.override = override or {}; self.regs_at = regs_at or {}
        self.late = late or set(); self.late_value = late_value; self.upper_g = upper_g
        self.frag = frag; self.tick = tick
        self.t = 0.; self.commands = []; self.count = {}; self.buf = b''; self.pend = b''
        self.closed = 0; self.traps = set(); self.index = -1; self.attempt = {}
        self.violations = []; self.pending_late = False; self.jump_in = None; self.g_packets = []
        self.rf = RegFile(999); self.rf.set('eip', ENTRY)
        for k, v in SEL.items():
            self.rf.set(k, v)
        self.mem = {}
        self.put(READER, b'\x83\xc4\x0c'); self.put(DICT, b'\x8d\x54\x24\x30')
        for a, v in ((P + 0x2c, DICT), (P + 0x68, 0x17520a), (P + 4, P + 0x20), (P, SEL['edi']),
                     (P + 8, 77), (0x382478, 1), (SEL['ebp'], GROUP), (GROUP + 0x220, 1),
                     (GROUP + 0x224, DESC), (DESC, 0x5ef60da1), (DESC + 8, 2), (DESC + 12, 3607720),
                     (0x393730, 0x207220), (R + 12, 512), (R + 16, 2048), (R + 20, 32),
                     (0x393670, 0x40), (R + 0x40, 0x260000), (0x260000, 0x1040001),
                     (0x260008, 0), (0x26000c, 0x1234), (0x260010, 0x5678)):
            self.put(a, v.to_bytes(4, 'little'))
        self.put(SEL['ebp'] + 12, b'\0\0'); self.put(DESC + 20, b'\x04\0')
        self.put(SEL['ebp'] - 0x40, b'global_en.group\0')
        self.put(R + 0x51, b'\x0f'); self.put(R + 0x54, b'\x01')

    def clock(self):
        self.t += self.tick
        if self.jump_in is not None:
            # skip the ack's own post-send check, then jump past the deadline
            self.jump_in -= 1
            if self.jump_in < 0:
                self.jump_in = None; self.t = self.late_value
        return self.t

    def put(self, a, d):
        for i, x in enumerate(d):
            self.mem[a + i] = x

    def answer_for(self, cmd):
        if cmd == b'qqemu.PhyMemMode':
            return b'0'
        if cmd == b'qqemu.sstep':
            return b'0x7'
        if cmd[:2] in (b'Z1', b'z1'):
            pc = int(cmd.split(b',')[1], 16)
            if cmd[:1] == b'Z':
                if pc in self.traps: self.violations.append('double insert')
                self.traps.add(pc)
            else:
                if pc not in self.traps: self.violations.append('remove absent')
                self.traps.discard(pc)
            return b'OK'
        if cmd == b'c':
            if self.index >= 0 and READER not in self.traps and self.index < len(self.names):
                self.violations.append('c with reader trap absent')
            self.index += 1
            if self.index < len(self.names):
                self.rf = RegFile(self.index)  # every hit has a distinct full register file
                for k, v in SEL.items(): self.rf.set(k, v)
                self.rf.set('eip', READER)
                w = W + self.index * 0x100
                self.put(P + 0x20, w.to_bytes(4, 'little'))
                self.put(w, R.to_bytes(4, 'little')); self.put(w + 4, b'\0' * 4)
                self.put(w + 0x54, (1).to_bytes(4, 'little'))
                self.put(w + 0x10, (self.names[self.index].encode() + b'\0').ljust(15, b'\0')[:15])
            else:
                for k, v in SEL.items(): self.rf.set(k, v)
                self.rf.set('eip', DICT); self.rf.set('esp', P + 0x30); self.rf.set('eax', SEL['esi'])
            for k, v in self.regs_at.get(self.index, {}).items():
                self.rf.set(k, v)
            return b'T05thread:01;'
        if cmd == b's':
            if READER in self.traps: self.violations.append('s with reader trap installed')
            if self.rf.get('eip') != READER: self.violations.append('s away from reader')
            n = self.attempt.get(self.index, 0) + 1; self.attempt[self.index] = n
            mode = self.plan.get((self.index, n), 'ok')
            if (self.index, n) in self.late: self.arm_late = True
            rf = self.rf
            if mode == 'ok':
                rf.set('eip', READER + 3); rf.set('esp', rf.get('esp') + 12); rf.flip('eflags', 0x04)
            elif mode == 'zero':
                pass
            elif mode in ('eflags', 'xmm7', 'fs', 'fop', 'cr2', 'mxcsr', 'st7', 'ecx'):
                o, s = OFF[mode if mode != 'xmm7' else 'xmm7']
                rf.b[o + s - 1] ^= 0x80  # last byte of that register
            elif mode == 'handler':
                rf.set('eip', 0x80012340); rf.set('esp', rf.get('esp') - 12)
            elif mode == 'esp_only':
                rf.set('esp', rf.get('esp') + 12)
            elif mode == 'eip4':
                rf.set('eip', READER + 4); rf.set('esp', rf.get('esp') + 12)
            else:
                raise AssertionError(mode)
            return b'T05thread:01;'
        if cmd == b'g':
            pkt = bytes(self.rf.b); self.g_packets.append(pkt)
            if getattr(self, 'arm_late', False): self.arm_late = False; self.pending_late = True
            h = pkt.hex().encode()
            return h.upper() if self.upper_g else h
        if cmd.startswith(b'm'):
            a, l = (int(v, 16) for v in cmd[1:].split(b','))
            return bytes(self.mem[a + i] for i in range(l)).hex().encode()
        self.violations.append('forbidden ' + repr(cmd))
        raise AssertionError('forbidden command ' + repr(cmd))

    def send(self, data, timeout):
        if data == b'+':
            if self.pending_late and not self.buf:
                self.pending_late = False; self.jump_in = 1
            return 1
        n = min(len(data), 2) if self.frag else len(data)
        self.pend += data[:n]
        if b'#' not in self.pend or len(self.pend.split(b'#')[-1]) < 2:
            return n
        cmd = self.pend[1:-3]; self.pend = b''
        self.commands.append(cmd); self.count[cmd] = self.count.get(cmd, 0) + 1
        hit = (cmd, self.count[cmd])
        f = self.fault
        if f and f[0] in (cmd, hit) and f[1] == 'send':
            raise TimeoutError('uncertain send')
        ans = self.answer_for(cmd)
        ans = self.override.get(hit, self.override.get(cmd, ans))
        if f and f[0] in (cmd, hit):
            if f[1] == 'timeout': self.buf = b'+'; return n
            if f[1] == 'noack': self.buf = frame(ans); return n
            if f[1] == 'checksum': self.buf = b'+' + frame(ans)[:-2] + b'zz'; return n
            if f[1] == 'nack': self.buf = b'-'; return n
        if cmd == b'g' and self.pending_late is False:
            pass
        self.buf = b'+' + frame(ans)
        return n

    def recv(self, cap, timeout):
        if not self.buf:
            raise TimeoutError('fake: nothing buffered')
        d = self.buf[:cap]; self.buf = self.buf[cap:]
        return d

    def close(self, timeout):
        self.closed += 1


def run(mod, launch=90., **kw):
    ch = Chan(**kw)
    r = mod.Probe(ch, ANNEX, launch, clock=ch.clock).run()
    assert ch.closed == 1
    return r, ch


def strip(r):
    r = copy.deepcopy(r)
    for e in r.get('events', []):
        e.pop(NEW_FIELD, None)
    return r


def zp(r):
    return [e for e in r['events'] if e['kind'] == 'zero_progress_step']


OTHER_EN = lambda k: ['other'] * k + ['fe_font_simple']
OK = 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED'


class Pins(unittest.TestCase):
    def test_reviewed_bytes(self):
        self.assertEqual(hashlib.sha256((HERE / 'candidate/probe.py').read_bytes()).hexdigest(), CAND_SHA)
        self.assertEqual(hashlib.sha256((HERE / 'baseline/probe.py').read_bytes()).hexdigest(), BASE_SHA)
        self.assertEqual((HERE / 'candidate/probe.py').read_bytes(),
                         (HERE.parent / 'en_zero_progress_probe_001/probe.py').read_bytes())
        self.assertEqual((HERE / 'baseline/probe.py').read_bytes(),
                         (HERE.parent / 'base002/probe.py').read_bytes())

    def test_constants(self):
        self.assertEqual(CAND.MAX_ZERO_PROGRESS_PER_SITE, 3)
        self.assertEqual(CAND.MAX_ZERO_PROGRESS_PER_RUN, 8)
        self.assertEqual(CAND.MAX_EVENTS, 138); self.assertEqual(BASE.MAX_EVENTS, 130)
        for k in ('MAX_HITS', 'MAX_MEMORY', 'READER', 'DICT', 'ENTRY', 'ANNEX_SHA'):
            self.assertEqual(getattr(CAND, k), getattr(BASE, k), k)


def scenarios():
    """Scenarios with no zero-progress (Chan never yields an identical packet)."""
    out = []
    for names in (['fe_font_simple'], OTHER_EN(1), OTHER_EN(5), OTHER_EN(15), OTHER_EN(16),
                  ['other', 'fe_font_simple', 'later'], ['fe_font_simple', 'fe_font_simple'],
                  ['other'] * 63 + ['fe_font_simple'], ['other'] * 65):
        for frag in (False, True):
            out.append(dict(names=names, frag=frag))
    for mode in ('eflags', 'xmm7', 'fs', 'fop', 'cr2', 'mxcsr', 'st7', 'ecx', 'handler',
                 'esp_only', 'eip4'):
        for k in (0, 3):
            out.append(dict(names=OTHER_EN(4), plan={(k, 1): mode}))
    for cmd in (b'Z1,1f5592,1', b'Z1,1947e9,1', b'z1,1f5592,1', b'z1,1947e9,1', b'c', b's', b'g',
                b'm1f5592,3', b'qqemu.sstep'):
        for m in ('send', 'timeout', 'noack', 'checksum', 'nack'):
            out.append(dict(names=OTHER_EN(2), fault=(cmd, m)))
            out.append(dict(names=OTHER_EN(2), fault=((cmd, 2), m)))
    for ov in ({b's': b'T02thread:01;'}, {(b's', 2): b'T05thread:02;'}, {(b's', 1): b'W00'},
               {(b'g', 3): b'00' * 343}, {(b'g', 4): b'zz' * 344}, {b'qqemu.sstep': b'0x1'},
               {(b'm382480,10', 1): b'00' * 16}, {b'm200004,4': b'ff' * 4},
               {(b'c', 2): b'T05thread:02;'}, {b'qqemu.PhyMemMode': b'1'}):
        out.append(dict(names=OTHER_EN(2), override=ov))
    out.append(dict(names=OTHER_EN(2), regs_at={0: {'eax': 0}}))
    out.append(dict(names=OTHER_EN(2), regs_at={1: {'esp': 0xfffffff0}}))
    out.append(dict(names=['fe_font_simple'], regs_at={1: {'eax': 0}}))
    out.append(dict(names=['fe_font_simple', 'other'], regs_at={1: {'esi': 5}}))
    # clock advancing on every call: deadline lands mid-run at the same point in both.
    for tick, launch in ((0.05, 90.), (0.2, 90.), (0.37, 60.), (0.011, 30.)):
        out.append(dict(names=OTHER_EN(10), tick=tick, launch=launch))
    out.append(dict(names=OTHER_EN(2), launch=9.))
    out.append(dict(names=OTHER_EN(2), launch=91.))
    out.append(dict(names=OTHER_EN(2), upper_g=True))
    return out


class Differential(unittest.TestCase):
    def test_no_zero_progress_identical_to_baseline(self):
        sc = scenarios(); statuses = set()
        for kw in sc:
            with self.subTest(kw=repr(kw)[:160]):
                kwb = dict(kw); kwc = dict(kw)
                rb, cb = run(BASE, **kwb); rc, cc = run(CAND, **kwc)
                self.assertEqual(cb.commands, cc.commands)
                self.assertEqual(cb.violations, cc.violations)
                self.assertEqual(rb, strip(rc))
                statuses.add((rc['status'], rc.get('error', '')[:40]))
                # new field: only on step stops, always False when no zero-progress
                for e in rc['events']:
                    if NEW_FIELD in e:
                        self.assertIs(e[NEW_FIELD], False)
                        self.assertIn(e['control'], ('s',))
                    elif e.get('control') == 's' and 'selected_registers' in e:
                        self.fail('step event lacks new field')
                self.assertEqual(zp(rc), [])
        self.assertGreater(len(sc), 120)
        self.assertIn(OK, {s for s, _ in statuses})

    def test_differential_with_baseline_fake(self):
        # Also drive both probes with the frozen baseline Fake (all-zero filler).
        sys.modules['probe'] = BASE
        try:
            tp = load('base_test_probe', HERE.parent / 'base002/test_probe.py')
        finally:
            sys.modules.pop('probe', None)
        cases = [dict(names=n) for n in (['fe_font_simple'], ['other', 'fe_font_simple', 'later'])]
        cases += [dict(fault=(c, m)) for c in (b'c', b's', b'z1,1f5592,1') for m in ('send', 'timeout')]
        cases += [dict(regs_override={('step', 0): v}) for v in ({'eip': READER}, {'esp': P}, {'eax': 8})]
        cases += [dict(override={b's': b'T02thread:1;'}), dict(names=['other'] * 65)]
        for kw in cases:
            with self.subTest(kw=kw):
                fb = tp.Fake(**kw); fc = tp.Fake(**kw)
                rb = BASE.Probe(fb, ANNEX, 90., clock=lambda: 0.).run()
                rc = CAND.Probe(fc, ANNEX, 90., clock=lambda: 0.).run()
                self.assertEqual(fb.commands, fc.commands); self.assertEqual(rb, strip(rc))


class ZeroProgress(unittest.TestCase):
    def assertTerminal(self, r, ch, why):
        self.assertEqual(r['status'], 'UNRESOLVED'); self.assertIn(why, r['error'])
        self.assertEqual(ch.violations, [])

    def assertClean(self, r, ch):
        self.assertEqual(r['status'], OK, r.get('error'))
        self.assertEqual(ch.violations, [])
        self.assertEqual(r['traps'], {READER: 'absent', DICT: 'absent'})

    def rearm_slice(self, ch, hit):
        """Commands between the hit's step_instruction read and the next 'c'/end."""
        cs = ch.commands; seen = -1; start = None
        for i, c in enumerate(cs):
            if c == b'c': seen += 1
            if seen == hit and c == b'm1f5592,3' and start is None: start = i
            if start is not None and i > start and c == b'c': return cs[start:i]
        return cs[start:]

    def test_one_zero_then_ok_exact_sequence(self):
        r, ch = run(CAND, names=OTHER_EN(2), plan={(1, 1): 'zero'})
        self.assertClean(r, ch)
        self.assertEqual(self.rearm_slice(ch, 1),
                         [b'm1f5592,3', b'z1,1f5592,1', b's', b'g', b's', b'g', b'Z1,1f5592,1'])
        z = zp(r); self.assertEqual(len(z), 1)
        self.assertEqual((z[0]['pc'], z[0]['zero_progress_consecutive'], z[0]['zero_progress_total'],
                          z[0][NEW_FIELD]), (READER, 1, 1, True))
        self.assertEqual(len(r['controls']), 1 + 3 * 2 + 1 + 2)  # same ledger shape as without ZP
        r0, _ = run(CAND, names=OTHER_EN(2)); self.assertEqual(r['controls'], r0['controls'])

    def test_site_boundary_3_pass_4_fail(self):
        for k, expect in ((3, OK), (4, 'ZERO_PROGRESS_SITE_LIMIT')):
            with self.subTest(k=k):
                plan = {(0, n): 'zero' for n in range(1, k + 1)}
                r, ch = run(CAND, names=OTHER_EN(1), plan=plan)
                self.assertEqual(self.rearm_slice(ch, 0).count(b's'), 4)
                if expect == OK:
                    self.assertClean(r, ch)
                else:
                    self.assertTerminal(r, ch, expect)
                    self.assertEqual(ch.commands[-1], b'g'); self.assertEqual(r['traps'][READER], 'absent')
                    self.assertNotIn(b'Z1,1f5592,1', ch.commands[ch.commands.index(b'z1,1f5592,1'):])
                    self.assertEqual(r['controls'][-1], {'pc': READER, 'action': 'remove', 'result': 'OK'})

    def test_site_counter_resets_per_rearm(self):
        plan = {(i, n): 'zero' for i in range(2) for n in range(1, 4)}  # 3+3 =6
        r, ch = run(CAND, names=OTHER_EN(2), plan=plan)
        self.assertClean(r, ch)
        self.assertEqual([e['zero_progress_consecutive'] for e in zp(r)], [1, 2, 3, 1, 2, 3])
        self.assertEqual([e['zero_progress_total'] for e in zp(r)], list(range(1, 7)))

    def test_run_boundary_8_pass_9_fail(self):
        r, ch = run(CAND, names=OTHER_EN(3), plan={**{(i, n): 'zero' for i in range(2) for n in (1, 2, 3)},
                                                   (2, 1): 'zero', (2, 2): 'zero'})
        self.assertClean(r, ch); self.assertEqual(len(zp(r)), 8)
        r, ch = run(CAND, names=OTHER_EN(3), plan={(i, n): 'zero' for i in range(3) for n in (1, 2, 3)})
        self.assertTerminal(r, ch, 'ZERO_PROGRESS_RUN_LIMIT'); self.assertEqual(len(zp(r)), 9)
        self.assertEqual(zp(r)[-1]['zero_progress_consecutive'], 3)
        self.assertEqual(ch.commands[-1], b'g'); self.assertEqual(r['traps'][READER], 'absent')
        # 9th spread over many sites (1 each)
        r, ch = run(CAND, names=OTHER_EN(9), plan={(i, 1): 'zero' for i in range(9)})
        self.assertTerminal(r, ch, 'ZERO_PROGRESS_RUN_LIMIT')
        r, ch = run(CAND, names=OTHER_EN(9), plan={(i, 1): 'zero' for i in range(8)})
        self.assertClean(r, ch)

    def test_zero_then_other_byte_change_terminal(self):
        for mode in ('eflags', 'xmm7', 'fs', 'fop', 'cr2', 'mxcsr', 'st7', 'ecx', 'handler', 'esp_only'):
            for pre in (0, 1, 3):
                with self.subTest(mode=mode, pre=pre):
                    plan = {(0, n): 'zero' for n in range(1, pre + 1)}; plan[(0, pre + 1)] = mode
                    r, ch = run(CAND, names=OTHER_EN(1), plan=plan)
                    why = 'STEP_WRONG_PC'  # every such mode leaves EIP at pc or elsewhere
                    self.assertTerminal(r, ch, why)
                    self.assertEqual(ch.commands.count(b's'), pre + 1)
                    self.assertIs(r['events'][-1][NEW_FIELD], False)
                    self.assertEqual(r['events'][-1]['kind'], 'stop')
                    self.assertEqual(r['traps'][READER], 'absent')

    def test_stop_packet_is_per_hit_not_stale(self):
        # Hit 1's after-step packet equals hit 0's STOP packet (same eip) but not hit 1's.
        class Stale(Chan):
            def answer_for(s, cmd):
                a = Chan.answer_for(s, cmd)
                if cmd == b's' and s.index == 1 and s.attempt[1] == 1:
                    s.rf.b[:] = s.g_packets[1]  # g #2 = hit-0 stop packet (g #1 is entry)
                return a
        ch = Stale(names=OTHER_EN(2), plan={(1, 1): 'zero'})
        r = CAND.Probe(ch, ANNEX, 90., clock=ch.clock).run()
        self.assertEqual(ch.g_packets[1][32:36], READER.to_bytes(4, 'little'))
        self.assertTerminal(r, ch, 'STEP_WRONG_PC'); self.assertEqual(zp(r), [])
        # and the reverse: identical to its own stop packet after a prior ZP at another site
        r, ch = run(CAND, names=OTHER_EN(3), plan={(0, 1): 'zero', (2, 1): 'zero'})
        self.assertClean(r, ch); self.assertEqual(len(zp(r)), 2)

    def test_invalid_or_uncertain_restep_g(self):
        # g count: 1 entry, 2 stop, 3 after first s (zero), 4 after re-step.
        for bad in (b'00' * 343, b'zz' * 344, b'', b'E01', b'00' * 345):
            with self.subTest(bad=bad[:8]):
                r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero'}, override={(b'g', 4): bad})
                self.assertTerminal(r, ch, 'REGISTER_PACKET')
                self.assertEqual(ch.commands[-1], b'g'); self.assertEqual(ch.commands.count(b's'), 2)
                self.assertEqual(r['events'][-1]['kind'], 'stop')
                self.assertNotIn(NEW_FIELD, r['events'][-1])
                self.assertNotIn('selected_registers', r['events'][-1])
        for m in ('send', 'timeout', 'noack', 'checksum', 'nack'):
            with self.subTest(m=m):
                r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero'}, fault=((b'g', 4), m))
                self.assertEqual(r['status'], 'UNRESOLVED'); self.assertEqual(ch.commands[-1], b'g')
                self.assertEqual(ch.count[b'g'], 4)
        # invalid STOP g (before any step) is terminal before rearm
        r, ch = run(CAND, names=OTHER_EN(1), override={(b'g', 2): b'00' * 343})
        self.assertTerminal(r, ch, 'REGISTER_PACKET'); self.assertNotIn(b's', ch.commands)

    def test_uncased_hex_is_byte_comparison(self):
        r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero'}, upper_g=True)
        self.assertClean(r, ch); self.assertEqual(len(zp(r)), 1)
        # stop packet upper, after-step packet lower -> same bytes -> zero-progress
        low = lambda n: (b'g', n)
        ch = Chan(names=OTHER_EN(1), plan={(0, 1): 'zero'})
        orig = ch.answer_for
        def af(cmd):
            a = orig(cmd)
            return a.upper() if cmd == b'g' and ch.count[b'g'] == 2 else a
        ch.answer_for = af
        r = CAND.Probe(ch, ANNEX, 90., clock=ch.clock).run()
        self.assertClean(r, ch)

    def test_restep_control_failures_never_retried(self):
        for m in ('send', 'timeout', 'noack', 'checksum', 'nack'):
            with self.subTest(m=m):
                r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero'}, fault=((b's', 2), m))
                self.assertEqual(r['status'], 'UNRESOLVED'); self.assertEqual(ch.commands[-1], b's')
                self.assertEqual(ch.commands.count(b's'), 2)
                self.assertFalse(r['last_control_observation']['reply_received'])
                self.assertEqual(r['traps'][READER], 'absent')
        for reply, why in ((b'T02thread:01;', 'UNEXPECTED_STOP'), (b'T05thread:02;', 'VCPU_CHANGED'),
                           (b'W00', 'UNEXPECTED_STOP'), (b'T05thread:p1.01;', 'VCPU_CHANGED'),
                           (b'S05', 'UNEXPECTED_STOP')):
            with self.subTest(reply=reply):
                r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero'}, override={(b's', 2): reply})
                self.assertTerminal(r, ch, why); self.assertEqual(ch.commands[-1], b's')
                self.assertEqual(ch.count[b'g'], 3)

    def test_deadline_on_restep(self):
        # observation 65 s: clock jumps to 66 after first zero-progress g -> no re-step sent
        r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero'}, late={(0, 1)}, late_value=66.)
        self.assertTerminal(r, ch, 'OBSERVATION_DEADLINE'); self.assertEqual(ch.commands.count(b's'), 1)
        self.assertEqual(ch.commands[-1], b'g'); self.assertEqual(r['traps'][READER], 'absent')
        # launch budget: launch 50 -> deadline 40; 41 s is past it
        r, ch = run(CAND, launch=50., names=OTHER_EN(1), plan={(0, 1): 'zero'}, late={(0, 1)}, late_value=41.)
        self.assertTerminal(r, ch, 'OBSERVATION_DEADLINE'); self.assertEqual(ch.commands.count(b's'), 1)
        # 39 s is still inside: re-step proceeds
        r, ch = run(CAND, launch=50., names=OTHER_EN(1), plan={(0, 1): 'zero'}, late={(0, 1)}, late_value=39.)
        self.assertClean(r, ch)
        # deadline after second zero-progress: exactly 2 s total
        r, ch = run(CAND, names=OTHER_EN(1), plan={(0, 1): 'zero', (0, 2): 'zero'}, late={(0, 2)})
        self.assertTerminal(r, ch, 'OBSERVATION_DEADLINE'); self.assertEqual(ch.commands.count(b's'), 2)

    def test_never_continue_or_reinsert_before_success(self):
        plan = {(0, 1): 'zero', (0, 2): 'zero', (0, 3): 'zero'}
        r, ch = run(CAND, names=OTHER_EN(1), plan=plan)
        self.assertClean(r, ch)
        sl = self.rearm_slice(ch, 0)
        self.assertEqual(sl, [b'm1f5592,3', b'z1,1f5592,1'] + [b's', b'g'] * 4 + [b'Z1,1f5592,1'])
        kinds = {c[:1] for c in ch.commands}
        self.assertLessEqual(kinds, {b'q', b'g', b'm', b'Z', b'z', b'c', b's'})
        # no new memory reads: same read list as a run without zero-progress
        r0, _ = run(CAND, names=OTHER_EN(1))
        strip_ev = lambda rr: [(x['address'], x['size'], x['purpose']) for x in rr['reads']]
        self.assertEqual(strip_ev(r), strip_ev(r0)); self.assertEqual(r['memory_bytes'], r0['memory_bytes'])

    def test_zero_progress_after_selection_with_dict_trap(self):
        r, ch = run(CAND, names=['fe_font_simple', 'other'], plan={(0, 1): 'zero', (1, 1): 'zero'})
        self.assertClean(r, ch); self.assertEqual(len(zp(r)), 2)
        self.assertIsNotNone(r['selected'])

    def test_packet_never_in_results(self):
        r, ch = run(CAND, names=OTHER_EN(3), plan={(0, 1): 'zero', (1, 1): 'zero', (1, 2): 'zero'})
        self.assertClean(r, ch)
        text = json.dumps(r, default=str) + repr(r)
        for pkt in ch.g_packets:
            h = pkt.hex()
            for o in range(36, 344 - 8, 4):  # any 8-byte window of non-selected registers
                self.assertNotIn(h[2 * o:2 * o + 16], text.lower())
        for e in r['events']:
            for v in e.values():
                self.assertFalse(isinstance(v, (bytes, bytearray)))
        # error path too
        r, ch = run(CAND, names=OTHER_EN(1), plan={(0, n): 'zero' for n in range(1, 5)})
        text = json.dumps(r, default=str)
        self.assertNotIn(ch.g_packets[1].hex()[72:120], text.lower())

    def test_budgets_with_max_hits_and_max_zero_progress(self):
        names = ['other'] * 63 + ['fe_font_simple']  # 64 hits = MAX_HITS
        plan = {(i, n): 'zero' for i in (0, 20, 63) for n in (1, 2, 3) if (i, n) != (63, 3)}  # 8 total
        r, ch = run(CAND, names=names, plan=plan)
        self.assertClean(r, ch); self.assertEqual(len(zp(r)), 8)
        self.assertEqual(len(r['events']), 64 * 2 + 8 + 1)
        self.assertLessEqual(len(r['events']), CAND.MAX_EVENTS)
        self.assertLess(r['wire_bytes'], 262144 // 2)
        self.assertLessEqual(r['memory_bytes'], CAND.MAX_MEMORY)
        # 65 hits + 8 ZP: the hit budget, not the event budget, ends it
        r, ch = run(CAND, names=['other'] * 65, plan={(i, 1): 'zero' for i in range(8)})
        self.assertTerminal(r, ch, 'READER_HIT_BUDGET')
        # per-event memory budget: reads are attributed to the c-stop event; re-steps add none
        per = {}
        r, ch = run(CAND, names=OTHER_EN(1), plan={(1, 1): 'zero', (1, 2): 'zero'})
        for x in r['reads']: per[x['event']] = per.get(x['event'], 0) + x['size']
        self.assertTrue(all(v <= 512 for v in per.values()))
        sel_reads = [x for x in r['reads'] if x['purpose'] == 'step_instruction']
        self.assertEqual(len(sel_reads), 2)

    def test_event_budget_headroom_is_exactly_one(self):
        # worst case events = 64*2 + 8 + 1 (dict) = 137; the 65th c-stop also needs one slot
        self.assertEqual(64 * 2 + CAND.MAX_ZERO_PROGRESS_PER_RUN + 1, CAND.MAX_EVENTS - 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)


MUTANTS = {
    'site_limit_off_by_one': ("need(consecutive<=MAX_ZERO_PROGRESS_PER_SITE", "need(consecutive<MAX_ZERO_PROGRESS_PER_SITE"),
    'site_limit_loose': ("need(consecutive<=MAX_ZERO_PROGRESS_PER_SITE", "need(consecutive<=MAX_ZERO_PROGRESS_PER_SITE+1"),
    'run_limit_off_by_one': ("need(self.zero_progress_total<=MAX", "need(self.zero_progress_total<MAX"),
    'run_limit_loose': ("need(self.zero_progress_total<=MAX_ZERO_PROGRESS_PER_RUN", "need(self.zero_progress_total<=MAX_ZERO_PROGRESS_PER_RUN+1"),
    'eip_only': ("if not (after['eip']==pc and identical):", "if not (after['eip']==pc):"),
    'seven_regs_only': ("identical=self.last_register_packet==stop_packet", "identical=all(after[k]==self.selected_or_r[k] for k in after) if False else self.last_register_packet[:36]==stop_packet[:36]"),
    'stale_first_stop': ("stop_packet=self.last_register_packet\n", "stop_packet=getattr(self,'_first',None) or self.last_register_packet; self._first=stop_packet\n"),
    'reinsert_before_restep': ("            # Trap stays removed; re-issue only the same 's'. Never 'c' from here.",
                               "            self.trap(pc,True); self.trap(pc,False)"),
    'event_budget_137': ("MAX_EVENTS=130+MAX_ZERO_PROGRESS_PER_RUN", "MAX_EVENTS=129+MAX_ZERO_PROGRESS_PER_RUN"),
    'log_packet': ("self.events[-1]['full_register_packet_identical_to_stop']=identical",
                   "self.events[-1]['full_register_packet_identical_to_stop']=identical; self.events[-1]['pkt']=self.last_register_packet.hex()"),
}


class MutationSensitivity(unittest.TestCase):
    def test_each_mutant_is_killed(self):
        global CAND
        src = (HERE / 'candidate/probe.py').read_bytes().decode().replace('\r\n', '\n')
        orig = CAND; survivors = []
        try:
            for name, (a, b) in MUTANTS.items():
                self.assertEqual(src.count(a), 1, name)
                mod = type(sys)('mutant_' + name)
                exec(compile(src.replace(a, b), 'mutant_' + name, 'exec'), mod.__dict__)
                CAND = mod
                suite = unittest.TestSuite()
                for cls in (ZeroProgress,):
                    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
                res = unittest.TestResult(); suite.run(res)
                if not (res.failures or res.errors):
                    survivors.append(name)
        finally:
            CAND = orig
        self.assertEqual(survivors, [])
