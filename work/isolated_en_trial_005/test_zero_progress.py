"""Invented bytes only. Zero-progress single-step classification fixtures.

Models xemu's early-TB-exit single-step stop as "s returns T05 but no register
changes". EFLAGS lives at g-packet offset 36 in the pinned i386-32bit annex.
"""
import unittest
from probe import (Probe, READER, DICT, TXD, MAX_ZERO_PROGRESS_PER_SITE,
                   MAX_ZERO_PROGRESS_PER_RUN)
from test_probe import Fake, ANNEX, BASE, P, OFFSETS

EFLAGS_OFFSET = 36


class ZPFake(Fake):
    """plan maps (reader_index, s_attempt) -> 'zero' | 'flags' | 'handler'."""

    def __init__(self, plan=None, **kw):
        super().__init__(**kw)
        self.plan = plan or {}
        self.attempt = {}
        self.eflags = 0x202
        self.zero_answered = False   # g reply after a zero-progress s is buffered
        self.acks_after_zero = 0

    def send(self, data, timeout):
        if data == b'+' and self.zero_answered and not self.buffer:
            self.acks_after_zero += 1
        if data != b'+' and data.startswith(b'$s#'):
            n = self.attempt.get(self.index, 0) + 1
            self.attempt[self.index] = n
            mode = self.plan.get((self.index, n))
            if mode is not None:
                self.commands.append(b's')
                self.count[b's'] = self.count.get(b's', 0) + 1
                assert READER not in self.traps, 'step with trap installed'
                if mode == 'flags':
                    self.eflags ^= 0x1  # CF toggled, EIP/ESP unchanged
                elif mode == 'handler':
                    self.regs['eip'] = 0x8001_2340
                    self.regs['esp'] -= 12
                self.buffer = b'+' + __import__('probe').frame(b'T05thread:1;')
                return len(data)
        return super().send(data, timeout)

    def _g(self):
        data = bytearray(344)
        for k, o in OFFSETS.items():
            data[o:o + 4] = self.regs[k].to_bytes(4, 'little')
        data[EFLAGS_OFFSET:EFLAGS_OFFSET + 4] = self.eflags.to_bytes(4, 'little')
        return data.hex().encode()


def _patch_g(fake):
    orig = Fake.send

    def send(data, timeout, _f=fake):
        if data == b'$g#67':
            _f.commands.append(b'g')
            _f.count[b'g'] = _f.count.get(b'g', 0) + 1
            answer = _f.override.get((b'g', _f.count[b'g']), _f.override.get(b'g', _f._g()))
            _f.buffer = b'+' + __import__('probe').frame(answer)
            if _f.attempt.get(_f.index, 0) >= 1 and _f.plan.get((_f.index, _f.attempt[_f.index])) == 'zero':
                _f.zero_answered = True
            return len(data)
        return ZPFake.send(_f, data, timeout)
    fake.send = send
    return fake


def _other_groups(n):
    # 004 design: reader hits occur only inside the selected EN TXD, so earlier hits are other
    # EN textures (rejected as other_texture by name), not other groups. No overrides needed.
    return {}


