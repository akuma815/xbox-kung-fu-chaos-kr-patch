"""Independent review tests for isolated_en_trial_004 (file-only; invented bytes only).

No xemu, socket, process or Win32 call. The candidate package directory is taken from
REVIEW_CANDIDATE_DIR (default ../isolated_en_trial_004); the 003 baseline from
REVIEW_BASELINE_DIR (default ../isolated_en_trial_003). Run with PYTHONDONTWRITEBYTECODE=1
from a scratch copy so nothing is written into reviewed folders.
"""
import importlib.util
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAND = Path(os.environ.get('REVIEW_CANDIDATE_DIR', HERE.parent / 'isolated_en_trial_004')).resolve()
BASE = Path(os.environ.get('REVIEW_BASELINE_DIR', HERE.parent / 'isolated_en_trial_003')).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(CAND))

import probe as P4                                   # noqa: E402  candidate
from guest_model import (Guest, Txd, iso017_txds, en_names, READER, DICT, TXD,  # noqa: E402
                         CURSOR0)

ANNEX = (CAND.parent / 'isolated_xemu_launch_003/i386-32bit.xml').read_bytes()


def load_baseline():
    spec = importlib.util.spec_from_file_location('probe_baseline_003', BASE / 'probe.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P3 = load_baseline()
# Differential baseline: 003's reader logic with only its budgets raised to 004's values
# (003's 64-hit budget is precisely what 004 replaces; nothing else is changed).
P3.MAX_HITS = P4.MAX_HITS
P3.MAX_EVENTS = P4.MAX_EVENTS
ALLOWED_FIXED = {b'g', b'qqemu.PhyMemMode', b'qqemu.sstep', b'c', b's'}
ALLOWED_TRAPS = {('%s1,%x,1' % (z, pc)).encode() for z in 'Zz' for pc in (READER, DICT, TXD)}


def run(mod, guest, deadline=90.):
    p = mod.Probe(guest, ANNEX, deadline, clock=lambda: 0.)
    r = p.run()
    return r, p


def kinds(r, kind):
    return [e for e in r['events'] if e.get('kind') == kind]


class Base(unittest.TestCase):
    def assertWellFormed(self, g, r):
        self.assertEqual(g.closed, 1)
        self.assertEqual(g.violations, [], g.violations)
        for c in g.commands:
            ok = c in ALLOWED_FIXED or c in ALLOWED_TRAPS or (c[:1] == b'm' and c.count(b',') == 1)
            self.assertTrue(ok, c)
        for x in r['reads']:
            self.assertTrue(1 <= x['size'] <= 16, x)


class Iso017Shape(Base):
    def test_iso017_direct(self):
        g = Guest(iso017_txds())
        r, p = run(P4, g)
        self.assertWellFormed(g, r)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))
        txd = kinds(r, 'txd')
        self.assertEqual(len(txd), 10)
        self.assertEqual([e.get('rejection') for e in txd], ['other_group_txd'] * 9 + [None])
        self.assertEqual(txd[-1]['job_index'], 10)
        readers = kinds(r, 'reader')
        self.assertEqual(len(readers), 73)
        self.assertEqual([e['ordinal'] for e in readers if e.get('selected')], [69])
        self.assertEqual((p.hits, p.txd_hits), (73, 10))
        # 9 non-EN TXD stop+step, 1 EN TXD stop, 73 reader stop+step, 1 dictionary stop
        self.assertEqual(len(r['events']), 9 * 2 + 1 + 73 * 2 + 1)
        self.assertEqual(r['traps'], {READER: 'absent', DICT: 'absent', TXD: 'absent'})
        self.assertTrue(all(c['result'] == 'OK' for c in r['controls']))
        # Reader trap never installed before the EN TXD is selected and its TXD trap removed.
        zr = g.commands.index(b'Z1,1f5592,1')
        self.assertEqual(g.commands[zr - 1], b'z1,1947bf,1')
        self.assertEqual(g.commands.count(b'Z1,1f5592,1'), 1 + 73)
        # Never stopped inside non-EN TXD texture loops; never read any non-EN wrapper.
        self.assertEqual({k for kind, k, i in g.stopped_sites if kind == 'READER'}, {9})
        self.assertTrue(all(sl == g.slot[9] for sl, i in g.wrapper_reads()))
        self.assertLess(r['memory_bytes'], 16384)
        self.assertLess(r['wire_bytes'], 262144)
        self.last_commands = len(g.commands)

    def test_non_en_txd_reads_are_minimal(self):
        g = Guest(iso017_txds())
        r, p = run(P4, g)
        for ev, e in enumerate(r['events']):
            if e.get('kind') == 'txd' and e.get('rejection'):
                purposes = [x['purpose'] for x in r['reads'] if x['event'] == ev + 1]
                self.assertEqual(purposes, ['active_job_count', 'txd_job_name', 'step_instruction'])
        # Phase A never reads descriptor+0xC (EAX is used instead).
        en_desc = g.desc_of[9]
        txd_reads = [(a, l) for a, l, pos in g.read_log if 0 <= pos < len(g.program) and g.program[pos][0] == 'TXD']
        self.assertNotIn((en_desc + 12, 4), txd_reads)
        self.assertIn((en_desc, 4), txd_reads)  # hash read only at the EN TXD
        self.assertEqual(sum(1 for a, l in txd_reads if l == 4 and 0x10000000 <= a < 0x20000000), 1)

    def test_interleaved_job_order_like_trial003(self):
        g = Guest(iso017_txds(order=[2, 0, 1, 3, 4, 5, 6, 7]))
        r, p = run(P4, g)
        self.assertWellFormed(g, r)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))

    def test_zero_progress_on_txd_and_reader_steps(self):
        g0 = Guest(iso017_txds())
        txd_idx = [i for i, s in enumerate(g0.program) if s[0] == 'TXD'][:4]
        rd_idx = [i for i, s in enumerate(g0.program) if s[0] == 'READER' and s[1] == 9][:4]
        g = Guest(iso017_txds(), zero=txd_idx + rd_idx)
        r, p = run(P4, g)
        self.assertWellFormed(g, r)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))
        self.assertEqual(len(kinds(r, 'zero_progress_step')), 8)
        g = Guest(iso017_txds(), zero=txd_idx + rd_idx + [rd_idx[-1] + 1])
        r, p = run(P4, g)
        self.assertIn('ZERO_PROGRESS_RUN_LIMIT', r['error'])


