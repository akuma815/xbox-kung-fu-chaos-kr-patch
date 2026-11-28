import sys,pathlib,json,hashlib,struct
sys.dont_write_bytecode=True
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=pathlib.Path(__file__).resolve().parent
D=R/'work/cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2'
PIN='5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd'
sys.path.insert(0,str(R/'work/original_game_cache_readonly_001'))
import probe,inspect_cache
probe.D=D
before=probe.identity();assert before['sha256']==PIN and before['size']==1542979584,'Baseline identity mismatch: stop'
q=probe.QC();out={'before':before,'partitions':[]}
targets={'dojo_deleted_scene_en.group','global_en.group','loader_en.group','front_end_en.group'}
for start in (0x80000,0x2ee80000,0x5dc80000):
 fs=inspect_cache.FATX(q,start); fat=q.read(start+4096,fs.fatsize); roots=fs.chain(fs.root);used=set(roots);rows=[];end=None;names=set()
 for c in roots:
  b=q.read(fs.offset(c),fs.C)
  for p in range(0,fs.C,64):
   e=b[p:p+64];n=e[0]
   if n in (0,255):end={'offset':fs.offset(c)+p,'marker':n};break
   assert n==229 or 1<=n<=42
   rawname=e[2:44];name=(rawname.split(b'\0',1)[0].split(b'\xff',1)[0] if n==229 else rawname[:n]).decode('ascii').lower()
   first,size=struct.unpack_from('<II',e,44)
   row={'name':name,'deleted':n==229,'entry_offset':fs.offset(c)+p,'entry_hex':e.hex(),'first_cluster':first,'size':size,'attributes':e[1]}
   if n!=229:
    if e[1]&16:
     row['directory_not_traversed']=True;rows.append(row);continue
    assert name not in names;names.add(name)
    ch=fs.chain(first) if first else [];assert len(ch)==(size+fs.C-1)//fs.C
    assert not used.intersection(ch);used.update(ch);row['chain']=ch
    if name in targets or (start==0x2ee80000 and name in ('build.id','language.id')):
     payload=b''.join(q.read(fs.offset(k),min(fs.C,size-j*fs.C)) for j,k in enumerate(ch))
     row['sha256']=hashlib.sha256(payload).hexdigest()
     if name.endswith('.id'):assert size<260;row['ascii']=payload.decode('ascii')
   else:
    row['first_cluster_fat_value']=int.from_bytes(fat[first*2:first*2+2],'little') if first else None
   rows.append(row)
  if end:break
 assert end is not None
 alloc={k for k in range(1,fs.maxc+1) if int.from_bytes(fat[2*k:2*k+2],'little')!=0}
 if start==0x2ee80000:assert alloc==used,'Unowned allocation or crosslink prevents complete conclusion'
 # Look only at remaining root-directory slots, not file data; report target string matches, not arbitrary slack.
 rootbytes=b''.join(q.read(fs.offset(c),fs.C) for c in roots)
 matches={n:[i for i in range(len(rootbytes)) if rootbytes.lower().startswith(n.encode(),i)] for n in sorted(targets)}
 out['partitions'].append({'metadata':fs.meta,'root_chain':roots,'end':end,'rows':rows,'allocated_clusters':len(alloc),'allocations_not_owned_by_parsed_root_files':len(alloc-used),'target_name_matches_anywhere_in_root_directory':matches})
q.f.close();out['after']=probe.identity();assert out['after']==before
# Independently enumerate middle cache using pre-existing independent parser, never its main().
sys.path.insert(0,str(R/'work/cache_excluded_hdd_independent_001'))
import verify_final
idisk=verify_final.Disk(D);cache=verify_final.Cache(idisk)
mid=out['partitions'][1];assert set(cache.named)=={r['name'] for r in mid['rows'] if not r['deleted']}
assert not targets.intersection(cache.named)
idisk.f.close();out['independent_middle_active_names_agree']=True
out['after_independent']=probe.identity();assert out['after_independent']==before
with (O/'evidence.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
print(json.dumps({'before':before,'partitions':[{'offset':x['metadata']['offset'],'rows':[{'name':r['name'],'deleted':r['deleted'],'size':r['size']} for r in x['rows']],'allocated':x['allocated_clusters']} for x in out['partitions']]},indent=2))

