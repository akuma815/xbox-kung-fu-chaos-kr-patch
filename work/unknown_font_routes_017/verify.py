import sys
sys.dont_write_bytecode=True
import runpy,json,hashlib,struct
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent.parent
sys.argv=[str(D/'analyze.py'),'--check'];runpy.run_path(str(D/'analyze.py'),run_name='__main__')
e=json.loads((D/'evidence.json').read_text(encoding='utf8'))
iso=R/e['source_disc_slice']['path']
with iso.open('rb') as f:f.seek(448380928);types=f.read(1867)
assert types==(R/'extracted/disc/types.txt').read_bytes()
# Independent safety checks: source CEnumType dispatch must reject a wrong serializer.
v=bytes.fromhex(e['vtables'][0]['bytes_hex'])
def verify_dispatch(raw):assert struct.unpack_from('<I',raw,16)[0]==0x110b00
verify_dispatch(v)
mut=bytearray(v);struct.pack_into('<I',mut,16,0x110ac0)
try:verify_dispatch(mut)
except AssertionError:pass
else:raise AssertionError('mutated serializer was accepted')
def verify_binding(t):
 for i,k in enumerate(['ONE','TWO','THREE','FOUR'],1):assert f'PLAYER_{i}_TEAM (PLAYER_TEAM PLAYER_TEAM_{k})' in t
s=e['source_blocks'][1]['text'];verify_binding(s)
try:verify_binding(s.replace('PLAYER_1_TEAM (PLAYER_TEAM PLAYER_TEAM_ONE)','PLAYER_1_TEAM (PLAYER_TEAM PLAYER_TEAM_FOUR)'))
except AssertionError:pass
else:raise AssertionError('mutated team binding was accepted')
print(json.dumps(dict(status='PASS',types_original_disc_offset=448380928,types_size=1867,types_sha256=hashlib.sha256(types).hexdigest(),mutations_rejected=2,conditional_route_ids=[x['id'] for x in e['entries'] if x['styles']],unresolved_count=sum(x['status']=='unresolved' for x in e['entries']))))
