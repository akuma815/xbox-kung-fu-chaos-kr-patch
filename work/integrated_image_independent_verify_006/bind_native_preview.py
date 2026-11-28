import json,hashlib,importlib.util
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def load(p):return json.loads((R/p).read_bytes())
# Compile existing independent reference into memory; no importing producer code or writing caches.
ns={};exec(compile((R/'work/loading_logo_independent_verify_001/bc3_reference.py').read_text('utf8'),'independent_bc3_reference','exec'),ns)
v={ '__file__':str(W/'verify.py'),'__name__':'independent_verifier' };exec(compile((W/'verify.py').read_text('utf-8-sig'),'independent_iso_verifier','exec'),v)
final=R/'build/poc_integrated_1010_006/KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso'
fs,_=v['filesystem'](final);e=fs['loader_en.group']
with final.open('rb')as f:f.seek(e['sector']*2048);raw=f.read(e['size'])
tx,ms,ps,size,info=v['parse'](raw);payload=tx[ps:ps+size];rgba=ns['decode_bc3'](payload)
selection_path='work/loading_logo_native_001/development_selection_002.json';evidence_path='work/loading_logo_independent_verify_001/final_candidate_checks.json'
require(H((R/selection_path).read_bytes())=='b3dbedbb9457c1c730dd15cc82cb05bc44de54d36ee385f5765ff65973bd77a1','selection identity')
require(H((R/evidence_path).read_bytes())=='7cf882baa5aba359670dd5e62de99259565a060e3f758676532c801707994e6b','native independent evidence identity')
sel=load(selection_path);ev=load(evidence_path)['candidate'];base=R/sel['candidate_directory']
for name,h in sel['selected_files_sha256'].items():require(H((base/name).read_bytes())==h,'selection asset '+name)
require(raw==(base/'loader_en.group').read_bytes() and tx==(base/'loader_en.txd').read_bytes() and payload==(base/'load_back.bc3').read_bytes(),'exact final native re-extraction')
with Image.open(base/'native_decoded_256.png')as im:require(im.size==(256,256) and im.convert('RGBA').tobytes()==rgba,'final reference pixels differ from selected preview')
require(H(rgba)==ev['independent_reference_rgba_sha256'],'independent decoding evidence')
with v['S'].open('rb')as f:f.seek(e['sector']*2048);old=f.read(e['size'])
otx,_,ops,on,_=v['parse'](old);original=ns['decode_bc3'](otx[ops:ops+on]);protected=0
for y in range(256):
 for x in range(256):
  if y>=144 or (224<=x<244 and 80<=y<92):
   i=(y*256+x)*4;require(original[i:i+4]==rgba[i:i+4],'protected pixel');protected+=1
require(set(rgba[3::4])=={255},'nonopaque final pixel')
d=v['native'](old,raw);require(d['changed_blocks']==ev['changed_block_indices'] and d['changed_bytes']==ev['changed_byte_count'],'independent native difference population')
report=dict(status='PASS_FINAL_ISO_NATIVE_PREVIEW_BINDING',archive_sha256=H(raw),txd_sha256=H(tx),payload_sha256=H(payload),decoded_rgba_sha256=H(rgba),preview_png_sha256=sel['selected_files_sha256']['native_decoded_256.png'],all_selected_preview_pixels_equal=True,protected_pixels=protected,protected_blocks=4096-len(d['changed_blocks']),changed_blocks=len(d['changed_blocks']),changed_bytes=d['changed_bytes'],opaque=True,selection_sha256=H((R/selection_path).read_bytes()),independent_native_evidence_sha256=H((R/evidence_path).read_bytes()),runtime='NOT_RUN',human_art_approval=False,release_eligible=False)
with (W/'native_preview_binding.json').open('x',encoding='utf8')as f:json.dump(report,f,indent=2);f.write('\n')
print(json.dumps(report,indent=2))
