from probe import *
H=lambda b:hashlib.sha256(b).hexdigest()
p=O/'cache_evidence.json';ev=json.loads(p.read_text('utf8'));pin=json.loads((R/'work/movie_grade_native_plan_001/current008_and_consumer.json').read_text('utf8'))['current_ISO'];iso=R/pin['path']
def selected_iso():
 out={}
 with iso.open('rb') as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS volume')
  sector,size=struct.unpack_from('<II',v,20);ck(0<size<=1024*1024,'root bound');f.seek(sector*2048);b=f.read(size);seen=set();names=set()
  def node(p):
   ck(p not in seen and p+14<=len(b),'directory cycle/bounds');seen.add(p);left,right,start,n,attr,nl=struct.unpack_from('<HHIIBB',b,p);ck(nl and p+14+nl<=len(b),'name extent');name=b[p+14:p+14+nl].decode('ascii').lower();ck(name not in names,'duplicate name');names.add(name)
   if name in ('global_en.group','loader_en.group'):
    ck(not(attr&16) and start*2048+n<=iso.stat().st_size,'file extent');f.seek(start*2048);data=f.read(n);ck(len(data)==n,'short read');out[name]=(data,dict(sector=start,size=n,sha256=H(data),directory_entry_offset=sector*2048+p))
   if left:node(left*4)
   if right:node(right*4)
  node(0)
 ck(len(out)==2,'both named entries found');return out
actual=selected_iso();ck(actual['global_en.group'][1]['sha256']==pin['group_sha256'],'pinned008 group identity')
for part in ev['partitions']:
 chains=[part['root_chain']]+[e['chain']for e in part['files'].values()];allc=[c for ch in chains for c in ch];ck(len(set(allc))==len(allc),'selected/root chains overlap');part['selected_chains_disjoint_from_root_and_each_other']=True
 for name,e in part['files'].items():
  if name not in actual:continue
  a,info=actual[name];e['actual008']=info;e['matches_actual008']=e['sha256']==info['sha256'];orig=(R/'extracted/disc'/name).read_bytes();ck(H(orig)==e['sha256'],'original cache equality anchor')
  if name=='global_en.group':
   def members(b):
    ck(b[:4]==b'JAM1','JAM magic');start,size=struct.unpack_from('<II',b,4);ck(start+size==len(b),'JAM extent');n=struct.unpack_from('<I',b,544)[0];out={};end=556+n*28;ck(end<=start,'table extent')
    for k in range(n):
     p=556+k*28;v=struct.unpack_from('<7I',b,p);ns=p+v[1];ck(end<=ns<start,'name bound');ne=b.find(b'\0',ns,start);ck(ne>=0,'name NUL');name=b[ns:ne].decode('ascii');off=v[2]*2048;sz=v[3];ck(start<=off<=off+sz<=len(b),'member bounds')
     if name in ('strings.inf','global_en.txd'):out[name]=dict(index=k,offset=off,size=sz,type=struct.unpack_from('<h',b,p+20)[0],sha256=H(b[off:off+sz]))
    ck(len(out)==2,'selected members');return out
   e['cached_original_members']=members(orig);e['actual008_members']=members(a)
ev['actual008_iso']=dict(path=pin['path'],inherited_iso_sha256=pin['sha256_inherited_independent'],whole_iso_rehashed=False,named_root_entries_independently_resolved=True)
(O/'comparison.json').write_text(json.dumps(ev,indent=2),'utf8')
print(json.dumps({n:{k:v for k,v in e.items() if k not in ('chain','entry_hex')}for part in ev['partitions'] for n,e in part['files'].items()},indent=2))
