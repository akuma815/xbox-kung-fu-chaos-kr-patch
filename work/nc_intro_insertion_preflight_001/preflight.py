from pathlib import Path
import struct,json,hashlib
R=Path.cwd(); D=R/'work/nc_intro_insertion_preflight_001'; src=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
H=lambda b:hashlib.sha256(b).hexdigest()
def fh(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
planpath=R/'build/poc_integrated_1010_011/expected_writes.json'; p=json.loads(planpath.read_text(encoding='utf-8'))
assert fh(planpath)=='39c3e623815ace83b0933634e328ea6c68f139badca9224b13c3a0a21895290f'
candidate=R/'work/nc_intro_blacktail_diagnostic_002/candidate_blacktail.wmv'; c=candidate.read_bytes();assert len(c)==4343245 and H(c)=='5e7f3c46b2d615fecb1654f898bbfb7bc0fc810388616a2a715921baea8bc7ba'
with src.open('rb') as f:
 f.seek(32768); ds=f.read(32768);a=ds[:2048];z=ds[2048:4096]
 assert a[:7]==b'\x01CD001\x01' and z[:7]==b'\xffCD001\x01' and ds[4096:]==bytes(len(ds)-4096)
 assert a[156:190]==bytes(34) and a[132:156]==bytes(24)
 assert struct.unpack_from('<I',a,80)[0]==struct.unpack_from('>I',a,84)[0]==src.stat().st_size//2048
 f.seek(3472615424); original=f.read(5448871);assert H(original)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
 f.seek(3292424584); node=f.read(32); assert struct.unpack_from('<II',node,4)==(1695613,5448871)
rows=[]
for w in p['writes']:
 b=bytes.fromhex(w['before_hex']);t=bytes.fromhex(w['after_hex']);assert len(b)==len(t)
 rows.append((w['offset'],w['offset']+len(b),b,t,w['writer']))
new=[(3292424592,3292424596,struct.pack('<I',5448871),struct.pack('<I',len(c)),'nc_intro length'),(3472615424,3472615424+len(c),original[:len(c)],c,'nc_intro payload')]
allrows=sorted(rows+new);assert all(x[1]<=y[0] for x,y in zip(allrows,allrows[1:]));assert all(0<=x[0]<=x[1]<=src.stat().st_size for x in allrows)
assets=[]
for ap in p['appends']:
 paths=[R/'work/integrated_development_image_011/global_en.group'] if ap['writer']=='global_en.group' else list((R/'work/expanded_text_resources_005').glob('*/front_end_en.group'))
 match=next(x for x in paths if fh(x)==ap['sha256']);data=match.read_bytes();assert len(data)==ap['size'];assets.append((ap,data,str(match.relative_to(R))))
hs=hashlib.sha256();hb=hashlib.sha256();hn=hashlib.sha256();pos=0;changed=0
with src.open('rb') as f:
 while raw:=f.read(8*1024*1024):
  hs.update(raw); base=bytearray(raw);newout=bytearray(raw)
  for lo,hi,b,t,name in allrows:
   x=max(pos,lo);y=min(pos+len(raw),hi)
   if x>=y:continue
   assert raw[x-pos:y-pos]==b[x-lo:y-lo],f'expected bytes {name}'
   newout[x-pos:y-pos]=t[x-lo:y-lo]
   if name not in ('nc_intro length','nc_intro payload'):base[x-pos:y-pos]=t[x-lo:y-lo]
  hb.update(base);hn.update(newout);pos+=len(raw)
for ap,data,path in assets:
 assert pos==ap['offset'];hb.update(data);hn.update(data);pos+=len(data)
assert hs.hexdigest()==p['source_sha256'];assert hb.hexdigest()=='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56';assert pos==p['output_size']
protected=[];cursor=0
for lo,hi,*_ in allrows:
 if cursor<lo:protected.append([cursor,lo])
 cursor=hi
if cursor<src.stat().st_size:protected.append([cursor,src.stat().st_size])
e={'status':'PASS_BOUNDED_DIAGNOSTIC_INSERTION_REFERENCE_DESIGN','loader_report_sha256':'614135815d5ff7527d2a0f82081fb850aa8454693fccb0b40a1e307022230980','original_sha256':hs.hexdigest(),'original_size':src.stat().st_size,'baseline011_virtual_sha256':hb.hexdigest(),'proposed_virtual_sha256':hn.hexdigest(),'proposed_output_size':pos,'no_iso_written':True,'descriptor_sequence':[{'sector':16,'type':1,'sha256':H(a),'volume_sectors':struct.unpack_from('<I',a,80)[0],'root_record_hex':a[156:190].hex(),'path_table_fields_hex':a[132:156].hex()},{'sector':17,'type':255,'sha256':H(z)}],'directory_node_hex':node.hex(),'baseline_plan_sha256':fh(planpath),'baseline_write_count':len(rows),'new_writes':[{'writer':name,'offset':lo,'end_exclusive':hi,'before_sha256':H(b),'after_sha256':H(t),'before_hex':b.hex() if len(b)<64 else None,'after_hex':t.hex() if len(t)<64 else None}for lo,hi,b,t,name in new],'protected_ranges':protected,'preserved_old_file_tail':[3472615424+len(c),3472615424+len(original)],'preserved_allocation_slack':[3472615424+len(original),3472615424+2661*2048],'appends':[dict(ap,payload_path=path) for ap,data,path in assets]}
(D/'evidence.json').write_text(json.dumps(e,indent=2),encoding='utf-8')
(D/'descriptor_bytes.json').write_text(json.dumps({'sectors_16_through_31_hex':ds.hex(),'sha256':H(ds)},indent=2),encoding='utf-8')
print(json.dumps({k:e[k] for k in ['original_sha256','baseline011_virtual_sha256','proposed_virtual_sha256','baseline_write_count','proposed_output_size']}))

