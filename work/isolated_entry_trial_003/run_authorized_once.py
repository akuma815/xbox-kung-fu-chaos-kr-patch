"""Current single user-authorized trial. Inert without explicit run flag and final review hash."""
from pathlib import Path
import hashlib,json,sys,types
ROOT=Path(__file__).resolve().parent
AUTH_SHA='c8bb4cc5fbef681024ed502df66ecb2630628002e8823249beb8824ab849d18d'
REVIEW=ROOT.parent/'entry_preparation_review_003/REVIEW_BINDING.json'
def main():
 if len(sys.argv)!=3 or sys.argv[1]!='--run-once':raise SystemExit('Inert: explicit --run-once and trusted final review hash required')
 review_hash=sys.argv[2]
 if len(review_hash)!=64 or any(c not in '0123456789abcdef' for c in review_hash):raise RuntimeError('Exact review hash required')
 if hashlib.sha256(REVIEW.read_bytes()).hexdigest()!=review_hash:raise RuntimeError('Review changed')
 review=json.loads(REVIEW.read_text());freeze_raw=(ROOT/'PACKAGE_FREEZE.json').read_bytes()
 if hashlib.sha256(freeze_raw).hexdigest()!=review['preparation_freeze_sha256']:raise RuntimeError('Preparation changed')
 pins=json.loads(freeze_raw)['files'];raw=(ROOT/'activate.py').read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pins['activate.py']:raise RuntimeError('Activation changed')
 module=types.ModuleType('_current_authorized_activation');module.__file__=str(ROOT/'activate.py');exec(compile(raw,module.__file__,'exec'),module.__dict__)
 auth_raw=(ROOT/'CURRENT_AUTHORIZATION.json').read_bytes()
 if hashlib.sha256(auth_raw).hexdigest()!=AUTH_SHA:raise RuntimeError('Current approval record changed')
 approval=json.loads(auth_raw)
 if approval['message_id']!='Sentinel_cb39f1077ac48191b52ff709a8e1914e':raise RuntimeError('Not current approval')
 expected_paths=json.loads((ROOT/'READINESS.json').read_text())['paths']
 def verify_current_scope(intent,process,instance):
  if hashlib.sha256((ROOT/'CURRENT_AUTHORIZATION.json').read_bytes()).hexdigest()!=AUTH_SHA:raise RuntimeError('Current approval changed')
  if intent['paths']!=expected_paths or intent['port']!=43217 or intent['acceleration']!='tcg' or intent['launch_total_seconds']!=90 or intent['probe_seconds']!=65 or intent['probe_absolute_cutoff_seconds']!=80 or intent['stop_wait_seconds']!=60:raise RuntimeError('Outside current one-shot scope/budget')
  if intent['scope']!=approval['scope'] or intent['startup']!='-S; CPU initially stopped; exact c is first intentional execution':raise RuntimeError('Wrong entry/startup scope')
  return approval.copy()
 # The caller has verified current conversation and supplied exact final review hash.
 result=module.activate(trusted_current_scope_verifier=verify_current_scope,review_path=REVIEW,review_sha256=review_hash)
 encoded=json.dumps(result,indent=2,default=lambda v:{'hex':v.hex()} if isinstance(v,bytes) else str(v))
 try:(ROOT/'OUTCOME.json').write_text(encoded,encoding='utf-8')
 except BaseException as e:print('Outcome file write failed after controller cleanup: '+repr(e),flush=True)
 print(encoded,flush=True)
if __name__=='__main__':main()
