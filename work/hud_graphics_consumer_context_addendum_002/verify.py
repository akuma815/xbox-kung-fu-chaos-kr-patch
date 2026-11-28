import sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'evidence.json').read_bytes()).hexdigest()=='978feb243cf43d1a77f2e9465f75b7067da6589bd948135997f04e19eb9786fb'
from build_evidence import make
assert make()==(D/'evidence.json').read_bytes()
print('PASS: frozen evidence hash, exact original-source regeneration, gap-free bounded disassembly, prior evidence integrity.')
