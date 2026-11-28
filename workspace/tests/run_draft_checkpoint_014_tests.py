"""Run frozen checkpoint009-014 regression/negative suites and write a new deterministic log."""
import argparse
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
from draft_checkpoint import Inputs,json_bytes,sha,write_new_outputs
LOG='qa/logs/draft_checkpoint_014_tests.json'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    inputs=Inputs(ROOT);sources=sorted((ROOT/'workspace/tests').glob('test_draft_checkpoint_*.py'))
    sources += [ROOT/'workspace/tests/run_draft_checkpoint_014_tests.py',ROOT/'workspace/scripts/draft_checkpoint_006.py',ROOT/'workspace/scripts/publish_draft_checkpoint_014.py']
    for path in sources:inputs.read(path.relative_to(ROOT).as_posix())
    suite=unittest.defaultTestLoader.discover(str(ROOT/'workspace/tests'),pattern='test_draft_checkpoint_*.py')
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    report=dict(status='PASS' if result.wasSuccessful() and not result.skipped else 'FAIL',tests_run=result.testsRun,
        failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        test_scope='checkpoint009-014 historical regression, current753 source/review/future-reader and negative fixtures',
        tested_source_sha256=dict(inputs.hashes),no_game_resource_output=True,UI_or_emulator_used=False)
    if report['status']!='PASS':raise SystemExit('No final log created because tests failed')
    print(json.dumps(write_new_outputs(inputs,{LOG:json_bytes(report)},args.check_existing),indent=2))
if __name__=='__main__':main()
