import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
h=lambda b:hashlib.sha256(b).hexdigest()
checks={}
for p,s in json.loads((O/'input_pins.json').read_text()).items():checks[p]=h(pathlib.Path(p).read_bytes())==s
j=json.loads((O/'source_identity.json').read_text());a=j['archive']
with pathlib.Path(j['iso']).open('rb') as f:f.seek(a['offset']);b=f.read(a['size'])
checks['original_archive']=h(b)==j['archive_sha256']
for m in j['members']:
 s=m['source'];checks[s['name']]=h(b[s['offset']:s['offset']+s['size']])==s['sha256']
assert all(checks.values());(O/'integrity_after.json').write_text(json.dumps(checks,indent=2))
(O/'artifact_hashes.json').write_text(json.dumps({p.name:h(p.read_bytes()) for p in sorted(O.iterdir()) if p.is_file() and p.name!='artifact_hashes.json'},indent=2))
print('manifest',h((O/'artifact_hashes.json').read_bytes()));print('report',h((O/'REPORT.md').read_bytes()))
