"""Independent review tests for isolated_en_trial_005 (offline, fakes only).

Run from a SCRATCH COPY of tree/work/: this folder must sit beside
isolated_en_trial_004/ and isolated_en_trial_005/. No socket, process, xemu or
Win32 call is made. Candidate dir can be overridden with EN005_DIR (used by the
mutation driver to point at mutated copies).
"""
import importlib.util
import os
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
C005 = Path(os.environ.get('EN005_DIR', HERE.parent / 'isolated_en_trial_005')).resolve()
C004 = (HERE.parent / 'isolated_en_trial_004').resolve()
sys.path.insert(0, str(C005))

import probe as P5                                   # noqa: E402  candidate
from test_probe import Fake, ANNEX                   # noqa: E402  candidate fakes
from test_zero_progress import ZPFake, _patch_g      # noqa: E402
from test_txd_phase import COMMON, CHARS             # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P4 = load('probe_004_baseline', C004 / 'probe.py')


class CountingClock:
    """Deterministic monotonic clock; records every call."""
    def __init__(self, step=1e-6):
        self.t = 0.; self.step = step; self.calls = 0

    def __call__(self):
        self.calls += 1; self.t += self.step
        return self.t


def drive(mod, scenario, clock=None):
    kind, kw = scenario
    f = _patch_g(ZPFake(**kw)) if kind == 'zp' else Fake(**kw)
    clock = clock or CountingClock()
    r = mod.Probe(f, ANNEX, 90., clock=clock).run()
    return r, f, clock


def strip(events):
    return [{k: v for k, v in e.items() if k != 'elapsed_s'} for e in events]


SCENARIOS = {
    'font_first': ('plain', dict(names=['fe_font_simple'])),
    'font_late_with_txds': ('plain', dict(names=['a', 'b', 'fe_font_simple'], txds=CHARS + [COMMON])),
    'txd_wrong_length': ('plain', dict(names=['fe_font_simple'], regs_override={('txd', 0): {'eax': 2115584}})),
    'fault_send': ('plain', dict(fault=(b'g', 'send'))),
    'fault_checksum': ('plain', dict(fault=((b'c', 2), 'checksum'))),
    'close_uncertain': ('plain', dict(fault=('close', 'uncertain'))),
    'zp_one': ('zp', dict(plan={(0, 1): 'zero'})),
    'zp_site_3': ('zp', dict(plan={(0, n): 'zero' for n in (1, 2, 3)})),
    'zp_site_4': ('zp', dict(plan={(0, n): 'zero' for n in (1, 2, 3, 4)})),
    'zp_flags': ('zp', dict(plan={(0, 1): 'flags'})),
    'zp_handler': ('zp', dict(plan={(0, 1): 'handler'})),
    'zp_total_8': ('zp', dict(names=['o'] * 4 + ['fe_font_simple'],
                              plan={(i, n): 'zero' for i in range(4) for n in (1, 2)})),
}


