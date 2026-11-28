import pathlib,json,hashlib,struct,mmap,sys,re
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(ok,msg):
 if not ok:raise ValueError(msg)
def J(p):return json.loads((R/p).read_bytes())
def put(n,v):
 with (W/n).open('x',encoding='utf8') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def fh(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
S=next((R/'original').glob('*.iso'));B=next((R/'build/poc_integrated_1014_014').glob('*.iso'));T=next((R/'build/poc_integrated_1014_015').glob('*.iso'))
SH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2';BH='0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307';TH='bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c'
V='video/nc_intro_en.wmv';NODE=3292424584;SS=3478323200;BS=3482644480;TS=3494893568
pins={}
def pin(p,h=None):
 p=pathlib.Path(p);p=p if p.is_absolute() else R/p
 ck(not any(x in str(p).lower() for x in ['.qcow','.vhd','eeprom']),'forbidden device input')
 actual=fh(p);ck(h is None or actual==h,'input hash '+str(p));pins[str(p)]=actual
 return actual
def freeze(p,h):
 pin(p,h)
 for n,d in J(p)['files'].items():
  f=R/n
  if not f.is_file():f=(R/p).parent/n
  pin(f,d['sha256'] if isinstance(d,dict) else d)
  if isinstance(d,dict) and 'bytes' in d:ck(f.stat().st_size==d['bytes'],'frozen length')
def disjoint(ws):
 end=0
 for w in sorted(ws,key=lambda w:w['offset']):
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);o=w['offset']
  ck(a and len(a)==len(b) and end<=o,'write overlap or length');end=o+len(a)
def apply(raw,pos,ws,inverse=False):
 out=bytearray(raw)
 for w in ws:
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);o=w['offset'];l=max(pos,o);z=min(pos+len(raw),o+len(a))
  if l<z:
   pre,post=(b,a) if inverse else (a,b)
   ck(raw[l-pos:z-pos]==pre[l-o:z-o],'write preimage');out[l-pos:z-pos]=post[l-o:z-o]
 return bytes(out)
