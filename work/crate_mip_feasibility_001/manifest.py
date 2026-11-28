from pathlib import Path
import hashlib,json
O=Path(__file__).resolve().parent
pins={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file() and p.name!='artifact_manifest.json'}
(O/'artifact_manifest.json').write_text(json.dumps({'status':'unselected_bounded_feasibility_not_native_product','files':pins},indent=2),encoding='utf8')
