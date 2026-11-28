"""Independent review tests for isolated_en_trial_006 (fakes only; no socket/process/emulator).

Run from a scratch COPY of the trial folder:  python -B -m unittest test_review_006
"""
import json
import unittest
import probe as probe_module
from probe import (Probe, TXD, FRAME_CALL, FRAME_RET, DRAIN_CALL, TEARDOWN, PHASE_C_SITES,
                   STEP_SITES, MAX_EVENTS, MAX_MEMORY, MAX_WIRE, MAX_FRAME_CALLS,
                   MAX_DRAIN_HITS, MAX_TEARDOWN_HITS, MAX_ZERO_PROGRESS_PER_RUN, FRAMES_TARGET)
from test_probe import Fake, ANNEX
from test_frame_trace import FrameFake, frame_plan, run, OBJ, SP, NATIVE

FORBIDDEN_PREFIXES = (b'M', b'X', b'P', b'G', b'Z0', b'z0', b'Z2', b'Z3', b'Z4', b'Q', b'D', b'k',
                      b'vCont', b'R', b'!', b'?', b'H', b'T', b'qRcmd')


class ZPFrameFake(FrameFake):
    """FrameFake that returns zero-progress steps (no register change) for chosen phase C rearms."""
    def __init__(self, plan, zp=None, token=b'T05thread:01;', **kw):
        super().__init__(plan, **kw)
        self.zp = dict(zp or {})  # phase_c stop ordinal -> number of zero-progress replies
        self.token = token
        self.put(0x382478, (64).to_bytes(4, 'little'))

    def send(self, data, timeout):
        if data.startswith(b'$s#') and self.regs['eip'] in PHASE_C_SITES:
            k = self.phase_c_stops - 1
            if self.zp.get(k, 0) > 0:
                self.zp[k] -= 1
                self.commands.append(b's'); self.count[b's'] = self.count.get(b's', 0) + 1
                assert self.regs['eip'] not in self.traps
                self.buffer = b'+' + probe_module.frame(self.token)
                return len(data)
        n = super().send(data, timeout)
        if self.buffer.startswith(b'+$T05thread:1;'):
            self.buffer = b'+' + probe_module.frame(self.token)
        return n


def worst_plan():
    plan = [('ret',)]                                    # trap installed mid-render
    plan += [('teardown', 0x400000 + i) for i in range(MAX_TEARDOWN_HITS)]
    plan += [('drain', 1, 9)] * (MAX_DRAIN_HITS - 3 * FRAMES_TARGET)   # outside frame (theoretical)
    for _ in range(MAX_FRAME_CALLS - FRAMES_TARGET):
        plan += [('call',), ('ret',)]
    for _ in range(FRAMES_TARGET):
        plan += [('call',), ('drain', 1, 7), ('drain', 1, 7), ('drain', 1, 7), ('ret',)]
    return plan


