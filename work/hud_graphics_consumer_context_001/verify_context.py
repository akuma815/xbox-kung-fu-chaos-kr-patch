from pathlib import Path
import hashlib,json,runpy,sys
HERE=Path(__file__).resolve().parent
EXPECTED_CONTEXT='60cab62dd25de77e8d2f27e7bda6cb1125560c6d2ae778f45a169a8681b8bbe4'
p=HERE/'context.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED_CONTEXT,'frozen context changed'
x=json.loads(p.read_bytes());assert len(x['alphabet47'])==47 and len(x['feedback7'])==7 and len(x['banner27'])==27
assert all('boundary_status' not in r for r in x['evidence'].values())
sys.argv=[str(HERE/'build_context.py'),'--verify'];runpy.run_path(sys.argv[0],run_name='__main__')
print('PASS: frozen expected context hash, finite denominators, complete recorded instruction boundaries')
