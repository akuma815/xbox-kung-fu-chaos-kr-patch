"""Verify this frozen host package and its unchanged original 004 inputs."""
from pathlib import Path
import json, hashlib
W=Path(__file__).resolve().parent
R=W.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
provenance=json.loads((W/'source_provenance.json').read_text())
for name,value in provenance['files'].items():
    assert sha(R/name)==value, 'Original input changed: '+name
manifest=json.loads((W/'PACKAGE_FREEZE.json').read_text())
for name,value in manifest['files'].items():
    assert sha(W/name)==value, 'Package output changed: '+name
assert manifest['native_implementation_complete'] is False
print('PASS: exact frozen package and all original 004 input pins')
