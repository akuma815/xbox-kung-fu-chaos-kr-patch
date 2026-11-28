"""Reviewer harness for isolated_en_trial_003 (code review only, offline, fakes only).

Run from this folder:  python3 -B -m unittest -v test_review_003
- Verifies CODE_FREEZE.json and all 134 input pins against the real tree (read-only).
- Builds a temporary mirror of work/ (outside the reviewed folders), copies the candidate
  plus review_inner_tests.py into it and runs the candidate suite and the reviewer tests.
- Builds mutant mirrors and requires each mutant to be killed by at least one test.
Never launches xemu, opens sockets, spawns anything but `python -B -m unittest`, or
calls Win32. Never writes into isolated_en_trial_002/003.
"""
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
TREE = WORK.parent
CAND = WORK / 'isolated_en_trial_003'
BASE = WORK / 'isolated_en_trial_002'
CODE_FREEZE_SHA = '9e96770b622092ce6aad4e5073096e80810b1431a5aa541607bbe6f5072bb6ad'
ENV_ONLY = {'test_inputs_private_attributes_and_config',
            'test_controller_without_authority_never_launches'}
CANDIDATE_SUITE = ['test_binding', 'test_diagnostics', 'test_en_chain', 'test_entry_probe',
                   'test_launch_budget', 'test_owned_integration', 'test_owner_orchestration',
                   'test_probe', 'test_provenance', 'test_zero_progress', 'test_chain_zero_progress']
ZP_ITEM = "'zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max8_per_run',"

MUTANTS = {
    'guard_left_130': ('windows_owned_transport.py', 'len(probe.events)>138', 'len(probe.events)>130'),
    'guard_139': ('windows_owned_transport.py', 'len(probe.events)>138', 'len(probe.events)>139'),
    'scope_missing_zero_progress': ('activate.py', ZP_ITEM, ''),
    'owner_lease_still_002': ('owner_controller.py', "!='isolated_en_trial_003'", "!='isolated_en_trial_002'"),
    # extra mutants
    'guard_137': ('windows_owned_transport.py', 'len(probe.events)>138', 'len(probe.events)>137'),
    'activate_trial_002': ('activate.py', "TRIAL='isolated_en_trial_003'", "TRIAL='isolated_en_trial_002'"),
    'probe_max_events_130': ('probe.py', 'MAX_EVENTS=130+MAX_ZERO_PROGRESS_PER_RUN', 'MAX_EVENTS=130'),
    'consumed_42fd_dropped': ('activate.py', ",'Sentinel_42fd867e35648191b96a095006056c7d')", ",)"),
}
MUTANT_SUITE = ['test_binding', 'test_owner_orchestration', 'test_chain_zero_progress',
                'review_inner_tests.C_TransportEventGuardBoundary',
                'review_inner_tests.D_ActivationLeaseAndBudgets',
                'review_inner_tests.A_ZeroProgressThroughOwnedChannel.test_maximum_events_success_path_through_transport']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _writable(func, path, _):
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    func(path)


def mirror(mutant=None):
    root = Path(tempfile.mkdtemp(prefix='en003_review_mirror_'))
    ignore = shutil.ignore_patterns('__pycache__', 'temp', HERE.name)
    shutil.copytree(WORK, root / 'work', ignore=ignore)
    pkg = root / 'work' / CAND.name
    shutil.copy2(HERE / 'review_inner_tests.py', pkg / 'review_inner_tests.py')
    if mutant:
        name, old, new = MUTANTS[mutant]
        target = pkg / name
        text = target.read_text()
        assert text.count(old) == 1, (mutant, old)
        os.chmod(target, stat.S_IWRITE | stat.S_IREAD)
        target.write_text(text.replace(old, new))
    return root, pkg


