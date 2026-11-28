import sys,pathlib,json,hashlib,copy,struct
sys.dont_write_bytecode=True
import verify as v
import numpy as np
from PIL import Image,ImageDraw
R,W,S,B,F=v.R,v.W,v.S,v.B,v.F
ck,H,fh,J,put=v.ck,v.H,v.fh,v.J,v.put

def main():
 auth=json.loads((W/'producer_authorization.json').read_bytes());FINAL=auth['sha256'];freeze=R/auth['freeze_path'];ck(fh(freeze)==auth['freeze_sha256'],'producer freeze')
 before=json.loads((W/'frozen_before.json').read_bytes());before[str(freeze)]=fh(freeze)
 for p,h in before.items():ck(fh(R/p)==h,'pin before final '+p)
 fs,sa=v.q.v.filesystem(S);fb,ba=v.q.v.filesystem(B);ff,fa=v.q.v.filesystem(F);ck(ff==fb and fa==ba,'all filesystem directory/file metadata and allocation identical');ck(fs.keys()==ff.keys(),'original tree membership');ck(F.stat().st_size==B.stat().st_size==3482644480,'exact image size')
 d=json.loads((W/'independent_delta.json').read_bytes());delta=d['writes'];plan=J('build/poc_integrated_1010_011/expected_writes.json');v.disjoint(plan['writes']);v.disjoint(delta)
 expected={};details=[]
 for group in ['global_en.group','dojo_deleted_scene_en.group']:
  raw=v.q.v.asset(F,ff[group]);exp=(W/(group+'.expected')).read_bytes();ck(raw==exp,'persisted group exact reconstruction');expected[group]=raw;(W/(group+'.extracted')).write_bytes(raw)
  member=group.replace('.group','.txd');a,z,_=v.jam(raw)[member];tx=raw[a:z];ns=v.parse(tx)
  for row in [x for x in d['selected'] if x['group']==group]:
   n=row['name'];s,e,*_=ns[n];nat=tx[s:e];ck(H(nat)==row['native_sha256'],'actual native authority');width,height=row['dimensions'];rgba=v.decode(nat[92:],width,height);ck(H(rgba.tobytes())==row['rgba_sha256'],'actual decoded authority');Image.fromarray(rgba).save(W/(n+'_actual_decoded.png'));(W/(n+'.extracted.native')).write_bytes(nat);details.append(dict(row,absolute_offset=ff[group]['sector']*2048+a+s))
 # Entire source-first virtual graph: original prefix + adopted append resources, then isolated012 blocks.
 append=[]
 for a in plan['appends']:
  path,h=plan['selected_inputs'][a['writer']];raw=(R/path).read_bytes();ck(H(raw)==h==a['sha256'],'frozen append authority');append.append((a['offset'],raw))
 hashes={k:hashlib.sha256() for k in ['original','baseline','final','virtual_original_source_result','inverse011']};diff=0;source_diff=0;pos=0
 with S.open('rb') as sf,B.open('rb') as bf,F.open('rb') as f:
  while pos<B.stat().st_size:
   n=min(8388608,B.stat().st_size-pos);sr=sf.read(n);hashes['original'].update(sr);base=bytearray(v.apply(sr,pos,plan['writes']))
   if len(base)<n:
    at=pos+len(base)
    for off,raw in append:
     l=max(off,at);r=min(off+len(raw),pos+n)
     if l<r:ck(l==pos+len(base),'append continuity');base.extend(raw[l-off:r-off])
   base=bytes(base);ck(len(base)==n,'virtual image chunk length');br=bf.read(n);fr=f.read(n);ck(base==br,'cumulative immutable-source graph exact011');virt=v.apply(base,pos,delta);ck(virt==fr,'full source-first image012 complement');inv=v.apply(fr,pos,delta,True);ck(inv==br,'complete inverse011')
   for key,raw in [('baseline',br),('final',fr),('virtual_original_source_result',virt),('inverse011',inv)]:hashes[key].update(raw)
   diff+=int(np.count_nonzero(np.frombuffer(br,dtype=np.uint8)!=np.frombuffer(fr,dtype=np.uint8)))
   if sr:source_diff+=int(np.count_nonzero(np.frombuffer(sr,dtype=np.uint8)!=np.frombuffer(fr[:len(sr)],dtype=np.uint8)))
   pos+=n
  ck(not sf.read(1) and not bf.read(1) and not f.read(1),'all exact EOF')
 hh={k:h.hexdigest() for k,h in hashes.items()};ck(hh['original']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','source hash');ck(hh['baseline']==hh['inverse011']==v.BASE,'011 and inverse hash');ck(hh['final']==hh['virtual_original_source_result']==FINAL,'final hash')
 print('WHOLE_SOURCE_GRAPH_COMPLEMENT_INVERSE_PASS',flush=True)
 files=[]
 for key,entry in sorted(fs.items()):
  if entry['attr']&16:continue
  hs=[]
  for path,en in [(S,entry),(B,fb[key]),(F,ff[key])]:
   h=hashlib.sha256();remain=en['size']
   with path.open('rb') as f:
    f.seek(en['sector']*2048)
    while remain:
     raw=f.read(min(remain,8388608));ck(raw,'file EOF');remain-=len(raw);h.update(raw)
   hs.append(h.hexdigest())
  files.append(dict(path=key,original=hs[0],baseline=hs[1],final=hs[2]))
 changed=[x['path'] for x in files if x['final']!=x['baseline']];origchanged=[x['path'] for x in files if x['final']!=x['original']];ck(changed==sorted(expected),'only two changed files')
 prior=J('work/integrated_image_independent_verify_011/verification.json');ck(set(origchanged)==set(prior['changed_files_vs_original'])|{'dojo_deleted_scene_en.group'},'cumulative changed set')
 ck(next(x['final'] for x in files if x['path']=='default.xbe')=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce','exact code and digests and no atlas/split-code change')
 negatives={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,TypeError,struct.error) as e:negatives[label]=str(e);return
  raise ValueError('negative accepted '+label)
 def flip(b,p):c=bytearray(b);c[p]^=1;return bytes(c)
 def check_group(g,cand,ws=None,base=None):
  old=v.q.v.asset(B,fb[g]) if base is None else base;writes=[dict(w,offset=w['offset']-fb[g]['sector']*2048) for w in delta if fb[g]['sector']*2048<=w['offset']<fb[g]['sector']*2048+fb[g]['size']] if ws is None else ws
  v.disjoint(writes);ck(len(cand)==len(old),'length');ck(v.apply(old,0,writes)==cand,'complete group expected bytes')
 for g,raw in expected.items():
  check_group(g,raw);old=v.q.v.asset(B,fb[g]);off=fb[g]['sector']*2048;ws=[dict(w,offset=w['offset']-off) for w in delta if off<=w['offset']<off+len(raw)]
  reject(g+' missing writer',lambda:check_group(g,raw,ws[1:]));reject(g+' overlap',lambda:check_group(g,raw,ws+[ws[0]]));reject(g+' old artifact',lambda:check_group(g,old));reject(g+' stale source',lambda:check_group(g,raw,base=flip(old,0)));reject(g+' short',lambda:check_group(g,raw[:-1]));reject(g+' long',lambda:check_group(g,raw+b'x'))
  a,z,_=v.jam(raw)[g.replace('.group','.txd')];ns=v.parse(raw[a:z]);owned={w['offset'] for w in ws}
  for n,(s,e,*_) in ns.items():
   reject(g+' '+n+' header',lambda p=a+s:check_group(g,flip(raw,p)))
   pos=next((p for p in range(a+s+92,a+e,16) if p not in owned),None)
   if pos is not None:reject(g+' '+n+' protected/sibling',lambda p=pos:check_group(g,flip(raw,p)))
  for label,p in [('archive metadata',556),('TXD header',a),('padding',len(raw)-1)]:reject(g+' '+label,lambda p=p:check_group(g,flip(raw,p)))
 for label,pos in [('volume signature',65536),('filesystem entry',ff['global_en.group']['entry']),('source padding',40000),('EOF padding',F.stat().st_size-32),('fallback PNG tail',ff['loadfail/load_error_en.png']['sector']*2048+1249),('XBE code',ff['default.xbe']['sector']*2048+4096)]:
  with B.open('rb') as b,F.open('rb') as f:b.seek(pos);f.seek(pos);br=b.read(32);fr=f.read(32)
  ck(v.apply(br,pos,delta)==fr,'good protected segment');reject(label,lambda br=br,fr=fr,pos=pos:ck(v.apply(br,pos,delta)==flip(fr,0),'protected segment corruption'))
 for n in [-1,1]:reject('EOF size '+str(n),lambda n=n:ck(F.stat().st_size+n==B.stat().st_size,'exact EOF'))
 after={p:fh(R/p) for p in before};ck(after==before,'all before/after source pins unchanged');put('frozen_after.json',after)
 result=dict(status='PASS_STATIC_DEVELOPMENT_ONLY',runtime='NOT_RUN',human_art_approval=False,distribution_ready=False,hashes=hh,bytes=pos if False else F.stat().st_size,files=len(files),directories=sum(bool(x['attr']&16) for x in ff.values()),changed_files_vs011=changed,changed_files_vs_original=origchanged,unchanged_files_vs_original=len(files)-len(origchanged),changed_blocks=len(delta),changed_bytes=diff,original_prefix_changed_bytes=source_diff,original_prefix_expected_writes=len(plan['writes']),source_graph='original prefix replay and original-header/member archive reconstruction with frozen adopted changed resources',whole_source_complement_and_inverse=True,all_filesystem_entries_exact011=True,selected=details,negative_controls=negatives,input_pins_unchanged=len(after),files_detail=files,limits=['Runtime NOT_RUN; human art approval false; non-distributable development only.','DONKEY adaptation remains provisional.','Future dojo runtime must establish source/cache identity, not assume fresh assets.','Prior component typography/semantic evidence transfers through exact native/pixel identity; no optimizer rerun.','Original immutable source and adopted frozen resources are replayed; no producer function used.'])
 put('verification.json',result);print('PASS_STATIC_DEVELOPMENT_ONLY',len(files),len(origchanged),len(negatives),flush=True)
if __name__=='__main__':main()
