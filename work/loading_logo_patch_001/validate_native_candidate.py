"""Read-only candidate verifier. Never writes game assets or creates image artwork."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image
if sys.flags.optimize:raise RuntimeError('Optimized Python is forbidden: verification must not be disabled')
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
d=json.loads((O/'source_and_roundtrip.json').read_text('utf8'))
assert d.get('policy_id')=='loading_logo_en_envelope_v1', 'Missing/stale policy'
assert d['candidate_guard']['candidate_region_half_open']==[0,0,256,144] and d['candidate_guard']['excluded_tm_guard_half_open']==[224,80,244,92], 'Stale guard'
expected=[n for n in range(4096) if n//64<36 and not(56<=n%64<61 and 20<=n//64<23)]
assert d['block_plan']['allowed_block_indices']==expected and d['block_plan']['protected_block_indices']==[n for n in range(4096) if n not in set(expected)], 'Stale block plan'
v=next(v for v in d['variants'] if v['asset']['container']=='loader_en.group')
H=lambda b:hashlib.sha256(b).hexdigest()
source_iso=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
if source_iso.stat().st_size!=3478323200:raise ValueError('Source profile size mismatch')
with source_iso.open('rb') as f:
 f.seek(v['archive']['iso_offset']);src=f.read(v['archive']['size'])
assert H(src)==v['archive']['sha256']
start=v['pixel_payload']['archive_start'];original=src[start:start+65536]
old=Image.frombytes('RGBA',(256,256),original,'bcn',(3,'DXT5'))
def verify(candidate):
 if len(candidate)!=65536:raise ValueError('Native BC3 payload must remain exactly 65536 bytes')
 for n in d['block_plan']['protected_block_indices']:
  if candidate[n*16:(n+1)*16]!=original[n*16:(n+1)*16]:raise ValueError('Protected native block changed: '+str(n))
 new=Image.frombytes('RGBA',(256,256),candidate,'bcn',(3,'DXT5'))
 if new.getchannel('A').getextrema()!=(255,255):raise ValueError('Nonopaque decoded pixels')
 for n in d['block_plan']['protected_block_indices']:
  x=(n%64)*4;y=(n//64)*4
  if new.crop((x,y,x+4,y+4)).tobytes()!=old.crop((x,y,x+4,y+4)).tobytes():raise ValueError('Protected decoded pixel drift')
 writes=[]
 for n in d['block_plan']['allowed_block_indices']:
  a=n*16; z=a+16
  if candidate[a:z]!=original[a:z]:
   writes.append({'writer':'loading_logo_en_bc3','purpose':'Korean development loading logo','archive_offset':start+a,'size':16,'expected_source_hex':original[a:z].hex(),'final_hex':candidate[a:z].hex()})
 rebuilt=bytearray(src)
 for w in writes:
  a=w['archive_offset'];z=a+w['size']
  assert src[a:z].hex()==w['expected_source_hex']
  rebuilt[a:z]=bytes.fromhex(w['final_hex'])
 assert len(rebuilt)==len(src)
 assert bytes(rebuilt[:start])==src[:start] and bytes(rebuilt[start+65536:])==src[start+65536:]
 assert bytes(rebuilt[start:start+65536])==candidate
 explained={k for w in writes for k in range(w['archive_offset'],w['archive_offset']+w['size'])}
 assert all(a==b or i in explained for i,(a,b) in enumerate(zip(src,rebuilt)))
 return {'status':'PASS','source_archive_sha256':H(src),'candidate_payload_sha256':H(candidate),'derived_archive_sha256':H(rebuilt),'expected_writes':writes,'scope':'Static protection only. No creative approval, compressor-quality or runtime claim.'}
if __name__=='__main__':
 if sys.argv[1:]==['--self-test']:
  assert verify(original)['expected_writes']==[]
  bad=bytearray(original);bad[d['block_plan']['protected_block_indices'][0]*16]^=1
  for candidate in [bytes(bad),original[:-1],original+b'\0']:
   try:verify(candidate)
   except ValueError:pass
   else:raise AssertionError('Invalid input accepted')
  print('PASS: source no-op accepted; protected-byte mutation, truncation and appended tail rejected.')
 elif len(sys.argv)==2:print(json.dumps(verify(Path(sys.argv[1]).read_bytes()),indent=2))
 else:raise SystemExit('Usage: validate_native_candidate.py --self-test | NATIVE_BC3_PAYLOAD')
 
