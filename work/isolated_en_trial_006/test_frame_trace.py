"""Phase C (post-dictionary frame trace) fixtures. Invented bytes only."""
import unittest
import probe as probe_module
from probe import (Probe, READER, DICT, TXD, FRAME_CALL, FRAME_RET, DRAIN_CALL, TEARDOWN,
                   RENDER, DRAIN, RELEASE, QUEUE_GLOBAL, FRAMES_TARGET, MAX_FRAME_CALLS,
                   MAX_DRAIN_HITS, MAX_TEARDOWN_HITS, MAX_EVENTS, MAX_MEMORY, MAX_WIRE,
                   PHASE_C_SITES, STEP_SITES)
from test_probe import Fake, ANNEX, BASE

OBJ = 0x300000; Q = 0x310000; SP = 0x180000; NATIVE = 0x260000


def frame_plan(n, index1=True, extra=()):
    """One frame: call, drains 0/1/2 (or 0/2), optional extras, return."""
    out = []
    for _ in range(n):
        out.append(('call',))
        out += [('drain', 0), ('drain', 1, 7), ('drain', 2)] if index1 else [('drain', 0), ('drain', 2)]
        out += list(extra)
        out.append(('ret',))
    return out


class FrameFake(Fake):
    def __init__(self, plan, frame_override=None, **kw):
        super().__init__(**kw)
        self.plan = list(plan); self.frame_override = frame_override or {}
        self.phase_c_stops = 0
        for pc in PHASE_C_SITES:
            self.put(pc, STEP_SITES[pc][0])
        self.put(OBJ + 8, (5).to_bytes(4, 'little')); self.put(OBJ + 0xc, (5).to_bytes(4, 'little'))
        self.put(QUEUE_GLOBAL, Q.to_bytes(4, 'little'))
        self.put(Q + 8, (0x320000).to_bytes(4, 'little')); self.put(Q + 0x14, (7).to_bytes(4, 'little'))

    def phase_c(self):
        return any(pc in self.traps for pc in PHASE_C_SITES)

    def send(self, data, timeout):
        if data == b'+' or not data.startswith(b'$'):
            return super().send(data, timeout)
        cmd = data[1:-3]
        if cmd == b'c' and self.phase_c():
            self.commands.append(cmd); self.count[cmd] = self.count.get(cmd, 0) + 1
            if not self.plan:
                raise AssertionError('plan exhausted')
            step = self.plan.pop(0); k = self.phase_c_stops; self.phase_c_stops += 1
            kind = step[0]
            if kind == 'call':
                self.regs = dict(BASE, eip=FRAME_CALL, eax=OBJ, esi=OBJ, esp=SP)
            elif kind == 'ret':
                self.regs = dict(BASE, eip=FRAME_RET, eax=0, esi=OBJ, esp=SP)
            elif kind == 'drain':
                self.regs = dict(BASE, eip=DRAIN_CALL, esp=SP - 0x40)
                self.put(SP - 0x40, Q.to_bytes(4, 'little'))
                self.put(SP - 0x3c, step[1].to_bytes(4, 'little'))
                if len(step) > 2:
                    self.put(Q + 0x14, step[2].to_bytes(4, 'little'))
            elif kind == 'teardown':
                self.regs = dict(BASE, eip=TEARDOWN, esp=SP - 0x80)
                self.put(SP - 0x80, step[1].to_bytes(4, 'little'))
            assert self.regs['eip'] in self.traps, 'stop at uninstalled trap'
            self.regs.update(self.frame_override.get(k, {}))
            self.buffer = b'+' + probe_module.frame(b'T05thread:1;')
            return len(data)
        if cmd == b's' and self.regs['eip'] in PHASE_C_SITES:
            self.commands.append(cmd); self.count[cmd] = self.count.get(cmd, 0) + 1
            pc = self.regs['eip']; assert pc not in self.traps, 'step with trap installed'
            code, delta, _, successor = STEP_SITES[pc]
            if successor is None:
                self.regs['eip'] = pc + len(code)
            else:
                self.regs['eip'] = successor; self.regs['esp'] -= 4
                self.put(self.regs['esp'], (pc + len(code)).to_bytes(4, 'little'))
            self.regs.update(self.frame_override.get(('step', self.phase_c_stops - 1), {}))
            self.buffer = b'+' + probe_module.frame(b'T05thread:1;')
            return len(data)
        return super().send(data, timeout)


def run(plan, frame_trace=True, **kw):
    f = FrameFake(plan, **kw)
    r = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=frame_trace).run()
    return r, f


