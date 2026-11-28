"""Independent reviewer tests for isolated_en_trial_003 (code review only).

Invented bytes and in-memory fakes only. No xemu, socket, process or Win32 call.
This file is copied by test_review_003.py into a temporary mirror of work/ next to a
copy of the candidate package and run there, so candidate imports and pinned sibling
dependencies resolve exactly as in the real layout. It never writes to work/.
"""
import difflib
import hashlib
import json
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from discovery_adapter import DiscoveryError
from probe import (Probe, READER, DICT, MAX_EVENTS, MAX_HITS,
                   MAX_ZERO_PROGRESS_PER_RUN, MAX_ZERO_PROGRESS_PER_SITE, frame)
from test_en_chain import ChainWire, chain
from test_entry_probe import FakeChannel
from test_owned_integration import setup
from test_probe import Fake, ANNEX, BASE

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / 'isolated_en_trial_002'
ZP_ITEM = 'zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max8_per_run'
CONSUMED = ('Sentinel_cb39f1077ac48191b52ff709a8e1914e',
            'Sentinel_42fd867e35648191b96a095006056c7d')


def load(path, name):
    raw = path.read_bytes()
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module


class StepPlan(dict):
    """regs_override for test_probe.Fake: ('step', index) -> per-attempt plan.

    'zero' restores the stop registers after Fake's +3/+12 step, so the following g
    packet is byte-identical to the stop packet (xemu early-TB-exit shape).
    """
    def __init__(self, plan):
        super().__init__()
        self.plan = plan
        self.attempts = {}

    def get(self, key, default=None):
        if isinstance(key, tuple) and key[0] == 'step':
            index = key[1]
            n = self.attempts.get(index, 0) + 1
            self.attempts[index] = n
            if self.plan.get((index, n)) == 'zero':
                return {'eip': READER, 'esp': BASE['esp']}
            return {}
        return {} if default is None else default


def zfake(plan, **kw):
    fake = Fake(**kw)
    fake.regs_override = StepPlan(plan)
    return fake


class CountingWire(ChainWire):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.en_sends = 0
        self.en_partial = 0

    def send(self, data, timeout):
        stage = self.stage
        n = super().send(data, timeout)
        if stage == 'en':
            self.en_sends += 1
            if n < len(data):
                self.en_partial += 1
        return n


def other_groups(n):
    return {(b'm382480,10', k): b'global_fr.group\0'.hex().encode() for k in range(1, n + 1)}


def zp_events(result):
    return [e for e in result['events'] if e['kind'] == 'zero_progress_step']


