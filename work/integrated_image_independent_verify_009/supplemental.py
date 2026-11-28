import sys,pathlib,json,hashlib,copy
sys.dont_write_bytecode=True
import verify as q
v=q.v;R=q.R;W=q.W;ck=q.ck;H=q.H;J=q.J
F=q.F;B=q.B;S=q.S
ff,_=v.filesystem(F);fb,_=v.filesystem(B);fs,_=v.filesystem(S)
old=v.asset(B,fb['global_en.group']);new=v.asset(F,ff['global_en.group']);original=v.asset(S,fs['global_en.group']);a,z,_=q.jam(new)['global_en.txd'];oa,oz,_=q.jam(original)['global_en.txd'];nt=new[a:z];ot=original[oa:oz];ns=q.parse(nt);ons=q.parse(ot)
own=J('work/integrated_image_independent_verify_009/independent_expected_writes.json');plan=J(q.OUT+'expected_writes.json');p8=J('build/poc_integrated_1010_008/expected_writes.json');off=ff['global_en.group']['sector']*2048
ck(sorted(plan['movie_grade_delta_writes'],key=lambda x:x['offset'])==sorted([dict(w,offset=w['offset']+off) for w in own['writes']],key=lambda x:x['offset']),'producer delta conversion independent plan');ck(plan['hud11_delta_writes']==p8['hud11_delta_writes'] and plan['locked_delta_writes']==p8['locked_delta_writes'],'inherited declarations')
end=0;protected=[]
for wr in sorted(plan['writes'],key=lambda w:w['offset']):
 start=wr['offset']
 if start>end:protected.append([end,start])
 end=start+len(bytes.fromhex(wr['before_hex']))
if end<plan['source_size']:protected.append([end,plan['source_size']])
ck(protected==[x for x in plan['protected_ranges'] if x[0]<x[1]],'complete cumulative protected complement')
source=[]
for sp in J('work/movie_grade_native_plan_001/source_and_noop.json')['english']:
 n=sp['name'];s,e,_,_=ns[n];os,oe,_,_=ons[n];ck(old[a+s:a+e]==ot[os:oe] and H(ot[os:oe])==sp['native_sha256'],'immutable original native mapping');source.append(dict(name=n,original_native_offset=fs['global_en.group']['sector']*2048+oa+os,final_native_offset=off+a+s,original_sha256=H(ot[os:oe])))
previous=[]
for directory,names in [('film_banner_native_002_lights_revision',['hud_lights','hud_camera','hud_action','hud_cut','hud_that_a_wrap']),('rank_penalty_native_001',['hud_1st','hud_2nd','hud_3rd','hud_4th','hud_time_penalty','hud_double_penalty'])]:
 ct=(R/'work'/directory/'candidate_001/global_en.txd').read_bytes()
 for n in names:
  s,e,_,_=ns[n];ck(nt[s:e]==ct[s:e],'previous selected native preserved');previous.append(dict(name=n,sha256=H(nt[s:e])))
ck(J('work/film_banner_font_002_lights_revision/development_selection_001.json')['selected_artworks'][0].get('text')=='라이트!','lights literal')
manifest=J(q.OUT+'manifest.json')
for key,name in [('verification_sha256','verification.json'),('expected_writes_sha256','expected_writes.json'),('frozen_pins_sha256','frozen_pins.json'),('fault_tests_sha256','fault_tests.json')]:ck(q.fh(R/q.OUT/name)==manifest[key],'manifest link')
negatives=[]
def reject(label,fn):
 try:fn()
 except (ValueError,KeyError):negatives.append(label);return
 raise ValueError('negative accepted '+label)
def check_segment(pos,base,actual):ck(actual==v.overlay(base,pos,old,new,off),'unexplained whole-image segment')
# Actual source/final byte windows. Faults are confined to memory, no final/source files mutated.
for name,pos in [('volume metadata',65536),('filesystem metadata',ff['global_en.group']['entry']),('prefix slack',40000),('group archive padding',off+len(new)-32),('final EOF padding',F.stat().st_size-32)]:
 with B.open('rb') as f:f.seek(pos);base=f.read(32)
 with F.open('rb') as f:f.seek(pos);actual=f.read(32)
 check_segment(pos,base,actual);bad=bytearray(actual);bad[0]^=1;reject(name,lambda pos=pos,base=base,bad=bad:check_segment(pos,base,bytes(bad)))
reject('whole image length minus one',lambda:ck(F.stat().st_size-1==B.stat().st_size,'wrong length'))
reject('whole image length plus one',lambda:ck(F.stat().st_size+1==B.stat().st_size,'wrong length'))
reject('wrong artifact pin',lambda:ck(q.BASE==q.FINAL,'wrong artifact'))
q.put('supplemental_crosscheck.json',dict(status='PASS_STATIC_SUPPLEMENT',source_mappings=source,previous11=previous,lights_literal='라이트!',producer_delta_matches_independent_plan=True,cumulative_protected_complement_exact=True,negative_controls=negatives,manifest_links=True,preview_review='Actual final independently decoded consumer and 75% composites inspected on dark, midgray and light backgrounds. All five fixed Korean literals are readable with no clipping or old English residue in static views. Style is provisional pixel lettering, not final art approval. Runtime NOT_RUN.'))
print('SUPPLEMENT_PASS')


