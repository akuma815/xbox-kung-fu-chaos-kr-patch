import sys,json,pathlib,hashlib,copy
sys.dont_write_bytecode=True
import verify as v
R,W=v.R,v.W
D=json.loads((W/'independent_delta.json').read_bytes())['writes'];P=v.J('build/poc_integrated_1010_012/expected_writes.json')
v.ck(P['delta012_writes']==D,'producer independently derived delta exact')
neg={}
def validate(ds):
 v.disjoint(ds);v.ck(ds==D,'exact independently derived ownership/source/target')
def reject(label,fn):
 try:fn()
 except (ValueError,KeyError,TypeError) as e:neg[label]=str(e);return
 raise ValueError('accepted '+label)
for field,value in [('writer','unregistered'),('before_hex','ff'*16),('after_hex','ff'*16),('offset',D[0]['offset']+1)]:
 bad=copy.deepcopy(D);bad[0][field]=value;reject('wrong '+field,lambda bad=bad:validate(bad))
reject('missing selected block',lambda:validate(D[1:]));reject('overlap writer',lambda:validate(D+[D[0]]))
for group in ['global_en.group','dojo_deleted_scene_en.group']:
 raw=(W/(group+'.extracted')).read_bytes();members=v.jam(raw);m=group.replace('.group','.txd');a,z,_=members[m];ns=v.parse(raw[a:z])
 for n in [r['name'] for r in json.loads((W/'independent_delta.json').read_bytes())['selected'] if r['group']==group]:
  s,e,*_=ns[n];p=next(w['offset'] for w in D if w['writer']==n);v.ck(p>=0,'owned block')
  bad=bytearray(raw[a+s:a+e]);bad[92]^=1
  reject(n+' changed body',lambda bad=bad,n=n: v.ck(v.H(bad)==next(r['native_sha256'] for r in json.loads((W/'independent_delta.json').read_bytes())['selected'] if r['name']==n),'selected body drift'))
prior=json.loads((W/'producer_pins_before.json').read_bytes());after={p:v.fh(R/p) for p in prior};v.ck(prior==after,'producer frozen files unchanged');v.put('producer_pins_after.json',after)
v.put('supplement.json',dict(producer_delta_matches_independent=True,producer_frozen_files_verified=len(after),additional_negative_controls=neg,actual_art_sheet='actual_art_review.png',visual_review='Actual persisted ISO012 decoded native-sized sprites inspected on dark/gray/light backgrounds. Korean selected labels present without obvious clipping in these CPU static specimens. Not gameplay, human approval or semantic final approval.',runtime='NOT_RUN',human_art_approval=False))
print('SUPPLEMENT_PASS',len(neg))
