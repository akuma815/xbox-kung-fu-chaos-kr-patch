from pathlib import Path
import hashlib,json
W=Path(__file__).resolve().parent;R=W.parents[1]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((W/'prior_package_pins.json').read_text())['files']
for n,h in prior.items():assert H(R/n)==h,n
for n,h in json.loads((W/'PACKAGE_FREEZE.json').read_text())['files'].items():assert H(W/n)==h,n
print('PASS: frozen008 and',len(prior),'preserved prior input files')
