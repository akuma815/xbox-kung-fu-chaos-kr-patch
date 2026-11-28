"""Check frozen continuation and every preserved prior input file."""
from pathlib import Path
import hashlib,json
W=Path(__file__).resolve().parent;R=W.parents[1]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in json.loads((W/'prior_package_pins.json').read_text())['files'].items():
    assert H(R/n)==h,n
for n,h in json.loads((W/'PACKAGE_FREEZE.json').read_text())['files'].items():
    assert H(W/n)==h,n
print('PASS: frozen006 and all40 preserved prior input files')
