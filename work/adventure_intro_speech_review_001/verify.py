import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent
for n in ['artifact_hashes.json','preservation_before.json','input_pins.json']:
 for name,want in json.loads((O/n).read_text(encoding='utf-8-sig')).items():
  p=O/name if n=='artifact_hashes.json' else pathlib.Path(name)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==want,str(p)
print('PASS: frozen artifacts and prior evidence; no ASR or decoding run')
