import runpy,pathlib,struct,json,copy
q=runpy.run_path(str(pathlib.Path(__file__).with_name('verify.py')),run_name='independent_definitions');globals().update({k:q[k] for k in ['R','W','J','H','fh','ck','v','natives','S','B','F','OUT','put']})
r=J('work/integrated_image_independent_verify_008/verification.json');p=J(OUT+'expected_writes.json');c=J('work/integrated_development_image_008/composition_plan.json');p7=J('build/poc_integrated_1010_007/expected_writes.json')
ck(p['writes']==p7['writes'] and p['locked_delta_writes']==p7['locked_delta_writes'],'inherited source-first prefix/locked plans exact007')
expected=[];end=0
for wr in sorted(p['writes'],key=lambda x:x['offset']):
 expected.append([end,wr['offset']]);end=wr['offset']+len(bytes.fromhex(wr['before_hex']))
expected.append([end,p['source_size']]);ck(expected==p['protected_ranges'],'protected interval complete complement')
ck(c['gate']['blocks']==r['changed_BC3_blocks'] and c['gate']['changed_bytes']==r['changed_bytes_vs007'],'composition count claims');ck(c['gate']['selected_native_sha256']=={x['name']:x['native_sha256'] for x in r['selected_textures']},'native hash claims');ck(p['hud11_gate']==c['gate'],'final plan composition gate')
fs,_=v.filesystem(S);ff,_=v.filesystem(F);og=v.asset(S,fs['global_en.group']);ng=v.asset(F,ff['global_en.group']);oa,oz=v.member(og);a,z=v.member(ng);ot=og[oa:oz];nt=ng[a:z];ons=natives(ot);ns=natives(nt);ck(struct.unpack_from('<I',ng,544)[0]==58,'JAM member count');maps=[]
for stem in ['film_banner','rank_penalty']:
 for row in J('work/'+stem+'_native_plan_001/source_and_noop.json')['english']:
  name=row['name'];s,e=ns[name];os,oe=ons[name];source={'native_txd':os,'payload_txd':os+92,'payload_jam':oa+os+92,'payload_iso':fs['global_en.group']['sector']*2048+oa+os+92};ck(row['source_offsets']==source,'exact original offset mapping '+name)
  cur=row['current'];ck(cur['native_txd_offset']==s and cur['payload_txd_offset']==s+92 and cur['payload_jam_offset']==a+s+92,'current offset mapping '+name);ck(row['ordinal']==list(ons).index(name),'source native ordinal');ck(row['payload_sha256']==H(ot[os+92:oe]),'source payload pin');maps.append(dict(name=name,original=source,final_payload_iso=ff['global_en.group']['sector']*2048+a+s+92))
neg={}
def accept(original,final,writes,allowed):
 ck(len(final)==len(original),'length');v.disjoint([(x['offset'],x['offset']+len(bytes.fromhex(x['before_hex'])),x['writer']) for x in writes]);exp=bytearray(original)
 for x in writes:
  k=x['offset'];b=bytes.fromhex(x['before_hex']);n=bytes.fromhex(x['after_hex']);ck(k in allowed and x['writer']==allowed[k],'protected/wrong/unregistered native');ck(len(b)==len(n)==16 and original[k:k+16]==b,'length/stale');exp[k:k+16]=n
 ck(bytes(exp)==final,'unregistered/missing delta')
def reject(label,fn):
 try:fn()
 except ValueError as e:neg[label]=str(e)
 else:raise ValueError('accepted negative '+label)
# Small fixture exercises the exact single-writer immutable-source contract with one full native block.
o=bytes(range(48));n=o[:16]+b'X'*16+o[32:];wr=[dict(writer='target',offset=16,before_hex=o[16:32].hex(),after_hex=(b'X'*16).hex())];allowed={16:'target'};accept(o,n,wr,allowed)
bad=copy.deepcopy(wr);bad[0]['after_hex']='00'*15;reject('wrong write length',lambda:accept(o,n,bad,allowed))
bad=copy.deepcopy(wr);bad[0]['offset']=0;bad[0]['before_hex']=o[:16].hex();reject('protected range write declaration',lambda:accept(o,n,bad,allowed))
bad=copy.deepcopy(wr);bad[0]['writer']='other';reject('unregistered writer declaration',lambda:accept(o,n,bad,allowed))
reject('unregistered output change',lambda:accept(o,b'!'+n[1:],wr,allowed));reject('missing output change',lambda:accept(o,o,wr,allowed));reject('overlap',lambda:accept(o,n,wr+wr,allowed))
reject('truncated EOF',lambda:accept(o,n[:-1],wr,allowed));reject('appended EOF',lambda:accept(o,n+b'!',wr,allowed))
bad=copy.deepcopy(wr);bad[0]['before_hex']='00'*16;reject('stale immutable source',lambda:accept(o,n,bad,allowed))
rep=dict(status='PASS',inherited_prefix_and_locked_plan_exact007=True,protected_ranges_exact_complement=True,composition_declarations_match_actual_native_bytes=True,original_source_mappings=maps,controlled_write_contract_negatives=neg,parsers_reused_read_only={str(x.relative_to(R)):fh(x) for x in [R/'work/integrated_image_independent_verify_007/verify.py',R/'work/film_banner_independent_verify_002_lights_revision/independent_core.py']})
put('supplemental_crosscheck.json',rep);print('SUPPLEMENTAL_DECLARATIONS_SOURCE_MAPPINGS_CONTROLS_PASS')