class A_ZeroProgressThroughOwnedChannel(unittest.TestCase):
    """(a) zero-progress via the real _OwnedChannel admission, with fragmented sends."""

    def run_chain(self, plan, fragment, **kw):
        wire = CountingWire(FakeChannel(fragmented=fragment), zfake(plan, fragment=fragment, **kw))
        return chain(wire)

    def test_two_consecutive_zero_progress_fragmented_and_whole(self):
        for fragment in (False, True):
            with self.subTest(fragment=fragment):
                er, r, e, en, ch, api, w, record = self.run_chain(
                    {(0, 1): 'zero', (0, 2): 'zero'}, fragment)
                self.assertEqual(er['status'], 'SYNTHETIC_ENTRY_SEQUENCE_PASS', er)
                self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
                self.assertEqual(w.en.commands.count(b's'), 3)
                i = w.en.commands.index(b's')
                self.assertEqual(w.en.commands[i:i + 6], [b's', b'g'] * 3)
                self.assertEqual(len(zp_events(r)), 2)
                self.assertEqual([x['zero_progress_consecutive'] for x in zp_events(r)], [1, 2])
                self.assertEqual(ch._en_cursor, len(en.commands))
                self.assertEqual(en.commands.count('s'), 3)
                self.assertEqual(ch._en_inbound, b'')
                self.assertEqual(api.sockets, 1)
                self.assertEqual(api.sock.connected, 1)
                self.assertEqual(w.closed, 1)
                self.assertEqual(r['traps'], {READER: 'absent', DICT: 'absent'})
                self.assertEqual(record['cleanup'], 'owned_process_exit_observed')
                if fragment:
                    self.assertGreater(w.en_partial, 0)
                    self.assertGreater(w.en_sends, len(en.commands))
                else:
                    self.assertEqual(w.en_partial, 0)

    def test_trial002_shape_fragmented(self):
        names = ['other'] * 16 + ['fe_font_simple']
        er, r, e, en, ch, api, w, record = self.run_chain(
            {(15, 1): 'zero'}, True, names=names, override=other_groups(16))
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertEqual(len(zp_events(r)), 1)
        self.assertEqual(zp_events(r)[0]['selected_registers']['eip'], READER)
        self.assertEqual(w.en.commands.count(b's'), 18)
        self.assertGreater(w.en_partial, 0)
        self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_maximum_events_success_path_through_transport(self):
        # 64 reader hits (63 other + selected font), all 8 tolerated zero-progress
        # results, dictionary stop: 64 c + 64 s + 8 re-steps + 1 dictionary = 137 events.
        names = ['other'] * 63 + ['fe_font_simple']
        plan = {(i, 1): 'zero' for i in range(MAX_ZERO_PROGRESS_PER_RUN)}
        er, r, e, en, ch, api, w, record = self.run_chain(
            plan, True, names=names, override=other_groups(63))
        self.assertEqual(r['status'], 'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED', r)
        self.assertEqual(len(r['events']), 137)
        self.assertLessEqual(len(r['events']), MAX_EVENTS)
        self.assertEqual(en.hits, MAX_HITS)
        self.assertLess(ch._en_cursor, 12000)
        self.assertLessEqual(ch._en_received, 262144)
        self.assertLessEqual(r['memory_bytes'], 16384)
        self.assertEqual(len(zp_events(r)), MAX_ZERO_PROGRESS_PER_RUN)
        self.assertEqual(record['cleanup'], 'owned_process_exit_observed')
        print('\n[review] max-success: events=%d cursor=%d en_received=%d memory=%d'
              % (len(r['events']), ch._en_cursor, ch._en_received, r['memory_bytes']))

    def test_ninth_zero_progress_terminal_through_transport(self):
        names = ['other'] * 10 + ['fe_font_simple']
        plan = {(i, 1): 'zero' for i in range(9)}
        er, r, e, en, ch, api, w, record = self.run_chain(
            plan, True, names=names, override=other_groups(10))
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('ZERO_PROGRESS_RUN_LIMIT', r['error'])
        self.assertEqual(w.en.commands[-1], b'g')
        self.assertEqual(r['traps'][READER], 'absent')
        self.assertTrue(ch._closed)
        self.assertEqual(w.closed, 1)
        self.assertEqual(record['cleanup'], 'owned_process_exit_observed')

    def test_fourth_consecutive_terminal_through_transport(self):
        plan = {(0, n): 'zero' for n in range(1, MAX_ZERO_PROGRESS_PER_SITE + 2)}
        er, r, e, en, ch, api, w, record = self.run_chain(plan, True)
        self.assertEqual(r['status'], 'UNRESOLVED')
        self.assertIn('ZERO_PROGRESS_SITE_LIMIT', r['error'])
        self.assertEqual(w.en.commands.count(b's'), MAX_ZERO_PROGRESS_PER_SITE + 1)
        self.assertNotIn(b'c', w.en.commands[w.en.commands.index(b's'):])
        self.assertEqual(w.closed, 1)


