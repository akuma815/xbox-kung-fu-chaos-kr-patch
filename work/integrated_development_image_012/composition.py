"""Bounded image012 preparation. Deliberately has NO ISO writer.
Final product construction must obtain baseline assets via frozen011.prepare(),
not the persisted comparison assets used by this preparation-only smoke test.
"""
import sys,pathlib,json,hashlib,struct,importlib.util
sys.dont_write_bytecode=True
if sys.flags.optimize: raise RuntimeError('Optimization forbidden')
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
jam=load('jam012',R/'work/integrated_development_image_005/jam005.py')
def chunks(b,a,z):
 rows=[]
 while a<z:
  ck(a+12<=z,'chunk header');t,n,v=struct.unpack_from('<III',b,a);ck(a+12+n<=z,'chunk bounds');rows.append((t,a+12,a+12+n));a+=12+n
 ck(a==z,'chunk end');return rows
def natives(b):
 roots=chunks(b,0,len(b));ck(len(roots)==1 and roots[0][0]==22,'TXD root');cs=chunks(b,*roots[0][1:]);ck(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'TXD dict');count=struct.unpack_from('<H',b,cs[0][1])[0];out={}
 for t,a,z in cs[1:]:
  if t!=21:continue
  ns=chunks(b,a,z);ck(ns[0][0]==1,'native struct');s,e=ns[0][1:];ck(e-s>=92,'native header');n=b[s+8:s+40].split(b'\0')[0].decode('ascii');ck(n not in out,'duplicate native');out[n]=(s,e)
 ck(len(out)==count,'native count');return out
def profile(b):return struct.unpack_from('<I',b,4)[0],struct.unpack_from('<I',b,544)[0]
def compose(source,baseline,member,selected):
 """One source-first owner per archive, native inputs never whole candidate JAMs."""
 p=profile(source);old=jam.parse(source,p);base=jam.parse(baseline,p);ck(list(old)==list(base),'archive member order');t=base[member]['data'];ns=natives(t);out=bytearray(t);writes=[]
 ck(set(selected)<=set(ns),'undeclared native')
 for n,nn in selected.items():
  s,e=ns[n];ck(len(nn)==e-s and nn[:92]==t[s:s+92],'native size/header '+n);ck((len(nn)-92)%16==0,'BC3 length')
  for k in range(92,len(nn),16):
   a=t[s+k:s+k+16];b=nn[k:k+16]
   if a!=b:writes.append(dict(writer=n,offset=base[member]['offset']+s+k,before_hex=a.hex(),after_hex=b.hex()))
  out[s:e]=nn
 out=bytes(out);ck(natives(out)==ns,'all native extents')
 nr=[]
 for n,(s,e) in ns.items():
  ck(out[s:e]==selected.get(n,t[s:e]),'native sibling '+n);nr.append(dict(name=n,selected=n in selected,offset=s,size=e-s,sha256=H(out[s:e])))
 repl={n:m['data'] for n,m in base.items() if m['data']!=old[n]['data']};repl[member]=out
 result,pw,pb=jam.pack(source,repl,p);parsed=jam.parse(result,p)
 ck(len(result)==len(baseline),'archive size');ck(result[:p[0]]==baseline[:p[0]],'archive metadata unchanged')
 for n,m in base.items():ck(parsed[n]['offset']==m['offset'] and parsed[n]['size']==m['size'] and parsed[n]['data']==(out if n==member else m['data']),'archive sibling/extent '+n)
 inverse,_,_=jam.pack(result,{n:m['data'] for n,m in old.items()},p);ck(inverse==source,'source archive inverse')
 expected=bytearray(baseline);end=0
 for w in sorted(writes,key=lambda w:w['offset']):
  o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(end<=o and expected[o:o+16]==a,'single writer/preimage');expected[o:o+16]=b;end=o+16
 ck(bytes(expected)==result,'complete delta allowlist')
 return result,dict(profile=p,source_sha256=H(source),baseline_sha256=H(baseline),output_sha256=H(result),native_results=nr,delta_writes=writes,source_writes=pw,source_body=pb,source_inverse=True)
def main():
 # Only preliminary preparation. This cannot emit image012.
 base=(R/'work/integrated_development_image_011/global_en.group').read_bytes();ck(H(base)=='41d994414e26e391a4727900f9ce7f0d54d07b4c66d63b81f09ba7f5ef9326f8','011 archive')
 src=(R/'extracted/disc/global_en.group').read_bytes();ck(H(src)=='eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8','original archive')
 selected={}
 for n,path,h in [('hud_lifeup','lifeup_shared_native_001/hud_lifeup.native','e959718addbce726e04f20f0780949bb8ca9ee5d8b0760bdc9a54690fc0f3034'),('hud_donkey','donkey_feedback_native_001/hud_donkey.native','6d2af546ee56c1bde680d0d72557c5586d3f7cc62b2ab2e83ab997f896f0e291')]:
  b=(R/'work'/path).read_bytes();ck(H(b)==h,'native pin');selected[n]=b
 result,plan=compose(src,base,'global_en.txd',selected)
 negative=[]
 def reject(n,fn):
  try:fn()
  except ValueError:negative.append(n);return
  raise ValueError('negative accepted '+n)
 bad=dict(selected);bad['hud_lifeup']=bad['hud_lifeup'][:-1];reject('truncated_native',lambda:compose(src,base,'global_en.txd',bad))
 bad=dict(selected);b=bytearray(bad['hud_lifeup']);b[82]^=1;bad['hud_lifeup']=bytes(b);reject('height_change',lambda:compose(src,base,'global_en.txd',bad))
 bad=dict(selected);bad['not_selected']=b'';reject('undeclared_native',lambda:compose(src,base,'global_en.txd',bad))
 plan.update(status='PREPARATION_ONLY_NOT_FROZEN_FOR_PRODUCT',ISO_emitted=False,independent_component_gates='PENDING',names9='PENDING',runtime='NOT_RUN',human_artwork_approval=False,negative_tests=negative)
 out=W/'hud_composition_preflight.json'
 with out.open('xb') as f:f.write((json.dumps(plan,indent=2)+'\n').encode())
 print(json.dumps(dict(status=plan['status'],group_sha256=H(result),blocks=len(plan['delta_writes']),changed_bytes=sum(sum(a!=b for a,b in zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) for w in plan['delta_writes']),ISO_emitted=False)))
if __name__=='__main__':main()
