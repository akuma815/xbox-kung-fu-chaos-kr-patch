import verify as q
import json,hashlib,struct
import numpy as np
R,W,S,B=q.R,q.W,q.S,q.B
ck,H,fh,J,put=q.ck,q.H,q.fh,q.J,q.put

def main():
 auth=json.loads((W/'producer_authorization.json').read_bytes());F=R/auth['path'];ck(fh(R/auth['freeze_path'])==auth['freeze_sha256'],'producer freeze identity');before=J('work/integrated_image_independent_verify_014/pins_before.json');ck(q.pins()==before,'inputs unchanged before')
 d=J('work/integrated_image_independent_verify_014/delta.json');d13=J('work/integrated_image_independent_verify_013/delta.json');plan=J('build/poc_integrated_1010_012/expected_writes.json');q.v.v.disjoint(d);q.v.v.disjoint(d13);q.v.v.disjoint(plan['writes']);apps=[]
 for a in plan['appends']:
  p,h=plan['selected_inputs'][a['writer']];b=(R/p).read_bytes();ck(H(b)==h==a['sha256'],'pinned inherited source graph append');apps.append((a['offset'],b))
 fs,sa=q.fsys(S);fb,ba=q.fsys(B);ff,fa=q.fsys(F);ck(fb==ff and ba==fa,'complete filesystem metadata identity');ck(F.stat().st_size==B.stat().st_size==3482644480,'EOF length');ck(len(ff)==423 and sum(bool(x['attr']&16) for x in ff.values())==23,'400 files 23 directories')
 hs={k:hashlib.sha256() for k in ['source','baseline013','final014','source_first014','inverse013']};pos=0;diff=0;sdiff=0
 with S.open('rb') as sf,B.open('rb') as bf,F.open('rb') as f:
  while pos<F.stat().st_size:
   n=min(8388608,F.stat().st_size-pos);sr=sf.read(n);br=bf.read(n);fr=f.read(n);base=bytearray(q.v.apply(sr,pos,plan['writes']))
   for off,raw in apps:
    l=max(off,pos+len(base));r=min(off+len(raw),pos+n)
    if l<r:ck(l==pos+len(base),'source append continuity');base.extend(raw[l-off:r-off])
   base13=q.v.apply(bytes(base),pos,d13);ck(base13==br,'entire original source graph reconstructs013');virt=q.v.apply(base13,pos,d);ck(virt==fr,'entire original source graph reconstructs014');inv=q.v.apply(fr,pos,d,True);ck(inv==br,'inverse013');ck(q.v.apply(br,pos,[])==br,'noop identity')
   for k,b in [('source',sr),('baseline013',br),('final014',fr),('source_first014',virt),('inverse013',inv)]:hs[k].update(b)
   diff+=int(np.count_nonzero(np.frombuffer(br,dtype=np.uint8)!=np.frombuffer(fr,dtype=np.uint8)))
   if sr:sdiff+=int(np.count_nonzero(np.frombuffer(sr,dtype=np.uint8)!=np.frombuffer(fr[:len(sr)],dtype=np.uint8)))
   pos+=n
  ck(not sf.read(1) and not bf.read(1) and not f.read(1),'all EOF exact')
 hashes={k:h.hexdigest() for k,h in hs.items()};ck(hashes['source']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','source identity');ck(hashes['baseline013']==hashes['inverse013']=='14006435e69fc6d7c171b49171d7665bae2b7feba50e2a302a31cde483518416','baseline identity');ck(hashes['final014']==hashes['source_first014']==auth['sha256'],'frozen final014 identity');print('WHOLE IMAGE PASS',flush=True)
 files=[]
 for name,e in sorted(ff.items()):
  if e['attr']&16:continue
  hh=[]
  for path,en in [(S,fs[name]),(B,fb[name]),(F,e)]:
   h=hashlib.sha256();left=en['size']
   with path.open('rb') as f:
    f.seek(en['sector']*2048)
    while left:b=f.read(min(left,8388608));ck(b,'file EOF');h.update(b);left-=len(b)
   hh.append(h.hexdigest())
  files.append(dict(path=name,source=hh[0],baseline013=hh[1],final014=hh[2]))
 changed=[r['path'] for r in files if r['baseline013']!=r['final014']];ck(changed==['global_en.group'],'only global changed');raw=q.asset(F,ff['global_en.group']);exp=(W/'global_en.group.expected').read_bytes();ck(raw==exp,'actual persisted expected complete group');m=q.jam(raw);a,z,p=m['strings.inf'];inf=raw[a:z];ck(inf==(W/'strings.inf.expected').read_bytes(),'actual INF exact');(W/'strings.inf.actual').write_bytes(inf);(W/'global_en.group.actual').write_bytes(raw)
 # Each reused analysis boundary is actual-current byte-identical; no runtime claim transferred.
 review=J('work/combat_lock_route_review_001/review.json');xbe=q.asset(F,ff['default.xbe']);bounds=[]
 for r in review['decoded_regions']+review['inherited_current_equal']:
  o=r.get('source_file_offset',r.get('file_offset'));b=bytes.fromhex(r['bytes_hex']) if 'bytes_hex' in r else None
  if b is not None:ck(xbe[o:o+len(b)]==b,'current route boundary');bounds.append(dict(name=r.get('name',r.get('id')),offset=o,size=len(b),sha256=H(b)))
 # Entire XBE and all other assets byte identity additionally establish inherited boundary identity.
 neg={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,struct.error) as e:neg[label]=str(e);return
  raise ValueError('NEGATIVE ACCEPTED '+label)
 for label,p in [('signature',65536),('filesystem',ff['global_en.group']['entry']),('source padding',40000),('EOF',F.stat().st_size-32),('fallbackPNG',ff['loadfail/load_error_en.png']['sector']*2048),('XBE',ff['default.xbe']['sector']*2048+4096)]:
  with B.open('rb') as b,F.open('rb') as f:b.seek(p);f.seek(p);br=b.read(32);fr=f.read(32)
  ck(br==fr,'protected unchanged '+label);bad=bytearray(fr);bad[0]^=1;reject(label,lambda br=br,bad=bad:ck(br==bad,'protected corruption'))
 after=q.pins();ck(after==before,'frozen inputs remained unchanged');put('pins_after.json',after)
 put('verification.json',dict(status='PASS_STATIC_DEVELOPMENT_ONLY',path=str(F),bytes=F.stat().st_size,hashes=hashes,changed_bytes_vs013=diff,changed_original_prefix_bytes=sdiff,changed_files_vs013=changed,files=400,directories=23,all_filesystem_metadata_identical=True,complete_source_first_inverse_noop_complement=True,reused_route_boundaries=bounds,negative_controls=neg,files_detail=files,runtime='NOT_RUN',human_final_approval=False,release_ready=False));print('PASS',diff,flush=True)
if __name__=='__main__':main()
