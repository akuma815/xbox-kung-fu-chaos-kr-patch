"""FILE-ONLY integrity validator. Never loads runtime modules or touches Win32/socket."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent
for n,h in json.loads((R/'PACKAGE_FREEZE.json').read_text())['files'].items():
 with (R/n).open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
 assert actual==h,n
for n,h in json.loads((R/'input_pins.json').read_text()).items():
 with (R.parent.parent/n).open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
 assert actual==h,n
for d in (R,R/'instance'):
 for n in ('CURRENT_AUTHORIZATION.json','ATTEMPT_STARTED.json','CONTROLLER_ENTERED.json','CONSUMED.json'):
  assert not (d/n).exists(),'This validator is only for unused unauthorised preparation'
print('PREPARED_NOT_RUN: frozen files and source pins verified; no authorization or attempt markers.')
