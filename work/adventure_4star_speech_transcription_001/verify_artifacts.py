import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in json.loads((O/'input_pins.json').read_text()).items():assert sha(pathlib.Path(p))==h,p
for n,h in json.loads((O/'artifact_hashes.json').read_text()).items():assert sha(O/n)==h,n
print('PASS: frozen outputs and original evidence inputs unchanged; no ASR rerun')
