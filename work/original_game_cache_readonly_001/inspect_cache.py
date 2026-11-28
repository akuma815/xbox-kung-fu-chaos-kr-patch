from probe import *
H=lambda b:hashlib.sha256(b).hexdigest()
NAMES={'global_en.group','build.id','language.id','loader_en.group'}
class FATX:
 def __init__(self,q,start):
  self.q=q;self.start=start;self.length=0x2ee00000;h=q.read(start,16);ck(h[:4]==b'FATX','FATX signature');serial,spc,root=struct.unpack_from('<III',h,4);ck(spc==32 and root==1,'bounded FATX profile');self.C=spc*512;self.width=2 if self.length//self.C+1<0xfff0 else 4;self.fatsize=((self.length//self.C+1)*self.width+4095)//4096*4096;self.data=start+4096+self.fatsize;self.maxc=(self.length-4096-self.fatsize)//self.C;self.root=root
  self.meta=dict(offset=start,length=self.length,header_first16_hex=h.hex(),cluster_bytes=self.C,fat_bits=self.width*8,fat_offset=start+4096,fat_size=self.fatsize,data_offset=self.data,max_cluster=self.maxc,root_cluster=root)
 def next(self,c):return int.from_bytes(self.q.read(self.start+4096+c*self.width,self.width),'little')
 def chain(self,c):
  a=[];seen=set()
  while True:
   ck(1<=c<=self.maxc and c not in seen,'cluster chain bounds/cycle');seen.add(c);a.append(c);ck(len(a)<=self.maxc,'chain bound');n=self.next(c)
   if n==(1<<(8*self.width))-1:return a
   ck(1<=n<=self.maxc,'unsupported FAT chain terminator/free/reserved');c=n
 def offset(self,c):return self.data+(c-1)*self.C
 def selected(self):
  chain=self.chain(self.root);ck(len(chain)<=64,'root directory bounded');names=set();found={};active=deleted=0;end=None
  for c in chain:
   b=self.q.read(self.offset(c),self.C)
   for p in range(0,self.C,64):
    e=b[p:p+64];n=e[0]
    if n in (0,255):end=dict(offset=self.offset(c)+p,marker=n);break
    if n==229:deleted+=1;continue
    ck(1<=n<=42,'filename length');name=e[2:2+n].decode('ascii').lower();ck(name not in names,'duplicate root name');names.add(name);active+=1
    if name not in NAMES:continue
    ck(not(e[1]&16),'selected path is directory');first,size=struct.unpack_from('<II',e,44);ck(size<=128*1024*1024,'file size bound')
    if name.endswith('.id'):ck(size<=4096,'ID file bound')
    fc=self.chain(first) if size else [];ck(len(fc)==(size+self.C-1)//self.C,'file chain length exactly covers file');buf=bytearray()
    for j,k in enumerate(fc):buf+=self.q.read(self.offset(k),min(self.C,size-len(buf)))
    found[name]=(bytes(buf),dict(entry_offset=self.offset(c)+p,entry_hex=e.hex(),size=size,first_cluster=first,chain=fc,sha256=H(buf)))
   if end:break
  ck(end is not None,'root end marker not reached')
  self.meta.update(root_chain=chain,active_entry_count=active,deleted_entry_count=deleted,root_end=end,complete_root_enumeration=True,selected_names=sorted(found),other_names_not_retained=True)
  return found
if __name__=='__main__':
 before=identity();ck(before==json.loads((O/'metadata.json').read_text())['before'],'baseline changed');q=QC();out=dict(before=before,qcow=q.header,partitions=[])
 for start in (0x80000,0x2ee80000,0x5dc80000):
  fs=FATX(q,start);found=fs.selected();rec=dict(**fs.meta,files={})
  # Only interpret ID bytes when this root also identifies the requested game group.
  for name,(buf,ev) in found.items():
   if name.endswith('.id') and 'global_en.group' in found:ev['ascii']=buf.decode('ascii');ev['hex']=buf.hex()
   if name.endswith('.group'):
    orig=(R/'extracted/disc'/name).read_bytes();ev['original_sha256']=H(orig);ev['matches_original']=buf==orig
   rec['files'][name]=ev
  out['partitions'].append(rec)
 q.f.close();out['after']=identity();ck(before==out['after'],'disk changed');(O/'cache_evidence.json').write_text(json.dumps(out,indent=2),'utf8')
 print(json.dumps([{**{k:v for k,v in p.items() if k!='files'},'files':{n:{k:v for k,v in e.items() if k not in ('chain','entry_hex')}for n,e in p['files'].items()}}for p in out['partitions']],indent=2))