class FrameTrace(unittest.TestCase):
    def kinds(self, r, kind):
        return [e for e in r['events'] if e['kind'] == kind]

    def assert_success(self, r):
        self.assertEqual(r['status'], 'EN_FRAME_TRACE_SEQUENCE_UNATTESTED', r.get('phase_c_error', r.get('error')))
        self.assertTrue(all(v == 'absent' for v in r['traps'].values()), r['traps'])

    def test_three_frames_with_index1_drain(self):
        r, f = run(frame_plan(3))
        self.assert_success(r)
        ft = r['frame_trace']
        self.assertEqual(ft['frames_with_index1_drain'], 3)
        self.assertEqual([x['drains'] for x in ft['frames']], [[0, 1, 2]] * 3)
        self.assertEqual([x['index1'] for x in ft['frames']], [7] * 3)
        self.assertEqual(len(self.kinds(r, 'frame_call')), 3)
        self.assertTrue(all(e['in_frame'] for e in self.kinds(r, 'drain')))
        self.assertTrue(all(e['selected_native_regular_type'] for e in self.kinds(r, 'frame_call')))
        self.assertIsNone(ft['guest_thread_identity'])
        self.assertFalse(ft['pixels_or_gpu_completion_observed'])
        self.assertIn('selected', r)
        self.assertFalse(any(c.startswith((b'M', b'X', b'P', b'Z0', b'G', b'Q')) for c in f.commands))
        for pc in PHASE_C_SITES:
            self.assertEqual(f.commands.count(('z1,%x,1' % pc).encode()),
                             f.commands.count(('Z1,%x,1' % pc).encode()))
        self.assertEqual(f.traps, set())

    def test_frames_without_index1_do_not_count(self):
        r, f = run(frame_plan(2, index1=False) + frame_plan(3))
        self.assert_success(r)
        self.assertEqual(r['frame_trace']['frame_calls'], 5)
        self.assertEqual([x['index1'] for x in r['frame_trace']['frames']], [None, None, 7, 7, 7])

    def test_selected_native_teardown_is_recorded_not_terminal(self):
        plan = frame_plan(1, extra=[('teardown', NATIVE), ('teardown', 0x123000)]) + frame_plan(2)
        r, f = run(plan)
        self.assert_success(r)
        tds = self.kinds(r, 'raster_teardown')
        self.assertEqual([e['selected_native'] for e in tds], [True, False])
        self.assertTrue(all(e['in_frame'] for e in tds))
        self.assertEqual(r['frame_trace']['selected_native_releases'], 1)
        self.assertEqual(r['frame_trace']['frames'][0]['teardowns'], 2)

    def test_teardown_budget_truncates_without_failure(self):
        plan = [('teardown', 0x400000 + i) for i in range(MAX_TEARDOWN_HITS)] + frame_plan(3)
        r, f = run(plan)
        self.assert_success(r)
        self.assertTrue(r['frame_trace']['teardown_truncated'])
        self.assertEqual(r['frame_trace']['teardown_stops'], MAX_TEARDOWN_HITS)
        self.assertEqual(f.commands.count(b'Z1,1f28d5,1'), MAX_TEARDOWN_HITS)
        self.assertEqual(f.commands.count(b'z1,1f28d5,1'), MAX_TEARDOWN_HITS)  # removed for each step only
        self.assertNotIn(TEARDOWN, f.traps)

    def test_frame_call_budget_keeps_dictionary_result(self):
        r, f = run(frame_plan(MAX_FRAME_CALLS + 1, index1=False)[:MAX_FRAME_CALLS * 4 + 1])
        self.assertEqual(r['status'], 'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED')
        self.assertIn('FRAME_CALL_BUDGET', r['phase_c_error'])
        self.assertNotIn('error', r)
        self.assertTrue(r['selected'])
        self.assertEqual(f.commands[-1], b'g')

    def test_drain_budget(self):
        plan = [('call',)] + [('drain', 0)] * (MAX_DRAIN_HITS + 1)
        r, f = run(plan)
        self.assertIn('DRAIN_HIT_BUDGET', r['phase_c_error'])

    def test_wrong_queue_and_index_terminal(self):
        r, f = run(frame_plan(1), override={b'm38da10,4': b'00003200'})
        self.assertIn('DRAIN_QUEUE', r['phase_c_error'])
        r, f = run([('call',), ('drain', 3)])
        self.assertIn('DRAIN_INDEX', r['phase_c_error'])

    def test_step_into_call_requires_exact_successor_and_return(self):
        for change in ({'eip': RENDER + 1}, {'esp': SP}, {'eax': 9}):
            with self.subTest(change=change):
                r, f = run(frame_plan(3), frame_override={('step', 0): change})
                self.assertEqual(r['status'], 'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED')
                self.assertIn('STEP_', r['phase_c_error'])
                self.assertEqual(f.commands[-1], b'g')

    def test_pushed_return_address_checked(self):
        class BadReturn(FrameFake):
            def send(self, data, timeout):
                n = super().send(data, timeout)
                if data.startswith(b'$s#') and self.regs['eip'] == RENDER:
                    self.put(self.regs['esp'], (0x1234).to_bytes(4, 'little'))
                return n
        f = BadReturn(frame_plan(3))
        r = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True).run()
        self.assertIn('STEP_RETURN_ADDRESS', r['phase_c_error'])

    def test_frame_return_mismatch_and_nesting(self):
        r, f = run(frame_plan(1), frame_override={4: {'esp': SP + 4}})
        self.assertIn('FRAME_RETURN_MISMATCH', r['phase_c_error'])
        r, f = run([('call',), ('call',)])
        self.assertIn('NESTED_FRAME_CALL', r['phase_c_error'])
        r, f = run([('call',)], frame_override={0: {'eax': 0}})
        self.assertIn('FRAME_OBJECT', r['phase_c_error'])

    def test_return_without_observed_call_is_recorded(self):
        r, f = run([('drain', 0), ('ret',)] + frame_plan(3))
        self.assert_success(r)
        first = self.kinds(r, 'frame_return')[0]
        self.assertTrue(first['without_observed_call'])
        self.assertFalse(self.kinds(r, 'drain')[0]['in_frame'])

    def test_phase_c_code_changed_never_traps(self):
        r, f = run(frame_plan(3), override={b'm1833fd,5': b'9090909090'})
        self.assertIn('PHASE_C_CODE', r['phase_c_error'])
        self.assertFalse(any(c.startswith(b'Z1,1a16') or c.startswith(b'Z1,1833') for c in f.commands))

    def test_selected_native_changed_before_frames(self):
        r, f = run(frame_plan(3), override={(b'm260000,4', 2): b'00000000'})
        self.assertIn('SELECTED_NATIVE_CHANGED_BEFORE_FRAMES', r['phase_c_error'])

    def test_uncertain_phase_c_controls_not_retried(self):
        for cmd in (b'Z1,1a163e,1', b'z1,1a163e,1', b'Z1,1833fd,1'):
            for mode in ('send', 'nack', 'timeout'):
                with self.subTest(cmd=cmd, mode=mode):
                    r, f = run(frame_plan(3), fault=((cmd, 1), mode))
                    self.assertEqual(r['status'], 'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED')
                    self.assertEqual(f.commands[-1], cmd)
                    self.assertEqual(f.commands.count(cmd), 1)

    def test_early_failure_with_frame_trace_returns_full_record(self):
        # Review D1: failures before dictionary success must still return the result dict.
        for fault in ((b'Z1,1947bf,1', 'nack'), (b'qqemu.sstep', 'timeout')):
            with self.subTest(fault=fault):
                r, f = run(frame_plan(3), fault=fault)
                self.assertEqual(r['status'], 'UNRESOLVED')
                self.assertIn('error', r); self.assertNotIn('phase_c_error', r)
                self.assertIn('frame_trace', r)
                self.assertEqual(r['frame_trace']['frame_calls'], 0)
                for key in ('traps', 'controls', 'events', 'last_control_observation'):
                    self.assertIn(key, r)
        r, f = run(frame_plan(3), fault=(b'Z1,1947bf,1', 'nack'))
        self.assertEqual(r['traps'][TXD], 'insert_uncertain')

    def test_phase_c_unowned_stop_terminal(self):
        r, f = run(frame_plan(3), frame_override={0: {'eip': RENDER}})
        self.assertIn('UNOWNED_STOP', r['phase_c_error'])
        self.assertEqual(f.commands[-1], b'g')

    def test_phase_c_final_code_checked(self):
        class Patched(FrameFake):
            def send(self, data, timeout):
                if data.startswith(b'$z1,1f28d5,1') and not self.plan:
                    self.put(TEARDOWN, b'\x90' * 5)
                return super().send(data, timeout)
        f = Patched(frame_plan(3))
        r = Probe(f, ANNEX, 90., clock=lambda: 0., frame_trace=True).run()
        self.assertIn('PHASE_C_FINAL_CODE', r['phase_c_error'])
        self.assertEqual(f.commands[-1], b'm1f28d5,5')

    def test_frame_trace_disabled_is_trial005_behaviour(self):
        r, f = run(frame_plan(3), frame_trace=False)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED')
        self.assertNotIn('frame_trace', r)
        self.assertFalse(any(('%x' % pc).encode() in c for c in f.commands for pc in PHASE_C_SITES))

    def test_worst_case_budgets(self):
        names = ['other'] * 68 + ['fe_font_simple'] + ['other'] * 4
        txds = [(i, 'global_c.group', 10 + i, 0x3000 + i) for i in range(1, 8)] + [(8, 'global_common.group', 1, 0x4000)]
        plan = [('teardown', 0x400000 + i) for i in range(MAX_TEARDOWN_HITS)]
        plan += frame_plan(MAX_FRAME_CALLS - FRAMES_TARGET, index1=False)
        plan += frame_plan(FRAMES_TARGET)
        # pad drains so exactly MAX_DRAIN_HITS occur
        r, f = run(plan, names=names, txds=txds)
        self.assert_success(r)
        self.assertEqual(r['frame_trace']['frame_calls'], MAX_FRAME_CALLS)
        self.assertLessEqual(r['frame_trace']['drain_stops'], MAX_DRAIN_HITS)
        self.assertLessEqual(len(r['events']), MAX_EVENTS)
        self.assertLess(r['memory_bytes'], MAX_MEMORY)
        self.assertLess(r['wire_bytes'], MAX_WIRE)

    def test_constants(self):
        self.assertEqual((FRAME_CALL, FRAME_RET, DRAIN_CALL, TEARDOWN), (0x1a163e, 0x1a1643, 0x1833fd, 0x1f28d5))
        self.assertEqual((RENDER, DRAIN, RELEASE, QUEUE_GLOBAL), (0x1a1cd0, 0x3a420, 0x2bacd0, 0x38da10))
        self.assertEqual(STEP_SITES[FRAME_CALL][0], b'\xe8\x8d\x06\x00\x00')
        self.assertEqual(STEP_SITES[DRAIN_CALL][0], b'\xe8\x1e\x70\xeb\xff')
        self.assertEqual(STEP_SITES[TEARDOWN][0], b'\xe8\xf6\x83\x0c\x00')
        self.assertEqual(STEP_SITES[FRAME_RET][0], b'\xf6\x46\x0c\x06')
        # rel32 targets agree with the declared successors
        for pc in (FRAME_CALL, DRAIN_CALL, TEARDOWN):
            code = STEP_SITES[pc][0]
            self.assertEqual((pc + 5 + int.from_bytes(code[1:], 'little', signed=True)) & 0xffffffff,
                             STEP_SITES[pc][3])
        self.assertEqual(MAX_EVENTS, 274 + 2 * (2 * MAX_FRAME_CALLS + MAX_DRAIN_HITS + MAX_TEARDOWN_HITS))


