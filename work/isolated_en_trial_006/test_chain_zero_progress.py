"""Zero-progress re-step through the real owned-channel admission. Invented bytes only."""
import unittest
from test_en_chain import ChainWire, chain
from test_entry_probe import FakeChannel
from test_zero_progress import ZPFake, _patch_g, _other_groups
from probe import READER, DICT, TXD, MAX_EVENTS, MAX_HITS, MAX_TXD_HITS, MAX_ZERO_PROGRESS_PER_RUN


def zp_wire(**kw):
    return ChainWire(FakeChannel(), _patch_g(ZPFake(**kw)))


class ChainZeroProgress(unittest.TestCase):
    def test_trial002_shape_passes_transport_admission(self):
        names = ['other'] * 16 + ['fe_font_simple']
        er, r, e, en, ch, api, w, record = chain(zp_wire(
            names=names, plan={(15, 1): 'zero'}, override=_other_groups(16)))
        self.assertEqual(er['status'], 'SYNTHETIC_ENTRY_SEQUENCE_PASS', er)
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertEqual(len([x for x in r['events'] if x['kind'] == 'zero_progress_step']), 1)
        self.assertEqual(r['traps'], {READER: 'absent', DICT: 'absent', TXD: 'absent'})
        self.assertEqual(ch._en_cursor, len(en.commands))
        self.assertEqual(w.closed, 1)
        self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_terminal_zero_progress_limit_still_closes_and_cleans(self):
        er, r, e, en, ch, api, w, record = chain(zp_wire(
            plan={(0, n): 'zero' for n in range(1, 5)}))
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('ZERO_PROGRESS_SITE_LIMIT', r['error'])
        self.assertEqual(w.closed, 1)
        self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_worst_case_events_hit_probe_budget_not_transport(self):
        # MAX_HITS+1 other EN textures with the maximum tolerated zero-progress count, after the
        # maximum TXD-phase stops. The probe's own READER_HIT_BUDGET must fire; the transport's
        # event/hit guards must not fire first.
        names = ['other'] * (MAX_HITS + 1)
        plan = {(i, 1): 'zero' for i in range(MAX_ZERO_PROGRESS_PER_RUN)}
        er, r, e, en, ch, api, w, record = chain(zp_wire(
            names=names, plan=plan, override=_other_groups(65),
            txds=[(1 + (i % 7), 'global_x.group', 100 + i, 0x2000 + i) for i in range(MAX_TXD_HITS - 1)]))
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('READER_HIT_BUDGET', r['error'])
        self.assertNotIn('Finite EN budget', r['error'])
        self.assertLessEqual(len(r['events']), MAX_EVENTS)
        self.assertLessEqual(ch._en_received, 262144)

    def test_transport_event_guard_matches_probe_budget(self):
        import windows_owned_transport, inspect
        src = inspect.getsource(windows_owned_transport._OwnedChannel._admit_en)
        self.assertIn('len(probe.events)>%d' % MAX_EVENTS, src)
        self.assertIn('probe.hits>%d' % MAX_HITS, src)
        self.assertIn('probe.txd_hits>%d' % MAX_TXD_HITS, src)
        self.assertIn("b'Z1,1947bf,1',b'z1,1947bf,1'", src)


if __name__ == '__main__':
    unittest.main(verbosity=2)