class B_UncertainRestepTerminal(unittest.TestCase):
    """(b) uncertain reply on a re-step through the transport: terminal, no resend."""

    def test_uncertain_restep_modes(self):
        cases = [dict(fault=((b's', 2), mode)) for mode in ('send', 'nack', 'noack', 'timeout', 'checksum')]
        cases.append(dict(override={(b's', 2): b'T02thread:1;'}))
        cases.append(dict(override={(b's', 2): b'T05thread:2;'}))
        cases.append(dict(override={(b's', 2): b'S05'}))
        for kw in cases:
            for fragment in (False, True):
                with self.subTest(kw=kw, fragment=fragment):
                    wire = CountingWire(FakeChannel(fragmented=fragment),
                                        zfake({(0, 1): 'zero'}, fragment=fragment, **kw))
                    er, r, e, en, ch, api, w, record = chain(wire)
                    self.assertEqual(r['status'], 'UNRESOLVED', r)
                    self.assertEqual(w.en.commands.count(b's'), 2)
                    self.assertEqual(w.en.commands[-1], b's')
                    self.assertEqual(en.commands[-1], 's')
                    self.assertEqual(r['last_control_observation']['control'], 's')
                    self.assertFalse(r['last_control_observation']['stop_validated'])
                    self.assertEqual(r['traps'][READER], 'absent')
                    self.assertEqual(len(zp_events(r)), 1)
                    self.assertTrue(ch._closed)
                    self.assertEqual(ch._broker._state, 'closed')
                    self.assertEqual(w.closed, 1)
                    self.assertEqual(record['cleanup'], 'owned_process_exit_observed')
                    with self.assertRaises(DiscoveryError):
                        ch.send(frame(b's'), 2)
                    self.assertEqual(w.en.commands.count(b's'), 2)
                    with self.assertRaises(ValueError):
                        en.run()


class C_TransportEventGuardBoundary(unittest.TestCase):
    """(c) _admit_en event guard: 138 events admitted, 139 rejected."""

    class Sink:
        def __init__(self):
            self.data = b''
            self.closed = 0

        def send(self, data, timeout):
            self.data += data
            return len(data)

        def recv(self, cap, timeout):
            raise TimeoutError('no reply in boundary fixture')

        def close(self, timeout):
            self.closed += 1

    def channel(self, events, command='g', hits=0, cursor=0):
        sink = self.Sink()
        p, api, b, t, d = setup(sink)
        ch = b.open_owned(b.claim(t, d), 2)
        probe = Probe(ch, ANNEX, 90., clock=lambda: 0.)
        probe.used = True
        probe.deadline = 65.
        probe.state = 'control_uncertain' if command in ('c', 's') else 'stopped'
        probe.commands = ['g'] * cursor + [command]
        probe.events = [{'kind': 'stop'}] * events
        probe.hits = hits
        ch._en_probe = probe
        ch._en_cursor = cursor
        return ch, sink

    def test_constants(self):
        self.assertEqual(MAX_EVENTS, 138)
        self.assertEqual(MAX_EVENTS, 130 + MAX_ZERO_PROGRESS_PER_RUN)

    def test_138_admitted_139_rejected(self):
        for command in ('g', 's', 'c'):
            with self.subTest(command=command):
                ch, sink = self.channel(138, command)
                self.assertEqual(ch.send(frame(command.encode()), 2), len(frame(command.encode())))
                self.assertEqual(ch._en_cursor, 1)
                self.assertEqual(sink.data, frame(command.encode()))
                ch, sink = self.channel(139, command)
                with self.assertRaisesRegex(DiscoveryError, 'Finite EN budget'):
                    ch.send(frame(command.encode()), 2)
                self.assertEqual(sink.data, b'')
                self.assertEqual(ch._en_cursor, 0)
                self.assertEqual(ch._broker._state, 'failed')

    def test_other_budgets_unchanged(self):
        ch, _ = self.channel(0, 'g', hits=64)
        ch.send(frame(b'g'), 2)
        ch, _ = self.channel(0, 'g', hits=65)
        with self.assertRaisesRegex(DiscoveryError, 'Finite EN budget'):
            ch.send(frame(b'g'), 2)
        ch, _ = self.channel(0, 'g', cursor=11999)
        ch.send(frame(b'g'), 2)
        ch, _ = self.channel(0, 'g', cursor=12000)
        with self.assertRaisesRegex(DiscoveryError, 'Finite EN budget'):
            ch.send(frame(b'g'), 2)

    def test_control_state_mismatch_still_rejected(self):
        ch, _ = self.channel(10, 's')
        ch._en_probe.state = 'stopped'
        with self.assertRaisesRegex(DiscoveryError, 'control state'):
            ch.send(frame(b's'), 2)
        ch, _ = self.channel(10, 'g')
        ch._en_probe.state = 'control_uncertain'
        with self.assertRaisesRegex(DiscoveryError, 'control state'):
            ch.send(frame(b'g'), 2)

    def test_repeated_s_requires_next_command_position(self):
        # A second s frame without a matching new probe.commands entry is a replay.
        ch, sink = self.channel(5, 's')
        ch.send(frame(b's'), 2)
        ch._ack_budget = 0
        with self.assertRaisesRegex(DiscoveryError, 'Only next command'):
            ch.send(frame(b's'), 2)


