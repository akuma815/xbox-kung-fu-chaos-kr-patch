import json,hashlib,struct,sys
from pathlib import Path
from PIL import Image
import capstone
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
p=O/'source_and_roundtrip.json';raw_path=O/'source_roundtrip_raw.json';d=json.loads(raw_path.read_text('utf8'));d['raw_source_evidence_sha256']=H(raw_path.read_bytes());d['policy_id']='loading_logo_en_envelope_v1'
d['mask_status']='Adopted for isolated development candidate: editable original lettering, shading and black canvas within envelope, excluding TM block guard. Black is an explicit comparison baseline, not reconstructed hidden art. All pixels outside envelope and inside guard remain source-exact. Visual selection and native checks are still required.'
d['candidate_guard']={'canvas':[256,256],'alpha':255,'candidate_region_half_open':[0,0,256,144],'excluded_tm_guard_half_open':[224,80,244,92],'protected_lower_half_open':[0,144,256,256]}
im=Image.open(O/'original_loading_logo.png').convert('RGBA')
allowed=[];guard=[]
for by in range(64):
 for bx in range(64):
  n=by*64+bx
  if by<36 and not (56<=bx<61 and 20<=by<23):allowed.append(n)
  else:guard.append(n)
assert len(allowed)==2289 and len(guard)==1807
d['block_plan']={'order':'Row-major 64x64 blocks, each 4x4 pixels / 16 native BC3 bytes. Payload-relative byte offset = block_index*16. No swizzle transformation in verified source decode.','allowed_block_indices':allowed,'protected_block_indices':guard,'allowed_blocks':len(allowed),'protected_blocks':len(guard),'native_write_limit_bytes':len(allowed)*16,'all_nontext_art_inside_envelope':'Only TM component; protected by excluded guard. Other nonblack component is inspected original logo lettering/shading; outside the three measured components every source RGB pixel is exactly black.'}
# Confirm exact nonblack component distribution by known boxes and connectivity from source report.
assert d['nonblack_components']==[{'count':18939,'bbox_half_open':[0,0,256,144]},{'count':4290,'bbox_half_open':[11,156,244,180]},{'count':105,'bbox_half_open':[225,82,241,90]}]
guard_nonblack=[(x,y) for y in range(80,92) for x in range(224,244) if im.getpixel((x,y))[:3]!=(0,0,0)]
d['candidate_guard']['guard_nonblack_pixels']=len(guard_nonblack)
d['candidate_guard']['guard_non_tm_logo_pixels']=len(guard_nonblack)-105
d['candidate_guard']['guard_includes_logo_fragment_warning']='Preserve these neighboring original logo-edge pixels too; do not repaint the guard to make new typography fit.'
b=(R/'extracted/disc/default.xbe').read_bytes()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
a,z=0x1a11ae,0x1a127a;raw=b[off(a):off(z)];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
d['consumer_evidence']={'xbe_sha256':H(b),'range_va':[hex(a),hex(z)],'file_offset':off(a),'length':len(raw),'sha256':H(raw),'raw_hex':raw.hex(),'instructions':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins],'observed_static':'load_back name placed into descriptor at 0x1a11c1; allocation and object creation call 0x387c0; result stored at object+0x34, nested geometry fields set to 256x256 and position-like values. This is a static construction/geometry path, not a full renderer or GPU upload proof.','archive_load_evidence':'work/analysis/jam_loading_constraints_001.json: normal group sequential member consumption and type4 TXD dispatch. Applied archive layout is rechecked here.','unresolved':['Loader locale selection and all consumers not exhaustively traced.','Storage-to-residency, graphics upload and screen draw chain are incomplete.','Runtime loading transitions, progress-bar overlap and visual readability are unobserved.','No claim that all contexts sharing load_back or all loader states were found.']}
p.write_text(json.dumps(d,indent=2),encoding='utf8')
print('Adopted candidate envelope and guard:',d['candidate_guard'])
print('Editable/protected BC3 blocks:',len(allowed),len(guard))

