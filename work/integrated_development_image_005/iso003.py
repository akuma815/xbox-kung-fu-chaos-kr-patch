"""File-only, non-distributable UI63 development image; never launches a game."""
import argparse, hashlib, json, os, shutil, struct, sys
from pathlib import Path
from survey_disc import survey, source_path
ROOT=Path(__file__).resolve().parents[2]
SECTOR=2048
CHUNK=8*1024*1024
CANDIDATE_SHA='5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb'
LIMITS=[
 'Development-only explicit 63 unapproved wording selections; no human font-design approval.',
 'No emulator, UI, window, focus or input operation; no runtime verification.',
 'Fresh raw ISO insertion physical media capacity supported by pinned xemu source; guest XDVDFS/runtime acceptance unproved.',
 'Ancillary ISO9660 PVD original volume length preserved; not the raw host capacity source. Cached-media geometry and guest acceptance unverified.',
 'JAM type0 sequential byte selection passes all58 members; allocator capacity, residency, other paths and runtime acceptance unproved.',
 'ORNATE 512x1024 and SIMPLE 512x512 texture upload/size acceptance, filtering and baseline unproved.',
 'Conditional SIMPLE lock-key route remains unresolved; glyph selection and font path need runtime evidence.',
 'Wrapping, clipping, transitions, interaction and gameplay untested.',
 'Final Cut 21 drafts, six storage warnings, Korean title video, audio, XBE, other game files and system/numbers font changes are out of scope.',
 'Not a release candidate or distributable patch; original one-glyph PoC remains immutable.'
]
def require(ok,msg):
 if not ok: raise ValueError(msg)