def run_suite(pkg, modules):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', *modules],
                          cwd=pkg, capture_output=True, text=True, timeout=1200, env=env)
    out = proc.stdout + proc.stderr
    failed = set(re.findall(r'^(\w+) \([\w.]+\)[^\n]*\.\.\. (?:FAIL|ERROR)$', out, re.M))
    failed |= set(re.findall(r'^(?:FAIL|ERROR): (\w+) ', out, re.M))
    ran = re.search(r'^Ran (\d+) test', out, re.M)
    return int(ran[1]) if ran else 0, failed, out


class Integrity(unittest.TestCase):
    def test_code_freeze(self):
        self.assertEqual(sha(CAND / 'CODE_FREEZE.json'), CODE_FREEZE_SHA)
        files = json.loads((CAND / 'CODE_FREEZE.json').read_text())['files']
        for name, digest in files.items():
            self.assertEqual(sha(CAND / name), digest, name)
        self.assertEqual(sorted(p.name for p in CAND.iterdir() if p.is_file()),
                         sorted(list(files) + ['CODE_FREEZE.json']))

    def test_input_pins(self):
        old = json.loads((BASE / 'input_pins.json').read_text())
        new = json.loads((CAND / 'input_pins.json').read_text())
        self.assertEqual(len(old), 117)
        self.assertEqual(len(new), 134)
        self.assertEqual({k: new[k] for k in old}, old)
        for rel, digest in new.items():
            self.assertTrue((TREE / rel).is_file(), rel)
            self.assertEqual(sha(TREE / rel), digest, rel)

    def test_unchanged_files_and_probe_identity(self):
        for name in ('discovery_adapter.py', 'entry_probe.py', 'run_authorized_once.py',
                     'verify_package.py', 'test_diagnostics.py', 'test_en_chain.py',
                     'test_entry_probe.py', 'test_launch_budget.py', 'test_owned_integration.py',
                     'test_probe.py', 'test_provenance.py'):
            self.assertEqual(sha(CAND / name), sha(BASE / name), name)
        self.assertEqual((CAND / 'probe.py').read_bytes(),
                         (WORK / 'en_zero_progress_probe_001/probe.py').read_bytes())
        self.assertEqual(sha(BASE / 'PACKAGE_FREEZE.json'),
                         'b6866a017ac9f8fcc8b73b0277eadf2bb959143920b2f56bffc446e27445332d')

    def test_no_consumption_or_authorization_state_in_candidate(self):
        for name in ('CURRENT_AUTHORIZATION.json', 'ATTEMPT_STARTED.json', 'CONTROLLER_ENTERED.json',
                     'CONSUMED.json', 'PACKAGE_FREEZE.json', 'READINESS.json',
                     'PREPARED_ASSETS.json', 'OUTCOME.json', 'instance'):
            self.assertFalse((CAND / name).exists(), name)


class SuitesInMirror(unittest.TestCase):
    def test_candidate_and_reviewer_suites(self):
        root, pkg = mirror()
        try:
            ran, failed, out = run_suite(pkg, CANDIDATE_SUITE + ['review_inner_tests'])
        finally:
            shutil.rmtree(root, onerror=_writable)
        print('\n[review] mirror candidate+reviewer: ran=%d failed=%s' % (ran, sorted(failed)))
        self.assertEqual(ran, 95 + 17, out[-3000:])
        self.assertEqual(failed, ENV_ONLY, out[-6000:])


class Mutants(unittest.TestCase):
    def test_every_mutant_killed(self):
        report = {}
        for mutant in MUTANTS:
            root, pkg = mirror(mutant)
            try:
                ran, failed, out = run_suite(pkg, MUTANT_SUITE)
            finally:
                shutil.rmtree(root, onerror=_writable)
            killers = sorted(failed - ENV_ONLY)
            report[mutant] = killers
            print('\n[review] mutant %s: ran=%d killed_by=%s' % (mutant, ran, killers))
            with self.subTest(mutant=mutant):
                self.assertTrue(ran > 0, out[-2000:])
                self.assertTrue(killers, 'mutant survived: ' + mutant)
        print('\n[review] mutant report: ' + json.dumps(report))


if __name__ == '__main__':
    unittest.main(verbosity=2)