class PhaseLogic(Base):
    def test_txd_step_lets_ecx_change_only(self):
        g0 = Guest(iso017_txds())
        first_txd = 0
        base = dict(g0.program[first_txd][3])
        for ch in ({'eax': 1}, {'ebx': 4}, {'ebp': CURSOR0 + 5 * 0x54}, {'esi': 9}, {'edi': 9},
                   {'esp': base['esp'] + 4}, {'eip': TXD + 3}, {'eip': TXD}):
            with self.subTest(change=ch):
                g = Guest(iso017_txds(), step_override={first_txd: ch})
                r, p = run(P4, g)
                self.assertEqual(r['status'], 'UNRESOLVED')
                self.assertEqual(r['traps'][TXD], 'absent')
                self.assertNotIn(b'Z1,1f5592,1', g.commands)

    def test_txd_after_selection_is_terminal(self):
        p = P4.Probe(None, ANNEX, 90.)
        p.en_txd = {'ebx': 1, 'ebp': 2, 'job_index': 0}
        p.events.append({'kind': 'stop'})
        with self.assertRaises(P4.Stop) as cm:
            p.txd(dict(eip=TXD, eax=0, ebx=0, ebp=CURSOR0, esp=0, esi=0, edi=0))
        self.assertIn('TXD_AFTER_SELECTION', str(cm.exception))
        self.assertEqual(p.reads, [])

    def test_reader_stop_before_selection_is_unowned(self):
        # A spurious reader-site stop while only the TXD trap is owned.
        class Spurious(Guest):
            def cont(self):
                if not self.stopped_sites:
                    for idx, s in enumerate(self.program):
                        if s[0] == 'READER':
                            self._enter(idx)
                            return b'T05thread:1;'
                return super().cont()
        g = Spurious(iso017_txds())
        r, p = run(P4, g)
        self.assertIn('UNOWNED_STOP', r['error'])
        self.assertEqual(g.commands[-1], b'g')
        self.assertEqual(r['traps'][TXD], 'installed')

    def test_reader_direct_call_without_selection(self):
        p = P4.Probe(None, ANNEX, 90.)
        p.events.append({'kind': 'stop'})
        with self.assertRaises(P4.Stop) as cm:
            p.reader(dict(eip=READER, eax=1, ebx=1, ebp=CURSOR0, esp=0x1000, esi=0, edi=0))
        self.assertIn('READER_OUTSIDE_SELECTED_TXD', str(cm.exception))
        self.assertEqual(p.reads, [])

    def test_font_missing_then_foreign_reader_terminal_no_foreign_wrapper_reads(self):
        txds = iso017_txds()
        txds[-1] = txds[-1]._replace(textures=en_names(index=None))
        txds.append(Txd(13, 'front_end.group', 0x12345678, 999, ['fe_font_simple', 'x']))
        g = Guest(txds)
        r, p = run(P4, g)
        self.assertIn('READER_OUTSIDE_SELECTED_TXD', r['error'])
        self.assertEqual(len(kinds(r, 'reader')), 73)
        self.assertTrue(all(sl == g.slot[9] for sl, i in g.wrapper_reads()))
        self.assertEqual(r['traps'][READER], 'installed')  # left to owner cleanup, no removal attempt

    def test_reader_with_selected_ebx_but_other_ebp_terminal(self):
        g0 = Guest(iso017_txds())
        first_en_reader = next(i for i, s in enumerate(g0.program) if s[0] == 'READER' and s[1] == 9)
        for change in ({'ebp': CURSOR0 + 11 * 0x54}, {'ebx': g0.desc_of[8]}):
            with self.subTest(change=change):
                g = Guest(iso017_txds(), reg_override={first_en_reader + 3: change})
                r, p = run(P4, g)
                self.assertIn('READER_OUTSIDE_SELECTED_TXD', r['error'])
                self.assertEqual(len(kinds(r, 'reader')), 3)  # guard precedes event labelling
                self.assertEqual(g.commands[-1], b'g')

    def test_second_en_txd_in_same_job_after_selection(self):
        txds = iso017_txds()
        txds[-1] = txds[-1]._replace(textures=en_names(index=None))
        txds.append(Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, en_names()))
        g = Guest(txds)
        r, p = run(P4, g)
        self.assertIn('READER_OUTSIDE_SELECTED_TXD', r['error'])

    def test_en_name_bytes_exact(self):
        for name in ('global_en.groupX', 'global_EN.group', 'global_fr.group', 'global_en.grou'):
            with self.subTest(name=name):
                txds = iso017_txds()
                txds[-1] = txds[-1]._replace(name=name)
                g = Guest(txds)
                r, p = run(P4, g)
                self.assertEqual(r['status'], 'UNRESOLVED')
                self.assertNotIn(b'Z1,1f5592,1', g.commands)
                self.assertEqual(kinds(r, 'txd')[-1].get('rejection'), 'other_group_txd')

    def test_hash_and_length_and_cursor(self):
        cases = [({'hash': 0x5EF60DA2}, 'EN_GROUP_TXD_HASH'), ({'length': 1772712}, 'EN_TXD_LENGTH')]
        for change, why in cases:
            with self.subTest(change=change):
                txds = iso017_txds()
                txds[-1] = txds[-1]._replace(**change)
                g = Guest(txds)
                r, p = run(P4, g)
                self.assertIn(why, r['error'])
                self.assertNotIn(b'Z1,1f5592,1', g.commands)
                self.assertEqual(r['traps'][TXD], 'installed')
        for count in (0, 10, 193):
            with self.subTest(count=count):
                g = Guest(iso017_txds(), job_count=count)
                r, p = run(P4, g)
                self.assertIn('TXD_JOB_INDEX', r['error'])

    def test_uncertain_txd_trap_controls_never_retried(self):
        for cmd, nth in ((b'Z1,1947bf,1', 1), (b'Z1,1947bf,1', 2), (b'z1,1947bf,1', 1),
                         (b'z1,1947bf,1', 10), (b'Z1,1f5592,1', 1)):
            for mode in ('noreply', 'error', 'checksum'):
                with self.subTest(cmd=cmd, nth=nth, mode=mode):
                    class Faulty(Guest):
                        seen = 0

                        def handle(self, c):
                            a = super().handle(c)
                            if c == cmd:
                                Faulty.seen += 1
                                if Faulty.seen == nth:
                                    self.fault_hit = True
                                    return {'noreply': None, 'error': b'E22', 'checksum': a}[mode]
                            return a

                        def send(self, data, timeout):
                            n = super().send(data, timeout)
                            if getattr(self, 'fault_hit', False) and mode == 'checksum' and self.buffer:
                                self.buffer = self.buffer[:-2] + b'zz'
                                self.fault_hit = False
                            return n
                    Faulty.seen = 0
                    g = Faulty(iso017_txds())
                    r, p = run(P4, g)
                    self.assertEqual(r['status'], 'UNRESOLVED')
                    self.assertEqual(g.commands.count(cmd), nth)
                    self.assertEqual(g.commands[-1], cmd)
                    self.assertTrue(r['controls'][-1]['result'] == 'uncertain')

    def test_budget_accounting_separate(self):
        # 31 rejected TXDs + EN TXD (=32 TXD hits) and 80 reader hits with font last -> pass.
        many = [Txd(1 + i % 7, 'global_x.group', 0x2000 + i, 100 + i, ['a']) for i in range(31)]
        en = Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, en_names(index=79, total=80))
        g = Guest(many + [en])
        r, p = run(P4, g)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))
        self.assertEqual((p.txd_hits, p.hits), (32, 80))
        self.assertLessEqual(len(r['events']), P4.MAX_EVENTS)
        # One more TXD -> TXD budget; one more texture before the font -> reader budget.
        g = Guest([Txd(1, 'global_x.group', 0x9, 1, ['a'])] + many + [en])
        r, p = run(P4, g)
        self.assertIn('TXD_HIT_BUDGET', r['error'])
        en81 = en._replace(textures=en_names(index=80, total=81))
        g = Guest(many + [en81])
        r, p = run(P4, g)
        self.assertIn('READER_HIT_BUDGET', r['error'])

    def test_constants_pinned(self):
        self.assertEqual((P4.READER, P4.DICT, P4.TXD), (READER, DICT, TXD))
        self.assertEqual((P4.MAX_HITS, P4.MAX_TXD_HITS, P4.MAX_EVENTS), (80, 32, 234))
        self.assertEqual(P4.STEP_SITES[TXD], (b'\x8d\x4c\x24\x10', 0, ('eax', 'ebx', 'ebp', 'esi', 'edi')))
        self.assertEqual(P4.STEP_SITES[READER], (b'\x83\xc4\x0c', 12, ('eax', 'ebx', 'ebp', 'esi', 'edi')))
        self.assertNotIn(DICT, P4.STEP_SITES)