class Differential(unittest.TestCase):
    """005 vs 004 probe: identical commands/reads/results except elapsed_s (and limit)."""

    def test_identical_within_old_limit(self):
        for name, sc in SCENARIOS.items():
            with self.subTest(name=name):
                r4, f4, c4 = drive(P4, sc)
                r5, f5, c5 = drive(P5, sc)
                self.assertEqual(f4.commands, f5.commands)
                self.assertEqual(c4.calls, c5.calls, 'clock call count changed')
                for k in set(r4) | set(r5):
                    if k == 'events':
                        self.assertEqual(strip(r4[k]), strip(r5[k]))
                    else:
                        self.assertEqual(r4.get(k), r5.get(k), k)
                self.assertTrue(all('elapsed_s' not in e for e in r4['events']))
                self.assertTrue(all('elapsed_s' in e for e in r5['events']))

    def test_nine_to_48_diverge_only_at_old_limit(self):
        sc = ('zp', dict(names=['o'] * 5 + ['fe_font_simple'],
                         plan={(i, n): 'zero' for i in range(5) for n in (1, 2)}))  # 10 zp
        r4, f4, _ = drive(P4, sc)
        r5, f5, _ = drive(P5, sc)
        self.assertIn('ZERO_PROGRESS_RUN_LIMIT', r4['error'])
        self.assertEqual(r5['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r5)
        n = len(f4.commands)
        self.assertEqual(f4.commands, f5.commands[:n])        # same prefix up to 004 stop
        self.assertEqual(strip(r4['events']), strip(r5['events'])[:len(r4['events'])])


class RunLimitBoundary(unittest.TestCase):
    def zp_run(self, total):
        groups, rem = divmod(total, 2)
        names = ['o'] * (groups + rem) + ['fe_font_simple']
        plan = {(i, n): 'zero' for i in range(groups) for n in (1, 2)}
        if rem: plan[(groups, 1)] = 'zero'
        r, f, _ = drive(P5, ('zp', dict(names=names, plan=plan)))
        return r, f

    def test_constants(self):
        self.assertEqual(P5.MAX_ZERO_PROGRESS_PER_RUN, 48)
        self.assertEqual(P5.MAX_ZERO_PROGRESS_PER_SITE, 3)
        self.assertEqual(P5.MAX_EVENTS, 274)
        self.assertEqual((P5.MAX_HITS, P5.MAX_TXD_HITS, P5.MAX_MEMORY), (80, 32, 16384))

    def test_47_and_48_pass_49_terminal(self):
        for total, ok in ((47, True), (48, True), (49, False)):
            with self.subTest(total=total):
                r, f = self.zp_run(total)
                zp = [e for e in r['events'] if e['kind'] == 'zero_progress_step']
                if ok:
                    self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r.get('error'))
                    self.assertEqual(len(zp), total)
                else:
                    self.assertEqual(r['status'], 'UNRESOLVED')
                    self.assertIn('ZERO_PROGRESS_RUN_LIMIT', r['error'])
                    self.assertEqual(len(zp), 49)
                    self.assertEqual(f.commands[-1], b'g')   # no re-send after the 49th
                    self.assertTrue(all(e['zero_progress_consecutive'] <= 2 for e in zp))

    def test_site_limit_still_three_under_high_run_budget(self):
        names = ['o'] * 10 + ['fe_font_simple']
        plan = {(i, 1): 'zero' for i in range(10)}
        plan.update({(10, n): 'zero' for n in (1, 2, 3, 4)})
        r, f, _ = drive(P5, ('zp', dict(names=names, plan=plan)))
        self.assertIn('ZERO_PROGRESS_SITE_LIMIT', r['error'])
        zp = [e for e in r['events'] if e['kind'] == 'zero_progress_step']
        self.assertEqual(len(zp), 14)
        self.assertEqual(zp[-1]['zero_progress_consecutive'], 4)

    def test_event_budget_never_binds_before_component_limits(self):
        # Max reachable events: 32 txd + 31 txd steps + 80 reader + 80 steps + 1 dict + 48 zp
        self.assertLessEqual(32 + 31 + 80 + 80 + 1 + 48, P5.MAX_EVENTS)


class ElapsedField(unittest.TestCase):
    def test_elapsed_equals_probe_clock_difference(self):
        clock = CountingClock(step=0.0005)
        seen = []
        orig = P5.Probe.now

        def spy(self):
            v = orig(self); seen.append(v); return v
        P5.Probe.now = spy
        try:
            r, f, _ = drive(P5, SCENARIOS['font_late_with_txds'], clock)
        finally:
            P5.Probe.now = orig
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        start = seen[0]
        for e in r['events']:
            self.assertIs(type(e['elapsed_s']), float)
            self.assertIn(round(e['elapsed_s'] + start, 3), {round(v, 3) for v in seen})
        el = [e['elapsed_s'] for e in r['events']]
        self.assertEqual(el, sorted(el))
        self.assertGreater(el[0], 0)

    def test_integer_clock_records_int_not_float(self):
        # Informational: an int clock (accepted by now()) yields int elapsed_s.
        f = Fake(names=['fe_font_simple'])
        r = P5.Probe(f, ANNEX, 90, clock=lambda: 0).run()
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertTrue(all(type(e['elapsed_s']) is int for e in r['events']))

    def test_invalid_or_reversed_clock_fails_closed_before_any_event(self):
        for bad in (float('nan'), float('inf'), 'x'):
            f = Fake(); r = P5.Probe(f, ANNEX, 90., clock=lambda b=bad: b).run()
            self.assertEqual(r['status'], 'UNRESOLVED'); self.assertFalse(f.commands)
            self.assertEqual(r['events'], []); self.assertEqual(f.closed, 1)

    def test_request_outside_run_sends_nothing(self):
        f = Fake(); p = P5.Probe(f, ANNEX, 90., clock=lambda: 0.)
        with self.assertRaises(AttributeError):     # no deadline before run(); no bytes sent
            p.request(b'c', True)
        self.assertFalse(f.commands)
        self.assertFalse(hasattr(p, 'run_started'))

    def test_run_started_set_before_first_request(self):
        src = (C005 / 'probe.py').read_text()
        body = src[src.index('    def run(self):'):]
        self.assertLess(body.index('self.run_started=started'), body.index('self.request('))
        self.assertLess(body.index('self.run_started=started'), body.index('self.deadline='))
        self.assertEqual(src.count('run_started'), 2)
        self.assertNotIn('time.time', src)


class TransportGuard(unittest.TestCase):
    def setUp(self):
        self.T = load('wot_005_review', C005 / 'windows_owned_transport.py')

    def admit(self, n_events):
        class Stub:
            used = True; state = 'stopped'; commands = ['g']; reads = []
            memory_bytes = 0; hits = 0; txd_hits = 0
            def remaining(self): return 10.
        s = Stub(); s.events = [{}] * n_events
        ch = self.T._OwnedChannel.__new__(self.T._OwnedChannel)
        ch._en_probe = s; ch._en_cursor = 0; ch._en_control = False
        ch._admit_en(b'g')
        return ch

    def test_guard_matches_probe_max_events(self):
        self.assertEqual(self.admit(P5.MAX_EVENTS)._en_cursor, 1)
        with self.assertRaises(self.T.DiscoveryError):
            self.admit(P5.MAX_EVENTS + 1)
        for n in (234, 235, 273):
            self.assertEqual(self.admit(n)._en_cursor, 1)

    def test_only_guard_changed_vs_004(self):
        a = (C004 / 'windows_owned_transport.py').read_text().splitlines()
        b = (C005 / 'windows_owned_transport.py').read_text().splitlines()
        diff = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual(len(a), len(b)); self.assertEqual(len(diff), 1)
        self.assertEqual(diff[0][0].replace('234', '274'), diff[0][1])


class WireBudget(unittest.TestCase):
    def test_g_reply_cost_model(self):
        # one 'g' costs '+' ack + '$'+688+'#'+2 = 692 inbound bytes in the probe count.
        r, f, _ = drive(P5, SCENARIOS['font_first'])
        self.assertLess(r['wire_bytes'], 262144)
        g = sum(1 for c in r['commands'] if c == 'g')
        self.assertGreaterEqual(r['wire_bytes'], 693 * g)


if __name__ == '__main__':
    unittest.main()