def sha(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def readjson(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def writejson(p,j):
 with Path(p).open('x',encoding='utf-8') as f:json.dump(j,f,ensure_ascii=False,indent=2);f.write('\n')
def patch_chunk(block,pos,offset,before,after):
 require(len(before)==len(after),'write length')
 lo=max(pos,offset);hi=min(pos+len(block),offset+len(before))
 if lo>=hi:return block
 a=lo-pos;b=hi-pos;c=lo-offset;d=hi-offset
 require(block[a:b]==before[c:d],'expected source mismatch')
 return block[:a]+after[c:d]+block[b:]
def verify_stream(src,dst,source_size,offset,before,after,append):
 require(0<=offset and offset+len(before)<=source_size,'write bounds')
 src.seek(0);dst.seek(0);pos=changed=0;hs=hashlib.sha256();ho=hashlib.sha256()
 while pos<source_size:
  a=src.read(min(CHUNK,source_size-pos));require(bool(a),'source truncated')
  b=dst.read(len(a));expected=patch_chunk(a,pos,offset,before,after)
  require(b==expected,'full prefix difference outside plan or missing write')
  if a!=b:changed+=sum(x!=y for x,y in zip(a,b))
  hs.update(a);ho.update(b);pos+=len(a)
 tail=dst.read();require(tail==append,'append mismatch or extra tail');ho.update(tail)
 return dict(source_sha256=hs.hexdigest(),output_sha256=ho.hexdigest(),prefix_compared_bytes=pos,actual_changed_prefix_bytes=changed,append_compared_bytes=len(tail))
def parse_independent(path):
 """Independent iterative directory/tree walk, no producer/survey parser calls."""
 size=path.stat().st_size;entries={};dirs=set();ranges=[]
 with path.open('rb') as f:
  f.seek(0x10000);h=f.read(SECTOR)
  require(h[:20]==h[-20:]==b'MICROSOFT*XBOX*MEDIA','volume magic')
  root_s,root_n=struct.unpack_from('<II',h,20)
  queue=[('',root_s,root_n)]
  while queue:
   parent,s,n=queue.pop();require((s,n) not in dirs,'directory cycle/reuse');dirs.add((s,n))
   require(s*SECTOR+n<=size,'directory bounds');f.seek(s*SECTOR);data=f.read(n)
   ranges.append((s*SECTOR,s*SECTOR+n,'directory:'+parent));stack=[0] if n else [];seen=set();nodes=[]
   while stack:
    o=stack.pop();require(o not in seen,'tree cycle');seen.add(o)
    require(o+14<=n,'node bounds');left,right,start,count,attr,nlen=struct.unpack_from('<HHIIBB',data,o)
    require(nlen>0 and o+14+nlen<=n,'name bounds');name=data[o+14:o+14+nlen].decode('ascii')
    require(name not in ('.','..') and not any(c in name for c in '/\\\x00:'),'unsafe name')
    rel=parent+'/'+name if parent else name
    require(rel.casefold() not in entries,'duplicate path');require(start*SECTOR+count<=size,'extent bounds')
    nodes.append((o,o+14+nlen));e=dict(path=rel,kind='directory' if attr&16 else 'file',sector=start,offset=start*SECTOR,size=count,attributes=attr,directory_entry_offset=s*SECTOR+o)
    entries[rel.casefold()]=e
    if attr&16:
     if count:queue.append((rel,start,count))
    elif count:ranges.append((start*SECTOR,start*SECTOR+count,rel))
    if left:stack.append(left*4)
    if right:stack.append(right*4)
   nodes.sort()
   require(all(a[1]<=b[0] for a,b in zip(nodes,nodes[1:])),'node overlap')
 ranges.sort()
 require(all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),'file/directory extent overlap')
 require(all(b<=0x10000 or a>=0x10800 for a,b,_ in ranges),'extent overlaps volume header')
 return entries

def compare_members(source,output,original,modified,candidate):
 require(original.keys()==modified.keys(),'filesystem population changed')
 rows=[]
 with source.open('rb') as a,output.open('rb') as b:
  for key,e in sorted(original.items()):
   q=modified[key]
   expected=dict(e)
   if key=='global_en.group':expected.update(sector=source.stat().st_size//SECTOR,offset=source.stat().st_size,size=len(candidate))
   require(q==expected,'directory metadata changed: '+key)
   if e['kind']!='file':continue
   a.seek(e['offset']);b.seek(q['offset']);ha=hashlib.sha256();hb=hashlib.sha256()
   if key=='global_en.group':
    actual=b.read(q['size']);require(actual==candidate,'replacement readback');hb.update(actual)
    ha.update(a.read(e['size']))
   else:
    left=e['size']
    while left:
     x=a.read(min(CHUNK,left));y=b.read(len(x));require(x and x==y,'unchanged member mismatch: '+key)
     ha.update(x);hb.update(y);left-=len(x)
   rows.append(dict(path=e['path'],size=q['size'],source_sha256=ha.hexdigest(),output_sha256=hb.hexdigest(),unchanged=key!='global_en.group'))
 return rows

def gate(audit,report,candidate):
 require(audit['status']=='PASS_STATIC_ONLY' and audit['candidate_version']=='003','003 resource preflight not PASS')
 require(report['candidate_version']=='003' and report['old_normalized_sampling_endpoints_verified']==900,'003 sampling gate')
 require(audit['candidate_sha256']==hashlib.sha256(candidate).hexdigest()==CANDIDATE_SHA,'candidate hash mismatch')
 require(audit['sequential_loader']['pass'] and all(v['pass']==v['expected_pass'] for v in audit['loader_regression'].values()),'sequential loader gate')
 require(len(candidate)==2512896 and len(candidate)%SECTOR==0,'candidate size/alignment')
 require(audit['selected_records']==report['selected_strings']==63,'selection mismatch')
 require(report['policy']=='development_only_explicit_63_selection' and report['human_approved'] is False and report['distribution_eligible'] is False and report['runtime_verified'] is False,'development policy mismatch')

def build(out,source):
 require(not out.exists(),'output collision')
 require(out.parent.resolve()==(ROOT/'build').resolve(),'output must be a new direct build subdirectory')
 profile=readjson(ROOT/'workspace/config/source_profile.json')
 candidate_path=ROOT/'work/menu_resource_candidate_003/global_en.group';candidate=candidate_path.read_bytes()
 audit_path=ROOT/'qa/logs/menu_resource_preflight_003.json';report_path=candidate_path.parent/'verification.json'
 audit=readjson(audit_path);resource=readjson(report_path);gate(audit,resource,candidate)
 for name,digest in resource['inputs'].items():require(sha(ROOT/name)==digest,'resource provenance changed: '+name)
 inventory=survey(source,profile);size=source.stat().st_size
 require(size%SECTOR==0,'source not sector-aligned')
 require(inventory['file_count']==400 and inventory['directory_count']==23,'source population')
 original=parse_independent(source)
 require(sorted(original.values(),key=lambda e:e['path'])==sorted(inventory['entries'],key=lambda e:e['path']),'independent source parse disagreement')
 e=original['global_en.group'];offset=e['directory_entry_offset']+4
 before=struct.pack('<II',e['sector'],e['size']);after=struct.pack('<II',size//SECTOR,len(candidate))
 require(e['directory_entry_offset']==547196 and e['sector']==112355 and e['size']==2115584,'source target applicability')
 require(offset+8<=size and size//SECTOR<=0xffffffff,'write bounds/overflow')
 with source.open('rb') as f:
  f.seek(offset);require(f.read(8)==before,'original field bytes')
  f.seek(e['offset']);require(hashlib.sha256(f.read(e['size'])).hexdigest()==resource['source_group_sha256'],'old group source identity')
  f.seek(16*SECTOR);pvd=f.read(SECTOR)
 require(pvd[:7]==b'\x01CD001\x01' and pvd[156:190]==bytes(34),'ISO9660 PVD applicability')
 pvd_sectors=struct.unpack_from('<I',pvd,80)[0]
 require(pvd_sectors==size//SECTOR and struct.unpack_from('>I',pvd,84)[0]==pvd_sectors,'PVD length applicability')
 required=size+len(candidate)+16*1024*1024;free=shutil.disk_usage(out.parent).free
 require(free>=required,'insufficient free space')
 plan=dict(source_size=size,output_size=size+len(candidate),sector_size=SECTOR,writes=[dict(writer='relocate-global-en-directory-fields',purpose='point XDVDFS file to appended development resource',offset=offset,size=8,before_hex=before.hex(),after_hex=after.hex())],appends=[dict(writer='append-verified-global-en-group',offset=size,size=len(candidate),sha256=CANDIDATE_SHA,padding=0)],protected_ranges=[[0,offset],[offset+8,size]],coverage='Entire source prefix except exact 8-byte fields preserved; whole append exact candidate; no gaps or overlaps')
 out.mkdir();(out/'NON_DISTRIBUTABLE.txt').write_text('LOCAL DEVELOPMENT ONLY. UNAPPROVED WORDING/FONTS. NO RUNTIME PASS. DO NOT DISTRIBUTE ISO.\n'+'\n'.join(LIMITS)+'\n',encoding='utf8')
 writejson(out/'expected_writes.json',plan)
 temp=out/'KungFuChaos_UI63_Dev_003.iso.partial';final=out/'KungFuChaos_UI63_Dev_003.iso'
 print('BUILDING_STATIC_DEVELOPMENT_ISO',flush=True)
 hs=hashlib.sha256()
 with source.open('rb') as src,temp.open('xb') as dst:
  pos=0
  while block:=src.read(CHUNK):
   hs.update(block);dst.write(patch_chunk(block,pos,offset,before,after));pos+=len(block)
  require(pos==size and hs.hexdigest()==profile['source']['sha256'],'source changed while copying')
  dst.write(candidate);dst.flush();os.fsync(dst.fileno())
 with source.open('rb') as src,temp.open('rb') as dst:verification=verify_stream(src,dst,size,offset,before,after,candidate)
 require(verification['source_sha256']==profile['source']['sha256'],'source changed during verification')
 require(temp.stat().st_size==size+len(candidate),'final size')
 parsed=parse_independent(temp);members=compare_members(source,temp,original,parsed,candidate)
 require(len(members)==400 and sum(r['unchanged'] for r in members)==399,'file check denominator')
 require(sha(candidate_path)==CANDIDATE_SHA,'resource changed during build')
 verification.update(candidate_version='003',independent_postbuild_review='pending',status='PASS_STATIC_ONLY_NON_DISTRIBUTABLE',human_approved=False,distribution_eligible=False,runtime_verified=False,output_bytes=size+len(candidate),output_sectors=(size+len(candidate))//SECTOR,source_sectors=size//SECTOR,original_group=e,new_group=parsed['global_en.group'],file_count=400,directory_count=23,unchanged_files_directly_compared=399,members=members,wording_bindings=resource['wording_bindings'],resource_inputs=resource['inputs'],resource_report_sha256=sha(report_path),resource_preflight_sha256=sha(audit_path),producer_script_sha256=sha(Path(__file__)),limits=LIMITS,free_bytes_before_build=free,required_free_bytes=required,preserved_iso9660_pvd_sha256=hashlib.sha256(pvd).hexdigest(),preserved_iso9660_volume_sectors=pvd_sectors,checks=['Complete source hash during copy and complete final prefix diff','All append bytes read back exactly','Independent iterative XDVDFS parse agrees with source survey; all400files/23dirs preserved','All399unchanged files direct byte compare and SHA256','Target equals verified resource; original group storage preserved','Nonoverlapping file/directory extents; original metadata and unknown fields protected'])
 writejson(out/'verification.json',verification)
 temp.rename(final)
 print(json.dumps({k:v for k,v in verification.items() if k in ('status','output_bytes','output_sectors','output_sha256','actual_changed_prefix_bytes','prefix_compared_bytes','append_compared_bytes')},indent=2),flush=True)
 return verification
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path);ap.add_argument('--output-dir',default='build/poc_menu_003');args=ap.parse_args()
 build(ROOT/args.output_dir,args.source or source_path())
