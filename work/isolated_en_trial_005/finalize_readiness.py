"""Finalize READINESS.json after prepare_fresh_assets.py (same transformation as trials 003/004).
File-only. Runs once: refuses unless READINESS is the exact unfinalized script output."""
from pathlib import Path
import json
R=Path(__file__).resolve().parent
p=R/'READINESS.json'
r=json.loads(p.read_text(encoding='utf-8'))
expected_blockers=['EN protocol freeze/review and complete owner integration pending','Independent preparation binding review pending','Fresh current user authorization required']
if r.get('status')!='PREPARING_NOT_RUN' or r.get('blockers')!=expected_blockers or r.get('runtime_authorized') is not False or r.get('runtime_run') is not False:
    raise SystemExit('READINESS is not the unfinalized prepare output; refusing')
if not str(r['paths']['root']).endswith('isolated_en_trial_005\\instance'):
    raise SystemExit('Unexpected instance root; refusing')
r['status']='PREPARED_NOT_RUN'; r['blockers']=[]; r['runtime_integrated']=True
r['activation_requirements']=['Final independent PASS_EN_PREPARATION_BINDING review for this exact 005 freeze',
 'Fresh actual user permission and current authorization bound to the 005 scope, including zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max48_per_run',
 'Explicit --run-once with exact current authorization and independent review hashes']
r['internal_timestamps_are_permission_expiry']=False
r['diagnostic_delta']='004 TXD-phase design unchanged; zero-progress per-run limit 8 -> 48 (per-site 3 unchanged); events 274 in probe and owned transport; control events record elapsed_s from the probe monotonic clock.'
r['provenance_delta']='Unchanged from 002/003/004'
p.write_text(json.dumps(r,indent=2),encoding='utf-8')
print('READINESS finalized')
