import sys,json,importlib.util,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1]
sys.path.insert(0,str(O));import pipeline as p

def load(n,q):
 s=importlib.util.spec_from_file_location(n,q);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
b=load('iso011_readonly',R/'work/integrated_development_image_011/build.py');reader=load('fsreader',R/'work/integrated_image_independent_verify_007/verify.py')
source=b.core.SOURCE;iso=b.TARGET
src_hash=b.fh(source);iso_hash=b.fh(iso);assert iso_hash=='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56'
fs,_=reader.filesystem(source);se=fs['global_en.group']
with source.open('rb') as f:f.seek(se['sector']*2048);original=f.read(se['size'])
candidate=(O/'candidate_001/global_en.group').read_bytes();baseline=(R/p.BASE['jam']).read_bytes();om=b.core.jam005.parse(original,(4096,58));cm=b.core.jam005.parse(candidate,(4096,58));assert list(om)==list(cm)
repl={n:cm[n]['data'] for n in om if om[n]['data']!=cm[n]['data']};reb,writes,body=b.core.jam005.pack(original,repl,(4096,58));assert reb==candidate
inverse,_,_=b.core.jam005.pack(candidate,{n:x['data'] for n,x in om.items()},(4096,58));assert inverse==original
for name in ['global_en.txd','global_en.group','write_plan.json']:
 assert (O/'candidate_001'/name).read_bytes()==(O/'repeat_001'/name).read_bytes()
assert (O/'noop_001/global_en.group').read_bytes()==baseline
out=(O/'candidate_001/global_en.txd').read_bytes();s,e=p.natives(out)['hud_donkey'];p.save(O/'hud_donkey.native',out[s:e])
# Persisted extraction from candidate JAM, independently parsed coordinates.
m,ms=p.parse_jam(candidate);extracted=candidate[m['offset']:m['offset']+m['size']];assert extracted==out
p.save(O/'persisted_extracted.txd',extracted);p.save(O/'persisted_extracted.native',extracted[s:e]);assert (O/'persisted_extracted.native').read_bytes()==(O/'hud_donkey.native').read_bytes()
assert b.fh(source)==src_hash and b.fh(iso)==iso_hash
p.js(O/'supplemental_checks.json',{'source_first_original_jam_reconstruction_exact':True,'original_jam_inverse_exact':True,'original_iso_path':str(source),'original_iso_sha256_before_after':src_hash,'current011_iso_sha256_before_after':iso_hash,'cumulative_changed_members':list(repl),'current011_noop_exact':True,'clean_process_repeat_txd_jam_plan_exact':True,'persisted_extraction_exact':True,'native_sha256':p.H(out[s:e]),'current011_native_coordinates':[s,e],'member_coordinates':m,'member_count':len(ms),'baseline_group_sha256':p.H(baseline),'candidate_group_sha256':p.H(candidate),'source_first_registered_writes':writes,'runtime':'NOT_RUN'})
print('SOURCE_FIRST_AND_IMMUTABILITY_PASS',p.H(out[s:e]))
