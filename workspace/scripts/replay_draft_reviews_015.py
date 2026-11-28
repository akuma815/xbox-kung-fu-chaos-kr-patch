"""Read-only historical review replay, excluding ONLY two mutable administrative guards.

Frozen review files are never edited. Historical documentation-preservation claims
are not renewed by this adapter. All semantic, source, package and asset checks run.
"""
import copy
import importlib.util
import json
from pathlib import Path
from contextlib import redirect_stdout
import io
from draft_checkpoint import require,sha,json_bytes
ROOT=Path(__file__).resolve().parents[2]
ADMIN=frozenset(('README.md','docs/STATUS.md'))
ADMIN_REASON='These two live project summaries are maintained after the historical review. Their historical preservation hashes remain recorded, but they are not semantic/source inputs and no current equality to that earlier administrative state is claimed.'

def without_admin(mapping):
    return {k:v for k,v in mapping.items() if k not in ADMIN}

def run(kind):
    relative='work/'+kind+'_review_001/verify_review.py'
    pins=json.loads((ROOT/'workspace/scripts/draft_checkpoint_015_pins.json').read_bytes())
    raw=(ROOT/relative).read_bytes();require(sha(raw)==pins['files'][relative],'Frozen reviewer hash mismatch')
    spec=importlib.util.spec_from_file_location('immutable_review_015_'+kind,ROOT/relative)
    reviewer=importlib.util.module_from_spec(spec);spec.loader.exec_module(reviewer)
    if kind=='settings_control':
        historical_guards=json.loads((ROOT/'work/settings_control_review_001/start_guards.json').read_bytes())['files']
        administrative_baseline={k:historical_guards[k] for k in sorted(ADMIN)}
        original=reviewer.get_bundle
        def bundle():
            b=original();b['guards']=without_admin(b['guards']);b['actual_guards']=without_admin(b['actual_guards']);return b
        reviewer.get_bundle=bundle
        report=reviewer.report();expected=json.loads((ROOT/'work/settings_control_review_001/report.json').read_bytes())
        excluded=set(json.loads((ROOT/'work/settings_control_review_001/start_guards.json').read_bytes())['files'])&ADMIN
        expected['guarded_existing_files_unchanged']-=len(excluded)
        require(report==expected,'Settings nonadministrative review replay differs')
        digest=sha(json_bytes(report))
    elif kind=='results_statistics':
        historical_guards=json.loads((ROOT/'work/results_statistics_review_001/pins.json').read_bytes())['preservation']
        administrative_baseline={k:historical_guards[k] for k in sorted(ADMIN)}
        original=reviewer.verify_pins
        def verify(pins,preservation=False):
            filtered=copy.deepcopy(pins);filtered['preservation']=without_admin(filtered['preservation'])
            return original(filtered,preservation)
        reviewer.verify_pins=verify
        with redirect_stdout(io.StringIO()) as output:reviewer.main(False)
        digest=sha(output.getvalue().encode('utf8'))
    else:raise ValueError('Adapter only allows the two known administrative guard schemas')
    return dict(status='PASS_NONADMINISTRATIVE_REPLAY',reviewer=relative,reviewer_sha256=sha(raw),
      excluded_historical_administrative_guards=sorted(ADMIN),historical_live_document_preservation_claim_renewed=False,
      reason=ADMIN_REASON,historical_administrative_baseline=administrative_baseline,
      semantic_source_package_asset_checks_unchanged=True,replayed_result_sha256=digest,
      frozen_outputs_modified=False,human_approval=False,distribution_eligible=False,runtime_verified=False)

if __name__=='__main__':
    import sys
    print(json.dumps(run(sys.argv[1]),indent=2))
