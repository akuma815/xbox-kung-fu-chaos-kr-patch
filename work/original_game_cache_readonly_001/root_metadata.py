from inspect_cache import *
before=identity();ck(before==json.loads((O/'metadata.json').read_text('utf8'))['before'],'baseline');q=QC();fs=FATX(q,0x2ee80000);rows=[];other=0
for c in fs.chain(fs.root):
 b=q.read(fs.offset(c),fs.C)
 for p in range(0,len(b),64):
  e=b[p:p+64];n=e[0]
  if n in (0,255):break
  if n==229:continue
  ck(1<=n<=42,'name length');name=e[2:2+n].decode('ascii');ck('/'not in name and '\\'not in name and ':'not in name,'plain name')
  if name in ('build.id','language.id') or (R/'extracted/disc'/name).is_file():
   first,size=struct.unpack_from('<II',e,44);rows.append(dict(name=name,entry_offset=fs.offset(c)+p,attributes=e[1],first_cluster=first,size=size))
  else:other+=1
q.f.close();after=identity();ck(before==after,'unchanged');out=dict(before=before,after=after,partition_offset=fs.start,metadata_only=True,files=rows,unmatched_names_not_retained=other)
(O/'game_cache_root_metadata.json').write_text(json.dumps(out,indent=2),'utf8');print(json.dumps(out,indent=2))