class ZeroProgress(unittest.TestCase):
    def attempt(self, deadline=90., expire_after_zero=False, **kw):
        f = _patch_g(ZPFake(**kw))
        calls = {'after_ack': 0}

        def clock():
            # After the ack that ends the zero-progress g reply, allow the ack's own
            # post-send check, then report time past the 65 s observation deadline.
            if expire_after_zero and f.acks_after_zero:
                calls['after_ack'] += 1
                if calls['after_ack'] > 1:
                    return 70.
            return 0.
        p = Probe(f, ANNEX, deadline, clock=clock)
        r = p.run()
        self.assertEqual(f.closed, 1)
        return r, f

    def zp_events(self, r):
        return [e for e in r['events'] if e['kind'] == 'zero_progress_step']

    def test_eflags_offset_matches_pinned_annex(self):
        import xml.etree.ElementTree as ET
        off = 0
        for reg in ET.fromstring(ANNEX).findall('reg'):
            if reg.attrib['name'] == 'eflags':
                break
            off += int(reg.attrib['bitsize']) // 8
        self.assertEqual(off, EFLAGS_OFFSET)

    def test_single_zero_progress_then_success(self):
        r, f = self.attempt(plan={(0, 1): 'zero'})
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertEqual(f.commands.count(b's'), 2)
        zp = self.zp_events(r)
        self.assertEqual(len(zp), 1)
        self.assertTrue(zp[0]['full_register_packet_identical_to_stop'])
        self.assertEqual(zp[0]['pc'], READER)
        ok = [e for e in r['events'] if e['kind'] == 'verified_single_instruction_step']
        self.assertEqual(len(ok), 1)
        self.assertFalse(ok[0]['full_register_packet_identical_to_stop'])
        # re-step happens with trap still removed; exactly one remove/insert pair per rearm
        self.assertEqual(f.commands.count(b'z1,1f5592,1'), 2)  # rearm + final dictionary cleanup
        i = f.commands.index(b's')
        self.assertEqual(f.commands[i:i + 4], [b's', b'g', b's', b'g'])

    def test_site_limit_exactly_reached_passes(self):
        plan = {(0, n): 'zero' for n in range(1, MAX_ZERO_PROGRESS_PER_SITE + 1)}
        r, f = self.attempt(plan=plan)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertEqual(f.commands.count(b's'), MAX_ZERO_PROGRESS_PER_SITE + 1)

    def test_site_limit_exceeded_terminal(self):
        plan = {(0, n): 'zero' for n in range(1, MAX_ZERO_PROGRESS_PER_SITE + 2)}
        r, f = self.attempt(plan=plan)
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('ZERO_PROGRESS_SITE_LIMIT', r['error'])
        self.assertEqual(f.commands.count(b's'), MAX_ZERO_PROGRESS_PER_SITE + 1)
        self.assertEqual(f.commands[-1], b'g')
        self.assertEqual(r['traps'][READER], 'absent')
        self.assertNotIn(b'c', f.commands[f.commands.index(b's'):])

    def test_run_limit_exceeded_terminal(self):
        names = ['other'] * 25 + ['fe_font_simple']
        plan = {(i, n): 'zero' for i in range(25) for n in (1, 2)}  # 50 > 48
        r, f = self.attempt(names=names, plan=plan,
                            override=_other_groups(len(names) - 1))
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('ZERO_PROGRESS_RUN_LIMIT', r['error'])
        self.assertEqual(len(self.zp_events(r)), MAX_ZERO_PROGRESS_PER_RUN + 1)
        self.assertEqual(f.commands[-1], b'g')

    def test_run_limit_exactly_reached_passes(self):
        names = ['other'] * 24 + ['fe_font_simple']
        plan = {(i, n): 'zero' for i in range(24) for n in (1, 2)}  # exactly 48
        r, f = self.attempt(names=names, plan=plan,
                            override=_other_groups(len(names) - 1))
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertEqual(len(self.zp_events(r)), MAX_ZERO_PROGRESS_PER_RUN)

    def test_same_eip_but_eflags_changed_terminal(self):
        r, f = self.attempt(plan={(0, 1): 'flags'})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('STEP_WRONG_PC', r['error'])
        self.assertEqual(f.commands.count(b's'), 1)
        e = r['events'][-1]
        self.assertEqual(e['kind'], 'stop')
        self.assertFalse(e['full_register_packet_identical_to_stop'])

    def test_handler_entry_terminal(self):
        r, f = self.attempt(plan={(0, 1): 'handler'})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('STEP_WRONG_PC', r['error'])
        self.assertEqual(f.commands.count(b's'), 1)

    def test_zero_progress_then_wrong_state_terminal(self):
        r, f = self.attempt(plan={(0, 1): 'zero', (0, 2): 'flags'})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('STEP_WRONG_PC', r['error'])
        self.assertEqual(f.commands.count(b's'), 2)

    def test_deadline_during_restep_terminal(self):
        r, f = self.attempt(plan={(0, 1): 'zero'}, expire_after_zero=True)
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('OBSERVATION_DEADLINE', r['error'])
        self.assertEqual(f.commands.count(b's'), 1)

    def test_vcpu_change_on_restep_terminal(self):
        r, f = self.attempt(plan={(0, 1): 'zero'}, override={(b's', 2): b'T05thread:2;'})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('VCPU_CHANGED', r['error'])

    def test_replay_of_trial002_shape_now_continues(self):
        # 002 shape inside the EN TXD: sixteen other textures, zero-progress step at the 16th.
        names = ['other'] * 16 + ['fe_font_simple']
        r, f = self.attempt(names=names, plan={(15, 1): 'zero'},
                            override=_other_groups(16))
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        zp = self.zp_events(r)
        self.assertEqual(len(zp), 1)
        self.assertEqual(zp[0]['selected_registers']['eip'], READER)
        self.assertEqual(r['traps'], {READER: 'absent', DICT: 'absent', TXD: 'absent'})

    def test_uncertain_restep_reply_not_retried(self):
        r, f = self.attempt(plan={(0, 1): 'zero'}, fault=((b's', 2), 'timeout'))
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertEqual(f.commands.count(b's'), 2)
        self.assertEqual(f.commands[-1], b's')
        self.assertFalse(r['last_control_observation']['reply_received'])

    def test_no_new_command_types(self):
        r, f = self.attempt(plan={(0, 1): 'zero', (0, 2): 'zero'})
        kinds = {c[:1] for c in f.commands}
        self.assertLessEqual(kinds, {b'q', b'g', b'm', b'Z', b'z', b'c', b's'})
        self.assertFalse(any(c.startswith((b'Q', b'P', b'M', b'Z0', b'Z2', b'Z3', b'Z4', b'vCont'))
                             for c in f.commands))

    def test_register_packet_not_logged(self):
        r, f = self.attempt(plan={(0, 1): 'zero'})
        import json
        text = json.dumps(r)
        self.assertNotIn('00' * 100, text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
