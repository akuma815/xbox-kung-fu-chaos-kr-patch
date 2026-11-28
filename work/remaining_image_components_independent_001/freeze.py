from pathlib import Path
import hashlib,json
O=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files={str(p.relative_to(O)):H(p) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='FREEZE.json'}
(O/'FREEZE.json').write_text(json.dumps({'status':'PASS_FILE_ONLY_DEVELOPMENT_BOTH','files':files},indent=2),encoding='utf8')
for name in ['REPORT.md','lives_review.json','disc_png/REPORT.md','disc_png/verification.json','FREEZE.json']: print(name,H(O/name))
