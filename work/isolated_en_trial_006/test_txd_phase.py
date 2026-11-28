"""Once-per-TXD phase (0x1947BF) before EN reader observation. Invented bytes only."""
import unittest
from probe import (Probe, READER, DICT, TXD, MAX_HITS, MAX_TXD_HITS, MAX_EVENTS, PHASE_C_EVENTS,
                   EN_TXD_HASH, EN_TXD_LENGTH)
from test_probe import Fake, ANNEX, BASE, DESC
from test_zero_progress import ZPFake, _patch_g

COMMON = (8, 'global_common.group', 2623872, 0xe5020657)
CHARS = [(i, 'global_x_offline.group', 4096 + i, 0x1000 + i) for i in range(1, 8)]


def run(**kw):
    f = Fake(**kw)
    r = Probe(f, ANNEX, 90., clock=lambda: 0.).run()
    return r, f


class TxdPhase(unittest.TestCase):
    def kinds(self, r, kind):
        return [e for e in r['events'] if e['kind'] == kind]

    def test_reader_trap_only_after_en_txd(self):
        r, f = run(names=['fe_font_simple'], txds=CHARS + [COMMON])
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        txd = self.kinds(r, 'txd')
        self.assertEqual(len(txd), 9)
        self.assertEqual([e.get('rejection') for e in txd], ['other_group_txd'] * 8 + [None])
        self.assertTrue(txd[-1]['selected_txd'])
        self.assertEqual(f.commands.count(b's'), 8 + 1)  # 8 TXD re-arms + 1 reader step
        first_reader = f.commands.index(b'Z1,1f5592,1')
        self.assertEqual(f.commands[first_reader - 1], b'z1,1947bf,1')
        self.assertEqual(f.commands.count(b'Z1,1947bf,1'), 1 + 8)
        self.assertEqual(r['traps'], {READER: 'absent', DICT: 'absent', TXD: 'absent'})

    def test_non_en_txd_reads_only_count_and_name(self):
        r, f = run(names=['fe_font_simple'], txds=[COMMON])
        ev1 = [x['purpose'] for x in r['reads'] if x['event'] == 1]
        self.assertEqual(ev1, ['active_job_count', 'txd_job_name', 'step_instruction'])

    def test_en_name_wrong_hash_terminal(self):
        r, f = run(names=['fe_font_simple'], txds=[], override={b'm230000,4': b'00000000'})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('EN_GROUP_TXD_HASH', r['error'])
        self.assertNotIn(b'Z1,1f5592,1', f.commands)

    def test_en_name_wrong_length_terminal(self):
        r, f = run(names=['fe_font_simple'], regs_override={('txd', 0): {'eax': 2115584}})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('EN_TXD_LENGTH', r['error'])
        self.assertNotIn(b'Z1,1f5592,1', f.commands)

    def test_txd_budget(self):
        many = [(1 + (i % 7), 'global_x.group', 100 + i, 0x2000 + i) for i in range(MAX_TXD_HITS)]
        r, f = run(names=['fe_font_simple'], txds=many)
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('TXD_HIT_BUDGET', r['error'])
        self.assertNotIn(b'Z1,1f5592,1', f.commands)

    def test_txd_budget_exactly_reached_passes(self):
        many = [(1 + (i % 7), 'global_x.group', 100 + i, 0x2000 + i) for i in range(MAX_TXD_HITS - 1)]
        r, f = run(names=['fe_font_simple'], txds=many)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)

    def test_bad_txd_job_cursor_terminal(self):
        r, f = run(names=['fe_font_simple'], regs_override={('txd', 0): {'ebp': BASE['ebp'] + 2}})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('TXD_JOB_CURSOR', r['error'])

    def test_txd_step_must_preserve_registers(self):
        for change in ({'eip': TXD}, {'eip': TXD + 3}, {'eax': 5}, {'esp': BASE['esp'] - 4}, {'ebp': 0}):
            with self.subTest(change=change):
                r, f = run(names=['fe_font_simple'], txds=[COMMON],
                           regs_override={('txdstep', 0): change})
                self.assertEqual(r['status'], 'UNRESOLVED')
                self.assertEqual(f.commands[-1], b'g')
                self.assertEqual(r['traps'][TXD], 'absent')
                self.assertNotIn(b'Z1,1f5592,1', f.commands)

    def test_txd_code_changed_never_traps(self):
        r, f = run(names=['fe_font_simple'], override={b'm1947bc,7': b'90' * 7})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('TXD_CODE', r['error'])
        self.assertFalse(any(c.startswith(b'Z') for c in f.commands))

    def test_reader_outside_selected_txd_terminal(self):
        r, f = run(names=['other', 'fe_font_simple'], regs_override={0: {'ebx': DESC + 0x1c}})
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('READER_OUTSIDE_SELECTED_TXD', r['error'])

    def test_actual_iso017_shape(self):
        # Trial 003 order: 8 character groups, global_common (200 textures, never stopped per
        # texture), then global_en.txd with fe_font_simple as texture #69 of 73.
        names = ['other'] * 68 + ['fe_font_simple'] + ['other'] * 4
        r, f = run(names=names, txds=[(i, 'global_c.group', 10 + i, 0x3000 + i) for i in range(1, 8)]
                   + [(1, 'global_c.group', 1, 0x4000), COMMON])
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        readers = self.kinds(r, 'reader')
        self.assertEqual(len(readers), 73)
        self.assertEqual([i for i, e in enumerate(readers) if e.get('selected')], [68])
        self.assertLessEqual(len(r['events']), MAX_EVENTS)
        self.assertLess(r['memory_bytes'], 16384)
        self.assertLess(r['wire_bytes'], 262144)

    def test_worst_case_budgets(self):
        names = ['other'] * (MAX_HITS - 1) + ['fe_font_simple']
        txds = [(1 + (i % 7), 'global_x.group', 100 + i, 0x2000 + i) for i in range(MAX_TXD_HITS - 1)]
        r, f = run(names=names, txds=txds)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertLessEqual(len(r['events']), MAX_EVENTS)
        self.assertLess(r['memory_bytes'], 16384)
        self.assertLess(r['wire_bytes'], 262144)

    def test_txd_zero_progress_restep(self):
        f = _patch_g(ZPFake(names=['fe_font_simple'], txds=[COMMON], plan={(-1, 1): 'zero'}))
        r = Probe(f, ANNEX, 90., clock=lambda: 0.).run()
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        zp = [e for e in r['events'] if e['kind'] == 'zero_progress_step']
        self.assertEqual(len(zp), 1)
        self.assertEqual(zp[0]['pc'], TXD)

    def test_control_events_carry_monotonic_elapsed_clock(self):
        t = [0.]

        def clock():
            t[0] += 0.001
            return t[0]
        f = Fake(names=['other', 'fe_font_simple'], txds=[COMMON])
        r = Probe(f, ANNEX, 90., clock=clock).run()
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        el = [e['elapsed_s'] for e in r['events']]
        self.assertEqual(len(el), len(r['events']))
        self.assertTrue(all(x >= 0 for x in el))
        self.assertEqual(el, sorted(el))

    def test_constants(self):
        self.assertEqual((TXD, EN_TXD_HASH, EN_TXD_LENGTH), (0x1947bf, 0x5ef60da1, 3607720))
        self.assertEqual(MAX_EVENTS, 2 * MAX_HITS + 2 * MAX_TXD_HITS + 48 + 2 + PHASE_C_EVENTS)


if __name__ == '__main__':
    unittest.main(verbosity=2)
