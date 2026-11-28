from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
for p,h in json.loads((O/'technical_input_pins.json').read_text()).items():assert sha(Path(p).read_bytes())==h,p
e=json.loads((O/'evidence.json').read_text());b=Path(e['source_xbe']).read_bytes();assert sha(b)==e['source_sha256']
for r in e['ranges']+e['data']:
 raw=bytes.fromhex(r['hex']);assert b[r['file_offset']:r['file_offset']+len(raw)]==raw and sha(raw)==r['sha256']
for p,h in json.loads((O/'artifact_hashes.json').read_text()).items():assert sha((O/p).read_bytes())==h,p
print('PASS: original XBE, bounded bytes, sealed prior artifacts and current report. Mutable README/STATUS snapshots are not enforced.')
