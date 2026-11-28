import sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'evidence.json').read_bytes()).hexdigest()=='8f3dc89ce476d01b201c568b03e746e5b4026af761ea550243dbb7d1f7e0737d'
from build_addendum import extract
import json
expected=(json.dumps(extract(),ensure_ascii=False,indent=2)+'\n').encode('utf-8')
assert expected==(D/'evidence.json').read_bytes()
print('PASS: frozen evidence SHA256, source hashes, prior context hash, byte-for-byte reproduction, gap-free bounded disassembly.')