class Differential(Base):
    """Phase B (004, after TXD selection) must equal 003's reader behaviour on the EN TXD."""

    def pair(self, textures, *, en_mem=None, en_regs=None, en_steps=None, en_zero=()):
        en = Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, textures)
        others = iso017_txds()[:9]
        # 003 guest: only the EN TXD (003 would otherwise stop in other groups' textures).
        g3 = Guest([en])
        g4 = Guest(others + [en])
        off4 = len(g4.program) - len(g3.program)

        def remap(d, off, g):
            return {k + off: v for k, v in (d or {}).items()}
        g3.reg_override = remap(en_regs, 0, g3)
        g4.reg_override = remap(en_regs, off4, g4)
        g3.step_override = remap(en_steps, 0, g3)
        g4.step_override = remap(en_steps, off4, g4)
        g3.zero = {i for i in en_zero}
        g4.zero = {i + off4 for i in en_zero}
        if en_mem:
            for g in (g3, g4):
                k = len(g.txds) - 1
                for (rel, val) in en_mem(g, k).items():
                    g.put(rel, val)
        r3, p3 = run(P3, g3)
        r4, p4 = run(P4, g4)
        return (r3, p3, g3), (r4, p4, g4)

    @staticmethod
    def tail(commands):
        i = commands.index(b'Z1,1f5592,1')
        return commands[i + 1:]

    @staticmethod
    def reader_events(r):
        out = []
        started = False
        for e in r['events']:
            if e.get('kind') == 'reader' or e.get('pc') == READER or started:
                started = True
                out.append({k: v for k, v in e.items()})
        return out

    @staticmethod
    def reader_reads(r, first_event):
        return [(x['address'], x['size'], x['purpose']) for x in r['reads'] if x['event'] > first_event]

    def compare(self, a, b, success):
        (r3, p3, g3), (r4, p4, g4) = a, b
        self.assertEqual(r3['status'], r4['status'], (r3.get('error'), r4.get('error')))
        self.assertEqual(r3.get('error'), r4.get('error'))
        t3, t4 = self.tail(g3.commands), self.tail(g4.commands)
        if success:
            self.assertEqual(t4, t3 + [b'm1947bc,7'])
        else:
            self.assertEqual(t4, t3)
        e3 = self.reader_events(r3)
        e4 = self.reader_events(r4)
        self.assertEqual(e3, e4)
        f3 = len(r3['events']) - len(e3)
        f4 = len(r4['events']) - len(e4)
        rr3 = self.reader_reads(r3, f3)
        rr4 = self.reader_reads(r4, f4)
        if success:
            self.assertEqual(rr4[:-1], rr3)
            self.assertEqual(rr4[-1], (0x1947bc, 7, 'final_code'))
        else:
            self.assertEqual(rr4, rr3)
        self.assertEqual(r3.get('selected'), r4.get('selected'))
        self.assertEqual(p3.hits, p4.hits)
        self.assertEqual(g3.wrapper_reads(), g4.wrapper_reads())

    def test_success_sequences(self):
        for idx, total in ((68, 73), (0, 73), (72, 73), (0, 1), (40, 64)):
            with self.subTest(idx=idx, total=total):
                a, b = self.pair(en_names(idx, total))
                self.assertEqual(b[0]['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', b[0].get('error'))
                self.compare(a, b, True)

    def test_failure_sequences(self):
        names = en_names(68, 73)
        cases = {
            'reader_failed_before_selection': dict(en_regs={5: {'eax': 0}}, ok=True),
            'reader_failed_at_font': dict(en_regs={69: {'eax': 0}}, ok=False),
            'reader_result_2': dict(en_regs={3: {'eax': 2}}, ok=False),
            'invocation_changed_after_selection': dict(en_regs={71: {'esi': 5}}, ok=False),
            'step_eax_changed': dict(en_steps={7: {'eax': 9}}, ok=False),
            'zero_progress_reader': dict(en_zero=(3, 10, 70), ok=True),
            'raster_width': dict(en_mem=lambda g, k: {0x04000000 + k * 0x10000 + 68 * 0x100 + 0x80 + 0xC: 0}, ok=False, lazy=True),
            'dictionary_result': dict(en_regs={74: {'eax': 1}}, ok=False),
            'caller_guard_everywhere': dict(en_mem=lambda g, k: {getattr(g, 'p_%d' % k) + 0x2C: 0}, ok=False),
        }
        for name, c in cases.items():
            with self.subTest(case=name):
                if c.get('lazy'):
                    # raster written lazily on texture entry; patch via subclass hook
                    a, b = self._pair_raster_width(names)
                else:
                    a, b = self.pair(names, en_mem=c.get('en_mem'), en_regs=c.get('en_regs'),
                                     en_steps=c.get('en_steps'), en_zero=c.get('en_zero', ()))
                self.assertEqual(a[0]['status'] == 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', c['ok'],
                                 (a[0].get('error'), b[0].get('error')))
                self.compare(a, b, c['ok'])

    def _pair_raster_width(self, names):
        import guest_model

        class BadRaster(guest_model.Guest):
            def _texture(self, k, i):
                super()._texture(k, i)
                if self.txds[k].textures[i] == 'fe_font_simple':
                    self.put(self.wrapper_addr(k, i) + 0x80 + 0xC, 256)
        en = Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, names)
        g3 = BadRaster([en])
        g4 = BadRaster(iso017_txds()[:9] + [en])
        r3, p3 = run(P3, g3)
        r4, p4 = run(P4, g4)
        return (r3, p3, g3), (r4, p4, g4)