class D_ActivationLeaseAndBudgets(unittest.TestCase):
    """Claims 2, 3, 5 and 10 checked behaviourally and by exact line diff vs 002."""

    @classmethod
    def setUpClass(cls):
        cls.a = load(HERE / 'activate.py', '_review_activate_003')
        cls.old = load(BASELINE / 'activate.py', '_review_activate_002')

    def evidence(self, **kw):
        transcript = 'synthetic reviewer test, not permission'
        base = dict(message_id='REVIEW_TEST_NOT_PERMISSION', transcript=transcript,
                    transcript_sha256=hashlib.sha256(transcript.encode()).hexdigest(),
                    approval_record='review test only', trial_id=self.a.TRIAL,
                    preparation_freeze_sha256='0' * 64, scope=list(self.a.SCOPE),
                    launch_total_seconds=90)
        base.update(kw)
        return base

    def test_trial_and_scope(self):
        self.assertEqual(self.a.TRIAL, 'isolated_en_trial_003')
        old = self.old.SCOPE
        self.assertEqual(self.a.SCOPE, old[:4] + (ZP_ITEM,) + old[4:])
        self.assertEqual(len(set(self.a.SCOPE)), 8)

    def test_check_scope(self):
        self.assertEqual(self.a.check_scope(self.evidence(), '0' * 64)['message_id'],
                         'REVIEW_TEST_NOT_PERMISSION')
        bad = [dict(message_id=m) for m in CONSUMED]
        bad += [dict(trial_id=t) for t in ('isolated_en_trial_002', 'isolated_en_trial_001', None)]
        bad += [dict(scope=[s for s in self.a.SCOPE if s != ZP_ITEM]),
                dict(scope=list(self.old.SCOPE)),
                dict(scope=[s for s in self.a.SCOPE if s != ZP_ITEM] + [ZP_ITEM]),
                dict(scope=list(self.a.SCOPE) + [ZP_ITEM]),
                dict(preparation_freeze_sha256='b6866a017ac9f8fcc8b73b0277eadf2bb959143920b2f56bffc446e27445332d')]
        bad += [dict(launch_total_seconds=v) for v in (89, 91, 120, 90.5, None)]
        for kw in bad:
            with self.subTest(kw=kw), self.assertRaises(RuntimeError):
                self.a.check_scope(self.evidence(**kw), '0' * 64)
        for m in CONSUMED:
            with self.assertRaisesRegex(RuntimeError, 'Consumed'):
                self.a.check_scope(self.evidence(message_id=m), '0' * 64)

    def changed_lines(self, name):
        old = (BASELINE / name).read_text().splitlines()
        new = (HERE / name).read_text().splitlines()
        return [l for l in difflib.ndiff(old, new) if l[:2] in ('- ', '+ ')]

    def test_only_expected_lines_changed(self):
        expect = {
            'owner_controller.py': ("'isolated_en_trial_002'", "'isolated_en_trial_003'"),
            'windows_owned_transport.py': ('len(probe.events)>130', 'len(probe.events)>138'),
            'prepare_fresh_assets.py': ("work/isolated_en_trial_002'", "work/isolated_en_trial_003'"),
        }
        for name, (old, new) in expect.items():
            with self.subTest(name=name):
                lines = self.changed_lines(name)
                self.assertEqual(len(lines), 2, lines)
                self.assertEqual(lines[0][2:].replace(old, new), lines[1][2:])
        lines = self.changed_lines('activate.py')
        self.assertEqual(len(lines), 6, lines)

    def test_prepare_sources_identical(self):
        import ast

        def assets(path):
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == 'assets' for t in node.targets):
                    return ast.dump(node.value)
            raise AssertionError('assets list missing')
        self.assertEqual(assets(HERE / 'prepare_fresh_assets.py'), assets(BASELINE / 'prepare_fresh_assets.py'))
        text = (HERE / 'prepare_fresh_assets.py').read_text()
        self.assertNotIn('isolated_en_trial_002', text)
        literals = {n.value for n in ast.walk(ast.parse(text))
                    if isinstance(n, ast.Constant) and isinstance(n.value, str)
                    and (':\\' in n.value or n.value.startswith(('work/', 'build/')))}
        self.assertEqual(literals, {
            r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos',
            'work/isolated_en_trial_003',
            r'H:\xemu-win-release\xemu.exe', r'H:\xemu-win-release\bios_retail_4627.bin',
            r'H:\xemu-win-release\mcpx_1.0.bin',
            'build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso',
            'work/dashboard_free_hdd_candidate_001/xbox_hdd_no_dashboard.qcow2',
            'work/dashboard_free_hdd_candidate_001/test_eeprom_r1_disposable.bin',
            'work/isolated_xemu_launch_001/prepare_config.py'})

    def test_budget_literals_present(self):
        owner = (HERE / 'owner_controller.py').read_text()
        for s in ('launch_deadline=launch_started+90.0', 'launch_deadline-10.0',
                  'absolute_deadline=launch_started+15.0', "['launch_elapsed_seconds']>90.0"):
            self.assertIn(s, owner)
        probe = (HERE / 'probe.py').read_text()
        self.assertIn('self.deadline=min(started+65.,self.launch_deadline-10.)', probe)
        self.assertIn('need(self.launch_deadline<=started+90.', probe)
        act = (HERE / 'activate.py').read_text()
        self.assertIn('launch_total_seconds=90,probe_absolute_cutoff_seconds=80,cleanup_reserve_seconds=10', act)
        transport = (HERE / 'windows_owned_transport.py').read_text()
        self.assertIn('0 < timeout <= 65.', transport)

    def owner_attempt(self, trial, message='REVIEW_MSG', consumed=False):
        o = load(HERE / 'owner_controller.py', '_review_owner_003')
        with tempfile.TemporaryDirectory(prefix='en003_review_owner_') as tmp:
            root = Path(tmp)
            inst = root / 'instance'
            inst.mkdir()
            ready = {'paths': {'root': str(inst)}, 'port': 1, 'blockers': []}
            marker = {'trial_id': trial, 'message_id': 'REVIEW_MSG'}
            for d in (root, inst):
                (d / 'ATTEMPT_STARTED.json').write_text(json.dumps(marker))
            if consumed:
                (inst / 'CONSUMED.json').write_text('{}')

            def verify(*a):
                return dict(message_id=message, transcript_sha256='x', approval_record='x',
                            storage_record='x', preparation_record='x')

            def popen(*a, **k):
                raise AssertionError('reviewer test must never launch')
            with patch.object(o, 'ROOT', root), patch.object(o, 'dry_run', lambda: ready), \
                    patch.object(o, 'validate_files_before_launch', lambda: True), \
                    patch('subprocess.Popen', popen):
                try:
                    o.run_once(verify)
                    error = None
                except BaseException as exc:  # noqa: BLE001
                    error = exc
            entered = (inst / 'CONTROLLER_ENTERED.json').exists()
        return error, entered

    def test_owner_lease(self):
        error, entered = self.owner_attempt('isolated_en_trial_002')
        self.assertIsInstance(error, RuntimeError)
        self.assertIn('Matching fresh activation lease', str(error))
        self.assertFalse(entered)
        error, entered = self.owner_attempt('isolated_en_trial_003', message='OTHER')
        self.assertIn('Matching fresh activation lease', str(error))
        self.assertFalse(entered)
        error, entered = self.owner_attempt('isolated_en_trial_003', consumed=True)
        self.assertIn('Matching fresh activation lease', str(error))
        self.assertFalse(entered)
        # Correct lease passes the lease gate, then stops on the missing freeze; no launch.
        error, entered = self.owner_attempt('isolated_en_trial_003')
        self.assertIsInstance(error, FileNotFoundError)
        self.assertIn('PACKAGE_FREEZE.json', str(error))
        self.assertTrue(entered)


if __name__ == '__main__':
    unittest.main(verbosity=2)