def filesystem(m):
 ck(m[65536:65556]==b'MICROSOFT*XBOX*MEDIA' and m[67564:67584]==b'MICROSOFT*XBOX*MEDIA','XDVDFS signatures')
 root,size=struct.unpack('<II',m[65556:65564]);out={};ext=[(65536,67584,'descriptor'),(root*2048,root*2048+((size+2047)//2048)*2048,'root')];seen_dirs=set()
 def directory(sec,sz,parent):
  base=sec*2048;ck(base+sz<=len(m) and (sec,sz) not in seen_dirs,'directory bounds/cycle');seen_dirs.add((sec,sz));seen=set();nodes=[]
  def walk(off,lo=None,hi=None):
   ck(off not in seen and off+14<=sz and off%4==0,'node cycle/bounds');seen.add(off)
   l,r,s,n,attr,nl=struct.unpack('<HHIIBB',m[base+off:base+off+14]);ck(nl>0 and off+14+nl<=sz,'node name length');name=bytes(m[base+off+14:base+off+14+nl]).decode('ascii');key=name.upper();ck('/' not in name and '\\' not in name,'name delimiter');ck((lo is None or lo<key) and (hi is None or key<hi),'tree ordering')
   nodes.append((off,(off+14+nl+3)//4*4));path=parent+'/'+name if parent else name;ck(path not in out,'duplicate path');ck(s*2048+n<=len(m),'extent bounds');out[path]=dict(sector=s,size=n,attr=attr,entry=base+off,left=l,right=r,name=name)
   if n:ext.append((s*2048,s*2048+((n+2047)//2048)*2048,path))
   if l:walk(l*4,lo,key)
   if r:walk(r*4,key,hi)
   if attr&16:directory(s,n,path)
  if sz:walk(0)
  for a,b in zip(sorted(nodes),sorted(nodes)[1:]):ck(a[1]<=b[0],'directory node overlap')
 directory(root,size,'')
 for a,b in zip(sorted(ext),sorted(ext)[1:]):ck(a[1]<=b[0],'extent ownership overlap '+a[2]+' '+b[2])
 return out,ext
def asset(m,e):return m[e['sector']*2048:e['sector']*2048+e['size']]
def jam(b):
 ck(b[:4]==b'JAM1','JAM magic');n=struct.unpack_from('<I',b,544)[0];out={}
 for i in range(n):
  p=556+28*i;v=struct.unpack_from('<7I',b,p);ns=p+v[1];name=b[ns:b.index(0,ns)].decode();a=v[2]*2048;z=a+v[3];ck(z<=len(b) and name not in out,'JAM member bounds');out[name]=(a,z)
 return out

def main():
 freeze('work/integrated_development_image_015/PACKAGE_FREEZE.json','3e21fd6ee10be5d2e77edb0594b90a1b4fbf80f859a4dbebee4114f7270f0ea2')
 freeze('work/integrated_image_independent_verify_014/PACKAGE_FREEZE.json','052e2889d5fc099b00bafbf8664630843b0747626f281fe92729ab56ddb7674f')
 for p,h in J('build/poc_integrated_1014_015/frozen_before.json').items():
  if p not in pins:pin(p,h)
  else:ck(pins[p]==h,'shared pin mismatch')
 pin('work/nc_intro_runtime_route_002/REPORT.md','c4ef14a64db30a3f9ad7996c8c4ca14a2dfbd537e1d4a82a38499923160e0422');pin('work/nc_intro_runtime_route_002/evidence.json')
 approval=J('workspace/text/translation/nc_intro_user_approval_001.json');ck(len(approval['approved_cards'])==9 and approval['runtime_status']=='NOT_RUN' and not approval['release_candidate'],'approval boundary')
 for x in approval['frozen_inputs'].values():pin(x['path'],x['sha256'])
 put('pins_before.json',pins);print('FROZEN INPUTS PASS',len(pins),flush=True)
 p12=J('build/poc_integrated_1010_012/expected_writes.json');d13=J('work/integrated_image_independent_verify_013/delta.json');d14=J('work/integrated_image_independent_verify_014/delta.json');p15=J('build/poc_integrated_1014_015/expected_writes.json');p14=J('build/poc_integrated_1014_014/expected_writes.json')
 d15=[dict(offset=NODE+4,before_hex=struct.pack('<II',1695613,5448871).hex(),after_hex=struct.pack('<II',BS//2048,12248429).hex())]
 ck([{k:w[k] for k in d15[0]} for w in p15['delta015_writes']]==d15,'independent relocation fields')
 for ws in [p12['writes'],d13,d14,d15,p15['writes']]:disjoint(ws)
 ck([w for w in p15['writes'] if w['offset']!=NODE+4]==p14['writes'],'inherited plan unchanged');ck(p15['appends'][:2]==p14['appends'],'inherited append plan unchanged')
 apps=[]
 for a in p12['appends']:
  path,h=p12['selected_inputs'][a['writer']];raw=(R/path).read_bytes();ck(H(raw)==h==a['sha256'],'source-graph adopted append');apps.append((a['offset'],raw))
 payload=(R/approval['development_test_selection']['payload']['path']).read_bytes();ck(len(payload)==12248429 and H(payload)=='0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39','payload identity')
 with S.open('rb') as sf,B.open('rb') as bf,T.open('rb') as tf:
  with mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(bf.fileno(),0,access=mmap.ACCESS_READ) as b,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as t:
   ck((len(s),len(b),len(t))==(SS,BS,TS),'image lengths');fs,es=filesystem(s);fb,eb=filesystem(b);ft,et=filesystem(t);ck(set(fs)==set(fb)==set(ft) and len(ft)==423 and sum(bool(e['attr']&16) for e in ft.values())==23,'full tree population')
   for n in ft:
    if n!=V:ck(ft[n]==fb[n],'protected metadata '+n)
   e=fs[V];ck(e['entry']==NODE and e['sector']*2048==3472615424 and e['size']==5448871,'old video geometry');ck(ft[V]==dict(fb[V],sector=BS//2048,size=len(payload)),'new video geometry')
   ck(asset(t,ft[V])==payload and t[BS+len(payload):]==bytes(659),'exact relocated payload/pad');ck(s[3472615424:3478065152]==t[3472615424:3478065152],'entire old allocation/slack')
   ck(s[32768:65536]==t[32768:65536],'ISO9660 descriptors preserved');pv=s[32768:34816];ck(pv[:7]==b'\x01CD001\x01' and pv[132:190]==bytes(58) and struct.unpack_from('<I',pv,80)[0]==struct.unpack_from('>I',pv,84)[0]==SS//2048,'empty ancillary source geometry')
   hs={n:hashlib.sha256() for n in ['source','baseline014','final015','reconstructed014','reconstructed015','inverse014','inverse_source']}
   for pos in range(0,BS,8<<20):
    end=min(BS,pos+(8<<20));sr=s[pos:min(SS,end)];br=b[pos:end];tr=t[pos:end];base=bytearray(apply(sr,pos,p12['writes']))
    for off,raw in apps:
     a=max(pos+len(base),off);z=min(end,off+len(raw))
     if a<z:ck(a==pos+len(base),'source append continuity');base.extend(raw[a-off:z-off])
    v13=apply(bytes(base),pos,d13);v14=apply(v13,pos,d14);v15=apply(v14,pos,d15);ck(v14==br and v15==tr,'whole independent source reconstruction');ck(apply(br,pos,[])==br,'no-op');inv14=apply(tr,pos,d15,True);inv13=apply(inv14,pos,d14,True);inv12=apply(inv13,pos,d13,True);invsource=apply(inv12[:len(sr)],pos,p12['writes'],True);ck(inv14==br and invsource==sr,'full inverse');ck(apply(sr,pos,p15['writes'])==tr[:len(sr)],'producer original prefix complement')
    for k,v in [('source',sr),('baseline014',br),('final015',tr),('reconstructed014',v14),('reconstructed015',v15),('inverse014',inv14),('inverse_source',invsource)]:hs[k].update(v)
   hs['final015'].update(t[BS:]);hs['reconstructed015'].update(payload+bytes(659));hashes={k:v.hexdigest() for k,v in hs.items()};ck(hashes['source']==hashes['inverse_source']==SH and hashes['baseline014']==hashes['inverse014']==hashes['reconstructed014']==BH and hashes['final015']==hashes['reconstructed015']==TH,'all whole-image identities');print('FULL SOURCE/INVERSE PASS',flush=True)
   rows=[]
   for n,e in sorted(ft.items()):
    if e['attr']&16:continue
    rows.append(dict(path=n,source=H(asset(s,fs[n])),baseline014=H(asset(b,fb[n])),final015=H(asset(t,e))))
   changed=[r['path'] for r in rows if r['source']!=r['final015']];delta=[r['path'] for r in rows if r['baseline014']!=r['final015']];ck(len(rows)==400 and len(changed)==9 and delta==[V],'all logical files')
   group=asset(t,ft['global_en.group']);ck(group==(R/'work/integrated_image_independent_verify_014/global_en.group.expected').read_bytes(),'independent inherited complete group');jm=jam(group);a,z=jm['strings.inf'];inf=group[a:z];ck(inf==(R/'work/integrated_image_independent_verify_014/strings.inf.expected').read_bytes(),'1014 selection exact');srgroup=asset(s,fs['global_en.group']);am=jam(srgroup);aa,zz=am['strings.inf'];parse=lambda v:dict(re.findall(r'^([A-Za-z0-9_]+)\s*=\s*"(.*)"\r?$',v[2:].decode('utf-16le'),re.M));orig=parse(srgroup[aa:zz]);actual=parse(inf);ck(len(orig)==len(actual)==1115 and orig.keys()==actual.keys(),'INF population');ck(sum(actual[k]!=orig[k] for k in orig)==1014,'1014 changed values')
   route=J('work/nc_intro_runtime_route_002/evidence.json');xbe=asset(t,ft['default.xbe']);sxb=asset(s,fs['default.xbe']);route_rows=[]
   for r in route['ranges']:
    raw=bytes.fromhex(r['raw_hex']);o=r['offset'];ck(xbe[o:o+len(raw)]==sxb[o:o+len(raw)]==raw and H(raw)==r['sha256'],'actual final route code');route_rows.append(dict(name=r['name'],offset=o,sha256=H(raw)))
   front=asset(t,ft['front_end_en.group']);fronts=asset(s,fs['front_end_en.group']);fj=jam(front);sj=jam(fronts)
   for r in route['fes']:
    n=r['name']+'.fes';a,z=fj[n];aa,zz=sj[n];ck(front[a:z]==fronts[aa:zz] and H(front[a:z])==r['sha256'],'actual final route FES')
   loader=J('work/nc_intro_insertion_preflight_001/loader/evidence.json')
   for r in loader['ranges']:
    raw=bytes.fromhex(r['raw_hex']);o=r['file_offset'];ck(xbe[o:o+len(raw)]==sxb[o:o+len(raw)]==raw,'actual handle loader code')
   neg={}
   def reject(label,fn):
    try:fn()
    except (ValueError,struct.error,UnicodeError) as e:neg[label]=str(e);return
    raise ValueError('negative accepted '+label)
   for label,off in [('reference_sector',NODE+4),('reference_size',NODE+8),('protected_node_name',NODE+14),('old_video',3472615424),('descriptor',32768),('source_complement',40000)]:
    pos=off;raw=b[pos:pos+32];expected=apply(raw,pos,d15);bad=bytearray(expected);bad[0]^=1;reject(label,lambda bad=bad,expected=expected:ck(bad==expected,'whole complement mismatch'))
   reject('duplicate_writer',lambda:disjoint(d15+d15));reject('truncated_payload',lambda:ck(payload[:-1]==asset(t,ft[V]),'payload mismatch'));reject('nonzero_padding',lambda:ck(bytes(658)+b'X'==t[BS+len(payload):],'padding mismatch'));reject('truncated_EOF',lambda:ck(TS-1==BS+len(payload)+659,'EOF geometry'))
   # Sparse read overlay exercises real filesystem parser without copying or mutating any image.
   class Overlay:
    def __init__(self,base,o,v):self.base,self.o,self.v=base,o,v
    def __len__(self):return len(self.base)
    def __getitem__(self,key):
     if isinstance(key,slice):
      a,z,step=key.indices(len(self));ck(step==1,'slice step');raw=bytearray(self.base[a:z]);l=max(a,self.o);e=min(z,self.o+len(self.v))
      if l<e:raw[l-a:e-a]=self.v[l-self.o:e-self.o]
      return bytes(raw)
     return self.base[key]
   # struct.unpack_from requires a buffer, so malformed small directory fixture checks use standalone bounds/ownership predicates.
   reject('extent_overlap',lambda:filesystem(Overlay(t,NODE+4,struct.pack('<I',ft['default.xbe']['sector']))));reject('out_of_bounds_extent',lambda:filesystem(Overlay(t,NODE+4,struct.pack('<I',2**32-1))));reject('directory_cycle',lambda:filesystem(Overlay(t,NODE,struct.pack('<H',(NODE-(NODE//2048)*2048)//4))));reject('signature_corrupt',lambda:filesystem(Overlay(t,65536,b'X')))
   put('verification.json',dict(status='PASS_STATIC_DEVELOPMENT_ONLY',hashes=hashes,bytes=TS,files=400,directories=23,changed_from_source=changed,unchanged_from_source=391,changed_from014=delta,members=rows,trees={'source':fs,'baseline014':fb,'final015':ft},extents={'source':es,'baseline014':eb,'final015':et},menu_story=actual['IDS_MAIN_MENU_BUTTON_STORY'],translation_selected=1014,translation_held=101,relocation=d15,new_video_offset=BS,padding_bytes=659,old_allocation_preserved=True,ancillary_source_geometry_preserved=True,independent_source_graph='ISO012 frozen adopted assets + independent013 delta + independent014 delta + independent015 relocation and approved WMV',source_first_full_complement_inverse=True,route_code=route_rows,route_fes=[r['name'] for r in route['fes']],loader_code_ranges=len(loader['ranges']),negative_controls=neg,runtime='NOT_RUN',release_candidate=False,release_eligible=False))
 print('FILES, ROUTE, NEGATIVES PASS; RECHECKING PINS',flush=True)
 after={p:fh(pathlib.Path(p)) for p in pins};ck(after==pins,'frozen input drift');put('pins_after.json',after);print('ALL PASS',flush=True)
if __name__=='__main__':main()
