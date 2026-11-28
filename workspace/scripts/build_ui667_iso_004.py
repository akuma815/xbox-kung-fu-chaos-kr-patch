"""Source-based static development ISO004. Never opens/emulates the game."""
import argparse, hashlib, json, os, shutil, struct
from pathlib import Path
import build_ui667_resource_004 as resource
from build_ui_trial_iso_003 import parse_independent, patch_chunk, verify_stream, compare_members
from survey_disc import survey

ROOT=resource.ROOT
CHUNK=8*1024*1024
CANDIDATE='work/ui667_resource_candidate_004'
RESOURCE_SHA='30abef31d4f98907f80430b09a7cbda299ee3f64206aa758ddafb84d2d7e8bad'
require=resource.require

def write_new(p,b):
 with p.open('xb')as f:f.write(b)
 require(p.read_bytes()==b,'Readback mismatch: '+p.name)

def gate(out):
 require(out.resolve().parent==(ROOT/'build').resolve(),'Output must be a new direct build child')
 require(not out.exists(),'Refuse overwrite: '+str(out))

def build(out):
 gate(out)
 # Fresh primary resource gates run on every ISO build, not merely a saved PASS.
 assets,rr=resource.build_data()
 for name,b in assets.items():require((ROOT/CANDIDATE/name).read_bytes()==b,'Resource not reproducible: '+name)
 candidate=assets['global_en.group'];require(resource.sha(candidate)==RESOURCE_SHA and len(candidate)==3942400,'Frozen resource applicability')
 original=(ROOT/'extracted/disc/global_en.group').read_bytes();source=ROOT/resource.ISO;size=source.stat().st_size
 profile=resource.load('workspace/config/source_profile.json');inv=survey(source,profile);before_fs=parse_independent(source)
 require(inv['file_count']==400 and inv['directory_count']==23,'Filesystem denominator')
 require(sorted(inv['entries'],key=lambda x:x['path'])==sorted(before_fs.values(),key=lambda x:x['path']),'Independent source filesystem disagreement')
 e=before_fs['global_en.group'];off=e['directory_entry_offset']+4
 require((e['directory_entry_offset'],e['sector'],e['size'])==(547196,112355,len(original)),'Original group applicability')
 before=struct.pack('<II',e['sector'],e['size']);after=struct.pack('<II',size//2048,len(candidate))
 require(size==resource.ISO_SIZE and size%2048==0 and len(candidate)%2048==0,'ISO extent/alignment')
 require(size+len(candidate)<(1<<32)*2048,'Filesystem sector representation overflow')
 with source.open('rb')as f:
  f.seek(off);require(f.read(8)==before,'Expected directory fields')
  f.seek(16*2048);pvd=f.read(2048)
 require(pvd[:7]==b'\x01CD001\x01' and pvd[156:190]==bytes(34),'Ancillary PVD source applicability')
 require(struct.unpack_from('<I',pvd,80)[0]==struct.unpack_from('>I',pvd,84)[0]==size//2048,'Ancillary PVD geometry applicability')
 free=shutil.disk_usage(out.parent).free;require(free>size+len(candidate)+64*1024*1024,'Insufficient free space')
 plan=dict(source_sha256=resource.ISO_SHA,source_size=size,output_size=size+len(candidate),writes=[dict(writer='global_en_XDVDFS_location_size',offset=off,size=8,before_hex=before.hex(),after_hex=after.hex())],appends=[dict(writer='verified_sequential_global_en',offset=size,size=len(candidate),sha256=RESOURCE_SHA)],protected_ranges=[[0,off],[off+8,size]],coverage='Complete immutable prefix, exact eight-byte replacement, exact append; no other writer or gap',ancillary_ISO9660_PVD_preserved=True)
 gate(out);out.mkdir()
 write_new(out/'NON_DISTRIBUTABLE.txt',assets['NON_DISTRIBUTABLE.txt']);write_new(out/'expected_writes.json',resource.encode(plan))
 partial=out/'KungFuChaos_UI667_Dev_004.iso.partial';final=out/'KungFuChaos_UI667_Dev_004.iso'
 hs=hashlib.sha256();pos=0
 print('COPY_SOURCE_AND_APPEND_VERIFIED_RESOURCE',flush=True)
 with source.open('rb')as src,partial.open('xb')as dst:
  while block:=src.read(CHUNK):
   hs.update(block);dst.write(patch_chunk(block,pos,off,before,after));pos+=len(block)
  require(pos==size and hs.hexdigest()==resource.ISO_SHA,'Source changed during copy')
  dst.write(candidate);dst.flush();os.fsync(dst.fileno())
 print('VERIFY_EVERY_FINAL_BYTE_AND_ALL400_FILES',flush=True)
 with source.open('rb')as src,partial.open('rb')as dst:verification=verify_stream(src,dst,size,off,before,after,candidate)
 require(verification['source_sha256']==resource.ISO_SHA,'Original changed during comparison')
 require(partial.stat().st_size==size+len(candidate),'Output size')
 after_fs=parse_independent(partial);files=compare_members(source,partial,before_fs,after_fs,candidate)
 require(len(files)==400 and sum(x['unchanged']for x in files)==399,'Filesystem preservation denominator')
 require(next(x for x in files if x['path'].lower()=='default.xbe')['output_sha256']=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635','Protected XBE changed')
 with partial.open('rb')as f:
  f.seek(after_fs['global_en.group']['offset']);final_group=f.read(after_fs['global_en.group']['size'])
 require(final_group==candidate,'ISO readback group differs')
 final_members=resource.independent_members(final_group);require(len(final_members)==58,'Final extraction denominator')
 memberdir=out/'readback_global_en';memberdir.mkdir()
 for name,b in final_members.items():write_new(memberdir/name,b)
 require(final_members['strings.inf']==assets['strings.inf'],'Final text readback')
 for name in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']:
  require(final_members[name]==(ROOT/resource.DICTIONARY/name).read_bytes(),'Final font binding: '+name)
 # Reconstruct a second expected output stream independently, without writing
 # another large ISO or using the first output as a source.
 print('REPRODUCE_EXPECTED_STREAM_FROM_IMMUTABLE_SOURCE',flush=True)
 h=hashlib.sha256();sourceh=hashlib.sha256();cursor=0
 with source.open('rb')as f:
  while block:=f.read(CHUNK):
   sourceh.update(block)
   if cursor<=off<cursor+len(block):
    local=off-cursor;require(block[local:local+8]==before,'Reproduction source fields');block=block[:local]+after+block[local+8:]
   h.update(block);cursor+=len(block)
 h.update(candidate)
 require(cursor==size and sourceh.hexdigest()==resource.ISO_SHA and h.hexdigest()==verification['output_sha256'],'Byte reproducibility failure')
 resource.pins_check()
 verification.update(status='PASS_STATIC_ONLY_NON_DISTRIBUTABLE',candidate_version='004',policy=rr['policy'],human_approved=False,runtime_verified=False,distribution_eligible=False,independent_postbuild_review='pending',output_bytes=partial.stat().st_size,output_sectors=partial.stat().st_size//2048,source_sectors=size//2048,selected_strings=667,preserved_strings=448,source_rows=1115,save_aliases_preserved=14,unresolved_source_retained=['global_en:IDS_BUTTON_PLAY'],new_group=after_fs['global_en.group'],original_group=e,file_count=400,directory_count=23,unchanged_files_directly_compared=399,members=files,jam_readback_members=[dict(name=n,size=len(b),sha256=resource.sha(b))for n,b in final_members.items()],jam_changed_members=5,jam_unchanged_members=53,resource_sha256=RESOURCE_SHA,resource_report_sha256=resource.sha(assets['verification.json']),resource_inputs=rr['inputs'],metric_summary=rr['metric_summary'],sequential_loader=rr['sequential_loader'],producer_sha256=resource.file_sha(__file__),resource_producer_sha256=rr['producer_sha256'],expected_stream_reproduction_sha256=h.hexdigest(),byte_reproducible=True,full_original_prefix_compared=True,all58_members_extracted_from_final_iso=True,preserved_iso9660_pvd_sha256=resource.sha(pvd),preserved_iso9660_volume_sectors=size//2048,limits=resource.LIMITS)
 write_new(out/'verification.json',resource.encode(verification))
 require(not final.exists(),'Final name collision');partial.rename(final)
 print(json.dumps({k:verification[k]for k in ['status','output_sha256','output_bytes','selected_strings','preserved_strings','actual_changed_prefix_bytes','byte_reproducible']},indent=2),flush=True)
 return verification

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output-dir',default='build/poc_ui_667_004');args=p.parse_args();build(ROOT/args.output_dir)
