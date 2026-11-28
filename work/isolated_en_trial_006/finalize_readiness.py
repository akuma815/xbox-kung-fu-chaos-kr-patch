"""Finalize READINESS.json after prepare_fresh_assets.py (same transformation as trials 003/004/005).
File-only. Runs once: refuses unless READINESS is the exact unfinalized script output."""
from pathlib import Path
import json
R=Path(__file__).resolve().parent
p=R/'READINESS.json'
r=json.loads(p.read_text(encoding='utf-8'))
expected_blockers=['EN protocol freeze/review and complete owner integration pending','Independent preparation binding review pending','Fresh current user authorization required']
if r.get('status')!='PREPARING_NOT_RUN' or r.get('blockers')!=expected_blockers or r.get('runtime_authorized') is not False or r.get('runtime_run') is not False:
    raise SystemExit('READINESS is not the unfinalized prepare output; refusing')
if not str(r['paths']['root']).endswith('isolated_en_trial_006\\instance'):
    raise SystemExit('Unexpected instance root; refusing')
r['status']='PREPARED_NOT_RUN'; r['blockers']=[]; r['runtime_integrated']=True
r['activation_requirements']=['Final independent PASS_EN_PREPARATION_BINDING review for this exact 006 freeze',
 'Fresh actual user permission and current authorization bound to the 006 scope, including post_dictionary_frame_trace_0x1A163E_0x1A1643_0x1833FD_0x1F28D5_3_frames_max24_frames_72_drains_32_teardowns_metadata_only',
 'Explicit --run-once with exact current authorization and independent review hashes']
r['internal_timestamps_are_permission_expiry']=False
r['diagnostic_delta']='005 phases A/B unchanged; owner enables phase C after dictionary success: frame call 0x1A163E, frame return 0x1A1643, shared drain call 0x1833FD (index 0/1/2, index-1 queue count), raster teardown 0x1F28D5 (selected native compare); success after 3 frames with an index-1 drain; budgets 24 frame calls, 72 drains, 32 teardowns (teardown budget only truncates); events 578, memory 32768, inbound wire 524288 in probe and owned transport.'
r['provenance_delta']='Unchanged from 002-005'
p.write_text(json.dumps(r,indent=2),encoding='utf-8')
print('READINESS finalized')