class Review006(unittest.TestCase):
    # ---- D1: early failure with frame_trace=True ----
    def test_early_failure_returns_structured_result_frame_trace(self):
        """Any failure before 'dictionary_done=False' must still return a result dict."""
        cases = {'sstep': dict(override={b'qqemu.sstep': b'0x3'}),
                 'txd_insert_nack': dict(fault=(b'Z1,1947bf,1', 'nack')),
                 'entry_pc': dict(override={(b'g', 1): b'00' * 344})}
        for name, kw in cases.items():
            with self.subTest(case=name):
                f = FrameFake([], **kw)
                p = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True)
                try:
                    r = p.run()
                except Exception as exc:  # noqa
                    self.fail('run() raised %s instead of returning a result (traps=%r)'
                              % (type(exc).__name__, p.traps))
                self.assertEqual(r['status'], 'UNRESOLVED')

    def test_early_failure_frame_trace_false_ok(self):
        f = Fake(override={b'qqemu.sstep': b'0x3'})
        r = Probe(f, ANNEX, 90., clock=lambda: 0.).run()
        self.assertEqual(r['status'], 'UNRESOLVED')

    # ---- budgets: theoretical worst case through probe's own limits ----
    def test_worst_case_events_wire_memory_commands(self):
        names = ['other'] * 79 + ['fe_font_simple']
        txds = [(i, 'global_c.group', 10 + i, 0x3000 + i) for i in range(1, 32)]
        # 48 zero-progress steps: 3 on each of the first 16 phase C rearms
        zp = {k: 3 for k in range(1, 17)}
        f = ZPFrameFake(worst_plan(), zp=zp, names=names, txds=txds)
        p = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True)
        r = p.run()
        self.assertEqual(r['status'], 'EN_FRAME_TRACE_SEQUENCE_UNATTESTED', r.get('phase_c_error', r.get('error')))
        ft = r['frame_trace']
        self.assertEqual((p.hits, p.txd_hits, p.zero_progress_total), (80, 32, MAX_ZERO_PROGRESS_PER_RUN))
        self.assertEqual((ft['frame_calls'], ft['drain_stops'], ft['teardown_stops']),
                         (MAX_FRAME_CALLS, MAX_DRAIN_HITS, MAX_TEARDOWN_HITS))
        self.assertEqual(len(r['events']), MAX_EVENTS)          # exactly fills the budget
        self.assertLessEqual(r['memory_bytes'], MAX_MEMORY)
        self.assertLess(r['wire_bytes'], MAX_WIRE)
        self.assertLess(len(r['commands']), 12000)               # transport _en_cursor cap
        Review006.worst = dict(events=len(r['events']), wire=r['wire_bytes'], memory=r['memory_bytes'],
                               commands=len(r['commands']), controls=sum(1 for c in r['commands'] if c in ('c', 's')))

    def test_one_more_stop_than_worst_fails_closed_keeping_dictionary(self):
        names = ['other'] * 79 + ['fe_font_simple']
        txds = [(i, 'global_c.group', 10 + i, 0x3000 + i) for i in range(1, 32)]
        plan = [('ret',), ('ret',)] + worst_plan()[1:]
        f = ZPFrameFake(plan, zp={k: 3 for k in range(1, 17)}, names=names, txds=txds)
        r = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True).run()
        self.assertEqual(r['status'], 'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED')
        self.assertIn('EVENT_BUDGET', r['phase_c_error'])
        self.assertEqual(r['commands'][-1], 'c')
        # traps still installed are reported, not hidden (teardown already truncated -> absent)
        self.assertEqual({k for k, v in r['traps'].items() if v == 'installed'}, {FRAME_CALL, FRAME_RET, DRAIN_CALL})
        self.assertTrue(r['frame_trace']['teardown_truncated'])

    # ---- zero progress at CALL site in phase C ----
    def test_zero_progress_at_call_site_then_verified(self):
        f = ZPFrameFake(frame_plan(3), zp={0: 3, 1: 2})
        r = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True).run()
        self.assertEqual(r['status'], 'EN_FRAME_TRACE_SEQUENCE_UNATTESTED', r.get('phase_c_error'))
        zps = [e for e in r['events'] if e['kind'] == 'zero_progress_step']
        self.assertEqual([e['pc'] for e in zps], [FRAME_CALL] * 3 + [DRAIN_CALL] * 2)
        f = ZPFrameFake(frame_plan(3), zp={0: 4})
        r = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True).run()
        self.assertIn('ZERO_PROGRESS_SITE_LIMIT', r['phase_c_error'])
        self.assertEqual(r['traps'][FRAME_CALL], 'absent')
        self.assertEqual(f.commands[-1], b'g')

    # ---- teardown truncation consistency ----
    def test_teardown_truncation_state(self):
        plan = [('teardown', 0x400000 + i) for i in range(MAX_TEARDOWN_HITS)] + frame_plan(3)
        r, f = run(plan)
        self.assertEqual(r['traps'][TEARDOWN], 'absent')
        self.assertNotIn(TEARDOWN, f.traps)
        last = [e for e in r['controls'] if e['pc'] == TEARDOWN][-1]
        self.assertEqual((last['action'], last['result']), ('remove', 'OK'))
        # final removal never issues z1 for the truncated (already absent) trap
        self.assertEqual(f.commands.count(b'z1,1f28d5,1'), MAX_TEARDOWN_HITS)

    # ---- deadline expiry during phase C ----
    def test_deadline_expiry_during_phase_c(self):
        state = {'t': 0.}
        class Clocked(FrameFake):
            def send(self, data, timeout):
                if data.startswith(b'$c#') and self.phase_c() and self.phase_c_stops == 4:
                    state['t'] = 70.
                    raise TimeoutError('no stop before deadline')
                return super().send(data, timeout)
        f = Clocked(frame_plan(3))
        r = Probe(f, ANNEX, 90., clock=lambda: state['t'], frame_trace=True).run()
        self.assertEqual(r['status'], 'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED')
        self.assertIn('phase_c_error', r); self.assertNotIn('error', r)
        self.assertEqual(r['last_control_observation']['control'], 'c')
        self.assertFalse(r['last_control_observation']['reply_received'])
        self.assertEqual(r['commands'][-1], 'c')
        self.assertTrue(r['frame_trace']['open_frame'])

    # ---- no write / out-of-protocol commands ----
    def test_phase_c_commands_only_whitelisted(self):
        r, f = run(frame_plan(1, extra=[('teardown', NATIVE)]) + frame_plan(2))
        allowed = {b'g', b'c', b's', b'qqemu.PhyMemMode', b'qqemu.sstep'}
        allowed |= {('%s1,%x,1' % (z, pc)).encode() for z in 'Zz'
                    for pc in (0x1f5592, 0x1947e9, TXD) + PHASE_C_SITES}
        for c in f.commands:
            self.assertTrue(c in allowed or c.startswith(b'm'), c)
            self.assertFalse(c.startswith(FORBIDDEN_PREFIXES) and c not in allowed, c)

    # ---- index-1 count recorded is the last drain's count ----
    def test_index1_count_is_last_drain_in_frame(self):
        plan = [('call',), ('drain', 1, 7), ('drain', 1, 0), ('ret',)] + frame_plan(2)
        r, f = run(plan)
        self.assertEqual(r['frame_trace']['frames'][0]['index1'], 0)   # earlier 7 only in events
        self.assertEqual([e['index1_count'] for e in r['events'] if e.get('kind') == 'drain' and e['index'] == 1][:2], [7, 0])

    # ---- return without call is unbounded except by EVENT_BUDGET ----
    def test_repeated_return_without_call_only_event_budget(self):
        r, f = run([('ret',)] * 300)
        self.assertIn('EVENT_BUDGET', r['phase_c_error'])
        self.assertTrue(all(e.get('without_observed_call') for e in r['events'] if e.get('kind') == 'frame_return'))


    # ---- kill checks for mutations the candidate suite misses ----
    def test_final_phase_c_code_check(self):
        r, f = run(frame_plan(3), override={(b'm1a1643,4', 5): b'90909090'})
        self.assertIn('PHASE_C_FINAL_CODE', r['phase_c_error'])
        self.assertEqual(r['status'], 'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED')

    def test_unowned_stop_in_phase_c(self):
        r, f = run(frame_plan(3), frame_override={1: {'eip': 0x123456}})
        self.assertIn('UNOWNED_STOP', r['phase_c_error'])
        plan = [('teardown', 0x400000 + i) for i in range(MAX_TEARDOWN_HITS)] + frame_plan(3)
        r, f = run(plan, frame_override={MAX_TEARDOWN_HITS: {'eip': TEARDOWN}})
        self.assertIn('UNOWNED_STOP', r['phase_c_error'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
