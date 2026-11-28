"""File-only pin verification. Reads only named authored/source files."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
for base,name in ((D,'PACKAGE_FREEZE.json'),(D.parent.parent,'input_pins.json')):
    record=json.loads((D/name).read_text(encoding='utf-8-sig'))
    files=record['files'] if 'files' in record else record
    for relative,expected in files.items():
        actual=hashlib.sha256((base/relative).read_bytes()).hexdigest()
        if actual!=expected:raise SystemExit('PIN MISMATCH: '+relative)
print('PASS: implementation and source/dependency pins; no runtime or storage read')
