from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
W=Path(__file__).resolve().parent
freeze=json.loads((W/'PACKAGE_FREEZE.json').read_bytes())
for name,sha in freeze['files'].items():
    if hashlib.sha256((W/name).read_bytes()).hexdigest()!=sha:raise ValueError('Package file mismatch: '+name)
print('PASS_PACKAGE_FREEZE',len(freeze['files']),'files; runtime not tested')