class FrameChain(unittest.TestCase):
    """Phase C through the real owned-channel admission (transport whitelist and budgets)."""
    def test_frame_trace_passes_transport_admission(self):
        from test_en_chain import ChainWire
        from test_entry_probe import FakeChannel
        from test_owned_integration import setup
        from entry_probe import EntryProbe
        from owner_controller import cleanup_owned
        for plan in (frame_plan(3), [('teardown', 0x400000 + i) for i in range(MAX_TEARDOWN_HITS)] + frame_plan(3)):
            wire = ChainWire(FakeChannel(), FrameFake(plan))
            p, api, b, t, d = setup(wire); ch = b.open_owned(b.claim(t, d), 2)
            entry = EntryProbe(ch, clock=lambda: 0., launch_deadline=90., continue_owned=True)
            er = entry.run(); self.assertEqual(er['status'], 'SYNTHETIC_ENTRY_SEQUENCE_PASS', er)
            en = Probe(ch, entry.retained_annex, 90., clock=lambda: 0., frame_trace=True)
            ch.arm_en(entry, er, en); r = en.run(); ch.close(2)
            self.assertEqual(r['status'], 'EN_FRAME_TRACE_SEQUENCE_UNATTESTED', r.get('phase_c_error', r.get('error')))
            self.assertEqual(ch._en_cursor, len(en.commands))
            self.assertLessEqual(ch._en_received, MAX_WIRE)
            record = {}
            cleanup_owned(p, api, (42, 123456, t.instance.paths.executable), record, lambda: None,
                          launch_deadline=90, clock=lambda: 0., retained_created=True)
            self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_transport_guards_match_phase_c_budgets(self):
        import windows_owned_transport, inspect
        src = inspect.getsource(windows_owned_transport._OwnedChannel._admit_en)
        for pc in PHASE_C_SITES:
            for z in 'Zz':
                self.assertIn("b'%s1,%x,1'" % (z, pc), src)
        self.assertIn('probe.frame_calls>%d' % MAX_FRAME_CALLS, src)
        self.assertIn('probe.drain_hits>%d' % MAX_DRAIN_HITS, src)
        self.assertIn('probe.teardown_hits>%d' % MAX_TEARDOWN_HITS, src)
        self.assertIn('probe.memory_bytes>%d' % MAX_MEMORY, src)
        recv = inspect.getsource(windows_owned_transport._OwnedChannel.recv)
        self.assertIn('min(4096,%d-self._en_received)' % MAX_WIRE, recv)


if __name__ == '__main__':
    unittest.main(verbosity=2)
