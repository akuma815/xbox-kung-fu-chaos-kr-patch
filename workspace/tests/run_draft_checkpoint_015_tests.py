"""Run frozen009-014 contracts plus strict015 mutations; deterministic create-only report."""
import argparse
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
from draft_checkpoint import Inputs,json_bytes,write_new_outputs
def main():
    p=argparse.ArgumentParser();p.add_argument('--check-existing',action='store_true');a=p.parse_args();inputs=Inputs(ROOT)
    sources=sorted((ROOT/'workspace/tests').glob('test_draft_checkpoint_*.py'))
    sources += [Path(__file__),ROOT/'workspace/scripts/draft_checkpoint_007.py',ROOT/'workspace/scripts/publish_draft_checkpoint_015.py',ROOT/'workspace/scripts/draft_checkpoint_015_pins.json',ROOT/'workspace/scripts/replay_draft_reviews_015.py']
    for path in sources:inputs.read(path.relative_to(ROOT).as_posix())
    suite=unittest.defaultTestLoader.discover(str(ROOT/'workspace/tests'),pattern='test_draft_checkpoint_*.py')
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    report=dict(status='PASS' if result.wasSuccessful() and not result.skipped else 'FAIL',tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),tested_source_sha256=dict(inputs.hashes),test_scope='Frozen009-014 plus1017 scope, narrow numeric exceptions, literal percent, raw source, approval, overlap, review, lineage, separate ISO equality and future-reader adversarial checks',no_game_resource_output=True,UI_or_emulator_used=False)
    if report['status']!='PASS':raise SystemExit('Tests failed; no report emitted')
    print(json.dumps(write_new_outputs(inputs,{'qa/logs/draft_checkpoint_015_tests_003.json':json_bytes(report)},a.check_existing),indent=2))
if __name__=='__main__':main()
