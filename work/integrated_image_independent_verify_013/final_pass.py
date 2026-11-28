import sys,json,hashlib,struct
sys.dont_write_bytecode=True
import verify as v
import numpy as np
R,W,S,B=v.R,v.W,v.S,v.B
ck,H,fh,J,put=v.ck,v.H,v.fh,v.J,v.put

def main():
 auth=json.loads((W/'producer_authorization.json').read_bytes());F=R/auth['path'];ck(fh(R/auth['freeze_path'])==auth['freeze_sha256'],'final package freeze');before=json.loads((W/'pins_before.json').read_bytes());ck(v.pins()==before,'component pins before final')
 fs,sa=v.v.q.v.filesystem(S);fb,ba=v.v.q.v.filesystem(B);ff,fa=v.v.q.v.filesystem(F);ck(ff==fb and fa==ba,'all file/directory entries exact012');ck(F.stat().st_size==B.stat().st_size==3482644480,'ISO length');d=json.loads((W/'delta.json').read_bytes());v.v.disjoint(d);plan=J('build/poc_integrated_1010_012/expected_writes.json');v.v.disjoint(plan['writes']);app=[]
 for a in plan['appends']:
  p,h=plan['selected_inputs'][a['writer']];raw=(R/p).read_bytes();ck(H(raw)==h==a['sha256'],'adopted cumulative source inputs');app.append((a['offset'],raw))
 hashes={k:hashlib.sha256() for k in ['source','baseline012','final013','source_first013','inverse012']};pos=0;diff=0;sdiff=0
 with S.open('rb') as sf,B.open('rb') as bf,F.open('rb') as f:
  while pos<F.stat().st_size:
   n=min(8388608,F.stat().st_size-pos);sr=sf.read(n);br=bf.read(n);fr=f.read(n);base=bytearray(v.apply(sr,pos,plan['writes']))
   for off,raw in app:
    l=max(off,pos+len(base));r=min(off+len(raw),pos+n)
    if l<r:ck(l==pos+len(base),'append continuity');base.extend(raw[l-off:r-off])
   ck(bytes(base)==br,'source-first012 complete reconstruction');virt=v.apply(bytes(base),pos,d);ck(virt==fr,'entire source-first013 / complement');inv=v.apply(fr,pos,d,True);ck(inv==br,'entire inverse012');ck(v.apply(br,pos,[])==br,'no-op full identity')
   for key,data in [('source',sr),('baseline012',br),('final013',fr),('source_first013',virt),('inverse012',inv)]:hashes[key].update(data)
   diff+=int(np.count_nonzero(np.frombuffer(br,dtype=np.uint8)!=np.frombuffer(fr,dtype=np.uint8)))
   if sr:sdiff+=int(np.count_nonzero(np.frombuffer(sr,dtype=np.uint8)!=np.frombuffer(fr[:len(sr)],dtype=np.uint8)))
   pos+=n
  ck(not sf.read(1) and not bf.read(1) and not f.read(1),'all EOF')
 hh={k:h.hexdigest() for k,h in hashes.items()};ck(hh['source']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','immutable source identity');ck(hh['baseline012']==hh['inverse012']=='dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4','012 identity');ck(hh['final013']==hh['source_first013']==auth['sha256'],'013 final identity');print('WHOLE IMAGE PASS',flush=True)
 files=[]
 for key,e in sorted(fs.items()):
  if e['attr']&16:continue
  hs=[]
  for path,en in [(S,e),(B,fb[key]),(F,ff[key])]:
   h=hashlib.sha256();remain=en['size']
   with path.open('rb') as f:
    f.seek(en['sector']*2048)
    while remain:
     raw=f.read(min(8388608,remain));ck(raw,'file EOF');h.update(raw);remain-=len(raw)
   hs.append(h.hexdigest())
  files.append(dict(path=key,source=hs[0],baseline012=hs[1],final013=hs[2]))
 changed=[r['path'] for r in files if r['baseline012']!=r['final013']];origchanged=[r['path'] for r in files if r['source']!=r['final013']];ck(changed==['global_en.group','scifi.level','scifi_closing_scene.level'],'exact changed file set');ck(len(files)==400 and sum(bool(e['attr']&16) for e in ff.values())==23,'population');ck(set(origchanged)==set(J('work/integrated_image_independent_verify_012/verification.json')['changed_files_vs_original'])|{'scifi.level','scifi_closing_scene.level'},'all cumulative changed files')
 negatives={};expected={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,TypeError,struct.error) as e:negatives[label]=str(e);return
  raise ValueError('NEGATIVE ACCEPTED '+label)
 def flip(raw,p):x=bytearray(raw);x[p]^=1;return bytes(x)
 for g in changed:
  old=v.v.q.v.asset(B,fb[g]);raw=v.v.q.v.asset(F,ff[g]);exp=(W/(g+'.expected')).read_bytes();ck(raw==exp,'actual persisted independently rebuilt group');(W/(g+'.extracted')).write_bytes(raw);off=fb[g]['sector']*2048;ws=[dict(w,offset=w['offset']-off) for w in d if off<=w['offset']<off+len(raw)]
  def validate(cand,writes=ws,base=old):
   ck(len(cand)==len(old),'container length');ck(H(base)==H(old),'source identity');v.v.disjoint(writes);ck(v.apply(base,0,writes)==cand,'all writer ownership complement')
  validate(raw);reject(g+' missing overlay',lambda:validate(raw,ws[1:]));reject(g+' overlapping ownership',lambda:validate(raw,ws+[ws[0]]));reject(g+' old candidate',lambda:validate(old));reject(g+' short',lambda:validate(raw[:-1]));reject(g+' long',lambda:validate(raw+b'x'));reject(g+' wrong source',lambda:validate(raw,base=flip(old,0)))
  m=v.jam(raw);t='global_en.txd' if g=='global_en.group' else g.replace('.level','.txd');a,z,_=m[t];ns=v.parse(raw[a:z]);positions={0,len(raw)-1,a,544}
  for n,(s,e,wh,en) in ns.items():positions.update([a+s,a+s+80,a+s+88,a+e-1])
  for n,(b,e,h) in m.items():positions.update([b,e-1])
  for p in sorted(positions):reject(g+' header/payload/edge '+str(p),lambda p=p:validate(flip(raw,p)))
  if g=='global_en.group':
   for fam in ['simple','ornate']:
    n='fe_font_'+fam;aa,az,_=m[n+'.abc'];s,e,wh,en=ns[n];nat=raw[a+wh:a+en];ck(nat==(R/'work/lifeup_added_glyph_001/assets'/fam/(n+'.native_texture.bin')).read_bytes(),'final actual native font');ck(raw[aa:az]==(R/'work/lifeup_added_glyph_001/assets'/fam/(n+'.abc')).read_bytes(),'final actual ABC');(W/(n+'.native')).write_bytes(nat);(W/(n+'.abc')).write_bytes(raw[aa:az]);reject(fam+' font cell edge',lambda p=a+wh+116:validate(flip(raw,p)));reject(fam+' ABC last record',lambda p=az-1:validate(flip(raw,p)))
   aa,az,_=m['strings.inf'];(W/'strings.inf').write_bytes(raw[aa:az]);ck(raw[aa:az]==(R/'work/lifeup_term_revision_review_002/strings.inf').read_bytes(),'actual INF complete')
  else:
   n='sci_exit' if g=='scifi.level' else 'scics_exit';s,e,*_=ns[n];nat=raw[a+s:a+e];ck(nat==(R/'work/exit_door_native_001/candidate'/(n+'.native')).read_bytes(),'final actual native EXIT');(W/(n+'.native')).write_bytes(nat);reject(n+' BC3 alpha mask',lambda p=a+s+92:validate(flip(raw,p)))
 for label,p in [('signature',65536),('filesystem',ff['global_en.group']['entry']),('source padding',40000),('EOF',F.stat().st_size-32),('fallbackPNG',ff['loadfail/load_error_en.png']['sector']*2048),('XBE',ff['default.xbe']['sector']*2048+4096)]:
  with B.open('rb') as b,F.open('rb') as f:b.seek(p);f.seek(p);br=b.read(32);fr=f.read(32)
  ck(v.apply(br,p,d)==fr,'protected no-op');reject(label,lambda br=br,fr=fr,p=p:ck(v.apply(br,p,d)==flip(fr,0),'protected corrupted'))
 for n in [-1,1]:reject('EOF length '+str(n),lambda n=n:ck(F.stat().st_size+n==B.stat().st_size,'size'))
 after=v.pins();ck(after==before,'all frozen inputs unchanged');put('pins_after.json',after);put('verification.json',dict(status='PASS_STATIC_DEVELOPMENT_ONLY',runtime='NOT_RUN',human_art_approval=False,release_ready=False,path=str(F),bytes=F.stat().st_size,hashes=hh,files=400,directories=23,changed_files_vs012=changed,changed_files_vs_original=origchanged,changed_bytes_vs012=diff,changed_original_prefix_bytes=sdiff,whole_source_first_inverse_noop_complement=True,all_filesystem_entries_exact012=True,negative_controls=negatives,input_pins=len(after),files_detail=files));print('PASS',diff,len(negatives),flush=True)
if __name__=='__main__':main()
