"""Bounded static JAM loader analysis. Reads immutable assets; writes only owned report."""
from pathlib import Path
import hashlib,json,struct
import analyze_font_asset_loading as x
ROOT=Path(__file__).resolve().parents[2]
SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
def sha(b):return hashlib.sha256(b).hexdigest()
def u(b,o):return struct.unpack_from('<I',b,o)[0]
def main():
 assert sha(x.b)==SHA
 ranges=[('loader_thread_entry',0x175260,0x17529d),('header_read_relocation_and_branch',0x175522,0x17568d),('streaming_group_remainder',0x17568d,0x175775),('normal_group_member_reads',0x175775,0x17582f),('loader_close_and_scratch_free',0x17582f,0x1758a8),('transfer_loop',0x175a70,0x175c59),('file_read_wrapper_explicit_offsets',0x1d68ab,0x1d692e),('normal_member_consume_and_free',0x175169,0x175237),('member_type_dispatch',0x1947a0,0x194914)]
 evidence=[]
 for name,a,z in ranges:
  raw=x.b[x.off(a):x.off(a)+z-a]; ins=list(x.md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),name
  evidence.append(dict(id=name,va_start=hex(a),va_end_exclusive=hex(z),file_offset=x.off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 groups=[]
 for path in ['extracted/disc/global_en.group','work/menu_resource_candidate_002/global_en.group']:
  b=(ROOT/path).read_bytes();assert b[:4]==b'JAM1'; start=u(b,4);count=u(b,0x220);pos=start;rows=[]
  for n in range(count):
   o=0x214+u(b,0x224)+n*28;name=b[o+u(b,o+4):].split(b'\0',1)[0].decode('ascii');sz=u(b,o+12);decl=u(b,o+8)*2048
   if path.startswith('extracted/'):assert (ROOT/'extracted/jam/global_en'/name).read_bytes()==b[decl:decl+sz]
   rows.append(dict(index=n,name=name,record_offset=o,sector=u(b,o+8),declared_absolute_offset=decl,size=sz,rounded_size=(sz+2047)&~2047,type=struct.unpack_from('<h',b,o+20)[0],sequential_loader_offset=pos,offset_matches=pos==decl,declared_sha256=sha(b[decl:decl+sz]),sequential_sha256=sha(b[pos:pos+sz]),bytes_match=b[decl:decl+sz]==b[pos:pos+sz]))
   pos+=(sz+2047)&~2047
  groups.append(dict(path=path,sha256=sha(b),size=len(b),header_payload_start=start,header_payload_length=u(b,8),group_type=u(b,0x21c),count=count,members=rows,sequential_end=pos,matching_offsets=sum(r['offset_matches'] for r in rows),matching_bytes=sum(r['bytes_match'] for r in rows)))
 assert groups[0]['matching_offsets']==58 and groups[0]['sequential_end']==groups[0]['size']
 assert groups[1]['sha256']=='cce11ee0b7f71e8d1c7ff26a7cf6f4c82675f8cc3e886ab7db602b71e14acf00'
 table_raw=x.b[x.off(0x194914):x.off(0x194914)+28]
 table=dict(va='0x194914',bytes_hex=table_raw.hex(),type_1_through_7_targets=[hex(v) for v in struct.unpack('<7I',table_raw)])
 result=dict(member_dispatch_table=table,compact_repack_model=dict(header_extent=groups[1]['header_payload_start'],final_size=groups[1]['sequential_end'],payload_size=groups[1]['sequential_end']-groups[1]['header_payload_start'],all_sizes_positive_and_signed_32bit=all(0<r['rounded_size']<0x80000000 for r in groups[1]['members']),source='Candidate002 logical member sizes; no repacked file created'),schema_version=1,audit_id='jam_loading_constraints_001',runtime_verified=False,source_xbe_sha256=SHA,evidence=evidence,groups=groups,conclusions=[
 'For group type 0, the inspected loader consumes member extents sequentially in directory order. It allocates round_up(member.size,2048) per member, not the whole payload.',
 'Header +4 determines rounded header allocation and initial sequential read extent. Header +8 is not consumed in the recorded header/member path. Directory count and relative metadata pointers are consumed generically.',
 'Directory member +8 sector values are not used by the inspected normal-group loading loop. The original file is sequentially packed; candidate002 is not. Its first read starts at 4096 rather than the relocated TXD offset.',
 'Sector fields are file-absolute sector*2048, corroborated against original extracted members and layout; adding header +4 is incorrect.',
 'Normal member staging is handed to a type-specific consumer and freed after return. Type7 creates an exact-size heap copy; TXD type4 is deserialized. Shared 0x40000 transfer scratch is freed at thread completion.',
 'This identifies an append-only layout incompatibility on the recorded normal-group path. It does not establish every entry route, actual language/cache/runtime branch, complete allocator budget, transformed texture residency or GPU capacity.'
 ],unresolved=['All group-load callers and flags are not exhaustively traced. Actual execution and cache selection were not observed.','No whole-program proof of header +8 or member sector field nonuse; statements are bounded to the recorded normal-group path.','Texture deserialization allocations, GPU upload and overlapping live member buffers are not fully sized; no total peak or persistent memory feasibility claim.','No runtime, source/build/ISO edits, translation or UI actions.'])
 out=ROOT/'work/analysis/jam_loading_constraints_001.json';out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');assert json.loads(out.read_text())==result;assert sha((ROOT/'extracted/disc/default.xbe').read_bytes())==SHA
 print(json.dumps([dict(path=g['path'],matches=g['matching_offsets'],byte_matches=g['matching_bytes'],sequential_end=g['sequential_end'],first=g['members'][0]) for g in groups],indent=2))
if __name__=='__main__':main()