class FullChain(Base):
    """Through the real _OwnedChannel admission (windows_owned_transport) with fakes."""

    def chain(self, guest):
        from test_en_chain import ChainWire, chain
        from test_entry_probe import FakeChannel
        return chain(ChainWire(FakeChannel(), guest))

    def test_iso017_full_chain(self):
        for fragment in (False, True):
            with self.subTest(fragment=fragment):
                g = Guest(iso017_txds(), fragment=fragment)
                er, r, e, en, ch, api, w, record = self.chain(g)
                self.assertEqual(er['status'], 'SYNTHETIC_ENTRY_SEQUENCE_PASS', er)
                self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))
                self.assertEqual(g.violations, [])
                self.assertEqual(len(kinds(r, 'txd')), 10)
                self.assertEqual(len(kinds(r, 'reader')), 73)
                self.assertEqual([e2['ordinal'] for e2 in kinds(r, 'reader') if e2.get('selected')], [69])
                self.assertEqual(ch._en_cursor, len(en.commands))
                self.assertLessEqual(ch._en_received, 262144)
                self.assertEqual(w.closed, 1)
                self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_worst_case_full_chain(self):
        many = [Txd(1 + i % 7, 'global_x.group', 0x2000 + i, 100 + i, ['a']) for i in range(31)]
        en = Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, en_names(index=79, total=80))
        g0 = Guest(many + [en])
        zero = [i for i, s in enumerate(g0.program) if s[0] == 'TXD' and s[1] < 31][:4]
        zero += [i for i, s in enumerate(g0.program) if s[0] == 'READER' and s[1] == 31][:4]
        g = Guest(many + [en], zero=zero)
        er, r, e, en_p, ch, api, w, record = self.chain(g)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))
        self.assertEqual(len(r['events']), 31 * 2 + 1 + 80 * 2 + 8 + 1)
        self.assertLessEqual(ch._en_received, 262144)
        self.assertLess(ch._en_cursor, 12000)

    def test_transport_guards_are_live_backstops(self):
        # Loosen only the probe's own limit at runtime; the transport must refuse the next command.
        import probe as live
        for attr, value, txds in (
                ('MAX_TXD_HITS', 40, [Txd(1, 'global_x.group', 0x2000 + i, 1, ['a']) for i in range(33)]
                 + [iso017_txds()[-1]]),
                ('MAX_HITS', 90, [Txd(10, 'global_en.group', 0x5EF60DA1, 3607720, en_names(index=None, total=82))])):
            with self.subTest(attr=attr):
                old = getattr(live, attr)
                setattr(live, attr, value)
                try:
                    g = Guest(txds)
                    er, r, e, en, ch, api, w, record = self.chain(g)
                finally:
                    setattr(live, attr, old)
                self.assertEqual(r['status'], 'UNRESOLVED')
                self.assertIn('Finite EN budget exceeded', r['error'])
                self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_transport_whitelist_matches_probe_trap_set(self):
        import inspect
        import re
        import windows_owned_transport as T
        src = inspect.getsource(T._OwnedChannel._admit_en)
        fixed = set(re.findall(rb"b'([^']+)'", src.split('if payload not in fixed')[0].encode()))
        traps = {x for x in fixed if x[:2] in (b'Z1', b'z1')}
        self.assertEqual(traps, ALLOWED_TRAPS)
        self.assertEqual(fixed - traps, ALLOWED_FIXED)


if __name__ == '__main__':
    unittest.main(verbosity=2)
