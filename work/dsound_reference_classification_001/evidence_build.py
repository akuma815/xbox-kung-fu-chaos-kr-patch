from classify import *
import contextlib
idx=struct.unpack_from('<1891H',b,off(0x26a9c8))
entry=next(x for x in json.loads((R/'work/remaining_text_population_001/disc_scope.json').read_text()) if x['path']=='default.xbe')
iso=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
with iso.open('rb') as f:f.seek(entry['offset']);cur=f.read(entry['size'])
res={'source_sha256':hashlib.sha256(b).hexdigest(),'current011_xbe_extent_sha256':hashlib.sha256(cur).hexdigest(),'iso_extent':entry,'ranges':{},'lookup':{'start':hex(0x26a9c8),'end':hex(0x26b88e),'rows':61,'columns':31,'min':min(idx),'max':max(idx),'distinct_count':len(set(idx)),'all_even':all(x%2==0 for x in idx),'target_entries':[(k//31,k%31,v) for k,v in enumerate(idx) if v==1578]},'record':{'pair_start':'0x265948','second_record_start':'0x265968','pair_end':'0x265988','target':'0x265984','target_file_offset':hex(off(0x265984)),'offset_in_record':28,'hex':b[off(0x265984):off(0x265984)+4].hex()}}
assert set(idx)==set(range(0,2222,2))
assert 0x259408+(max(idx)+2)*32==0x26a9c8
ranges=[('selector',0x251986,0x251aba,True),('uploader',0x25462d,0x254732,True),('mode_setup',0x24e671,0x24e68d,True),('selector_uploader_callsite',0x254c32,0x254c5b,True),('coefficient_table',0x259408,0x26a9c8,False),('lookup_table',0x26a9c8,0x26b88e,False),('target_pair',0x265948,0x265988,False)]
with (W/'disassembly.txt').open('w') as f,contextlib.redirect_stdout(f):
 for name,a,z,code in ranges:
  raw=b[off(a):off(z)];current=cur[off(a):off(z)];assert raw==current
  res['ranges'][name]={'start':hex(a),'end':hex(z),'file_offset':hex(off(a)),'length':len(raw),'source_sha256':hashlib.sha256(raw).hexdigest(),'current011_sha256':hashlib.sha256(current).hexdigest(),'equal':True}
  if code:
   ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw)
   dump(a,z)
# Exact byte-level packing reproduced for both ordering/sign cases, independent of any x86 pointer interpretation.
first=b[off(0x265948):off(0x265948)+32];second=b[off(0x265968):off(0x265968)+32]
res['packing']=[]
for negative in [False,True]:
 left,right=(second,first) if negative else (first,second)
 packed=[left[2*j]|(right[2*j]<<8)|(left[2*j+1]<<16)|(right[2*j+1]<<24) for j in range(15)]
 tail=(first[31]*(-1 if negative else 1)<<25)&0xffffffff
 packed.append(left[30]|(right[30]<<8)|tail)
 res['packing'].append({'negative':negative,'word14_MMIO_FE820438':hex(packed[14]),'word15_MMIO_FE82043C':hex(packed[15]),'target_bytes28_29_are_in_word14':True,'target_byte30_is_in_word15':True,'target_byte31_not_selected':True})
(W/'evidence.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
