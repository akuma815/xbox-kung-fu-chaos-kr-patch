import verify as v
import json
from PIL import Image
R=v.R;W=v.W
plan=v.js('build/poc_integrated_1010_007/expected_writes.json');manifest=v.js('build/poc_integrated_1010_007/manifest.json');res=v.js('work/integrated_image_independent_verify_007/verification.json')
for key,name in [('verification_sha256','verification.json'),('expected_writes_sha256','expected_writes.json'),('frozen_pins_sha256','frozen_pins.json'),('fault_tests_sha256','fault_tests.json')]:v.ck(v.filehash(R/'build/poc_integrated_1010_007'/name)==manifest[key],key)
v.ck(manifest['sha256']==res['hashes']['final'] and manifest['bytes']==res['final_bytes'],'manifest artifact')
fs,_=v.filesystem(v.F);fb,_=v.filesystem(v.B);off=fs['global_en.group']['sector']*2048;new=v.asset(v.F,fs['global_en.group']);old=v.asset(v.B,fb['global_en.group']);p,q,blocks=v.delta(old,new)
writes=plan['locked_delta_writes'];v.ck(len(writes)==156,'locked write count');seen=set();expected=bytearray(old)
for w in writes:
 k=w['offset']-off;before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);v.ck((k-p)%16==0 and (k-p)//16 in v.EDIT and k not in seen,'locked writer range');seen.add(k);v.ck(len(before)==len(after)==16 and old[k:k+16]==before,'locked immutable source');expected[k:k+16]=after
v.exact(bytes(expected),new);v.ck(plan['locked_payload_absolute']==off+p,'derived offset')
ws=sorted(plan['writes'],key=lambda x:x['offset']);v.disjoint([(w['offset'],w['offset']+len(bytes.fromhex(w['before_hex'])),w['writer']) for w in ws]);idx=0;pos=0;changed=0
with v.S.open('rb')as s,v.F.open('rb')as f:
 while sr:=s.read(8388608):
  exp=bytearray(sr)
  while idx<len(ws) and ws[idx]['offset']<pos+len(sr):
   w=ws[idx];a=w['offset']-pos;b=bytes.fromhex(w['before_hex']);n=bytes.fromhex(w['after_hex']);v.ck(a>=0 and a+len(b)<=len(sr) and len(b)==len(n),'prefix write boundary');v.exact(sr[a:a+len(b)],b);exp[a:a+len(n)]=n;idx+=1
  fr=f.read(len(sr));v.exact(fr,bytes(exp));changed+=sum(x!=y for x,y in zip(sr,fr)) if sr!=fr else 0;pos+=len(sr)
 v.ck(idx==len(ws) and pos==plan['source_size'],'prefix completeness')
 for app in plan['appends']:
  v.ck(app['offset']==pos,'append continuity');raw=f.read(app['size']);v.ck(len(raw)==app['size'] and v.H(raw)==app['sha256'],'append derivation hash');pos+=len(raw)
 v.ck(pos==plan['output_size'] and not f.read(1),'exact output EOF')
rgba=v.decode_bc3(new[p:q],128,32);art=Image.open(R/'work/locked_label_font_001/fe_locked_ko.png').convert('RGBA');ab=art.tobytes()
v.exact(rgba[3::4],ab[3::4])
for i in range(0,len(rgba),4):
 if ab[i+3]:v.exact(rgba[i:i+3],ab[i:i+3])
rep=dict(status='PASS',manifest_hash_links=True,original_prefix_exact_planned_writes=True,original_prefix_changed_bytes=changed,original_prefix_writers=len(ws),append_bytes=plan['output_size']-plan['source_size'],append_count=len(plan['appends']),locked_plan_matches_independently_parsed_delta=True,locked_writers=len(writes),source_art_alpha_and_visible_rgb_exact=True,metadata_sha256={n:v.filehash(R/'build/poc_integrated_1010_007'/n)for n in ['manifest.json','expected_writes.json','verification.json','frozen_pins.json','fault_tests.json']})
v.put('write_plan_crosscheck.json',rep);print(json.dumps(rep))
