"""Host-only structural experiment. No game binary writer. BLOCKED adoption by default."""
from pathlib import Path
import struct, hashlib, json, sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent; R=D.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
u=lambda b,o:struct.unpack_from('<I',b,o)[0]
p=lambda b,o,v:struct.pack_into('<I',b,o,v)
B=0x10000; LO=0x6b4; HI=0xab6; SHIFT=0x38
PTR_FIELDS=[0x14c,0x150,0x154,0x164,0x168,0x16c,0x170]
def analyze(b):
 assert b[:4]==b'XBEH' and u(b,0x104)==B and u(b,0x108)==0x1000
 assert u(b,0x11c)==15 and u(b,0x120)==B+0x36c
 ss=[struct.unpack_from('<9I',b,0x36c+56*i) for i in range(15)]
 def off(va):
  if B<=va<B+0x1000:return va-B
  for s in ss:
   if s[1]<=va<s[1]+s[4]:return s[3]+va-s[1]
  raise ValueError(hex(va))
 objects=[]
 def obj(name,start,size):
  assert 0<=start<=start+size<=len(b)
  objects.append(dict(name=name,offset=start,size=size,sha256=H(b[start:start+size])))
 def cstr(name,va,width=1):
  start=off(va);end=start
  while b[end:end+width]!=bytes(width):end+=width;assert end<0x1000
  obj(name,start,end+width-start)
 obj('fixed_header',0,u(b,0x110));obj('certificate',off(u(b,0x118)),u(b,off(u(b,0x118))))
 obj('section_table',0x36c,15*56)
 refs=PTR_FIELDS.copy();refwords=set()
 for i,s in enumerate(ss):
  refs += [0x36c+i*56+j for j in (20,28,32)]
  cstr('section_name_'+str(i),s[5]);refwords.update((s[7]-B,s[8]-B))
 for o in sorted(refwords):obj('page_refcount_'+hex(o),o,2)
 obj('library_versions',off(u(b,0x164)),16*u(b,0x160))
 assert (u(b,0x168)-u(b,0x164))%16==0 and (u(b,0x16c)-u(b,0x164))%16==0
 cstr('debug_path',u(b,0x14c));cstr('debug_basename_alias',u(b,0x150));cstr('debug_unicode',u(b,0x154),2)
 obj('logo',off(u(b,0x170)),u(b,0x174));assert off(u(b,0x170))+u(b,0x174)==HI
 obj('tls_directory',off(u(b,0x12c)),24)
 tls=struct.unpack_from('<6I',b,off(u(b,0x12c)))
 assert tls[:2]==(0,0) and tls[3]==0
 assert any(s[1]<=tls[2] and tls[2]+4<=s[1]+s[2] for s in ss) # TLS index lies in virtual-only BSS, not raw bytes.
 # Preserved PE object is separately retained, not relocated.
 pe=off(u(b,0x13c));assert pe==0xb80 and b[pe:pe+2]==b'MZ'
 nt=pe+u(b,pe+0x3c);assert b[nt:nt+4]==b'PE\0\0'
 pe_sections=struct.unpack_from('<H',b,nt+6)[0];pe_optional_size=struct.unpack_from('<H',b,nt+20)[0]
 assert nt+24+pe_optional_size+pe_sections*40<=0x1000
 obj('preserved_PE_to_header_end',pe,0x1000-pe)
 # Complete metadata byte coverage with padding represented, not silently discarded.
 covered=set()
 for o in objects:
  covered.update(range(max(LO,o['offset']),min(HI,o['offset']+o['size'])))
 gaps=[];start=None
 for o in range(LO,HI+1):
  if o<HI and o not in covered:
   if start is None:start=o
  elif start is not None:gaps.append((start,o));obj('untyped_metadata_gap_'+hex(start),start,o-start);start=None
 # A bytearray only, never serialized as XBE. Existing sections are not moved.
 m=bytearray(b[:0x1000]);m[LO+SHIFT:HI+SHIFT]=b[LO:HI]
 for o in refs:
  v=u(b,o);assert B+LO<=v<B+HI;p(m,o,v+SHIFT)
 name=0xaf0;head=0xaf6;tail=0xaf8
 assert HI+SHIFT<=name and tail+2<=pe
 # Synthetic zero payload digest tests format mechanics, not playable code.
 payload=bytes(0x2000);dig=hashlib.sha1(struct.pack('<I',len(payload))+payload).digest()
 new=struct.pack('<9I',7,0x3a3000,0x2000,0x37c000,0x2000,B+name,0,B+head,B+tail)+dig
 m[LO:LO+56]=new;m[name:name+6]=b'.kcap\0';m[head:tail+2]=bytes(4)
 p(m,0x11c,16);p(m,0x10c,0x395000)
 assert max(s[1]+s[2] for s in ss)==0x3a24a0 and len(b)==0x37c000
 assert 0x3a3000>=max(s[1]+s[2] for s in ss) and len(b)%4096==0
 for o in objects:
  if LO<=o['offset'] and o['offset']+o['size']<=HI:
   a=o['offset'];assert H(m[a+SHIFT:a+SHIFT+o['size']])==o['sha256']
 for i,s in enumerate(ss):
  ns=struct.unpack_from('<9I',m,0x36c+56*i)
  assert all(ns[k]==s[k]+(SHIFT if k in (5,7,8) else 0) for k in range(9))
  assert m[0x36c+56*i+36:0x36c+56*i+56]==b[0x36c+56*i+36:0x36c+56*i+56]
 # Invert relocation and explicit scalar changes, restoring overwritten scratch gap.
 inv=bytearray(m);inv[LO:HI]=m[LO+SHIFT:HI+SHIFT];inv[HI:pe]=b[HI:pe]
 for o in refs:p(inv,o,u(b,o))
 for o in (0x11c,0x10c):p(inv,o,u(b,o))
 assert inv==b[:0x1000]
 # Pointer-looking bytes are only an audit. Never rewrite all numeric matches.
 hits=[]
 for o in range(len(b)-3):
  v=u(b,o)
  if B+LO<=v<B+pe:
   kind='declared_pointer' if o in refs else ('section_raw_size_not_pointer' if o==0x494 else 'unclassified_numeric_match')
   hits.append(dict(offset=o,value=v,classification=kind))
 section_results=[]
 for i,s in enumerate(ss):
  raw=b[s[3]:s[3]+s[4]]; digest=hashlib.sha1(struct.pack('<I',s[4])+raw).digest()
  assert digest==b[0x36c+56*i+36:0x36c+56*i+56]
  section_results.append(dict(index=i,flags=s[0],va=s[1],virtual_size=s[2],raw_offset=s[3],raw_size=s[4],sha256=H(raw),digest_verified=True))
 return dict(input_sha256=H(b),objects=objects,typed_pointer_fields=refs,metadata_untyped_gaps=gaps,sections=section_results,tls_values=list(tls),host_model_header_sha256=H(m),inverse_exact=True,original_section_descriptors_preserved_except_three_pointers=True,declared_objects_preserved=True,signature_unchanged=True,signature_relation_invalidated=True,raw_numeric_audit=hits,proposal=dict(va=0x3a3000,raw_offset=0x37c000,size=0x2000,flags=7,name_offset=name,head_refcount_offset=head,tail_refcount_offset=tail),adoption='BLOCKED: actual BIOS loader contract, indirect/unclassified consumer exclusion, and residual-header ownership unproven')
def main():
 b=(R/'extracted/disc/default.xbe').read_bytes();assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 with (R/'build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso').open('rb') as f:f.seek(91541504);c=f.read(len(b))
 assert H(c)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
 a=analyze(b);z=analyze(c)
 assert [o for o in a['objects'] if o['name']!='section_table']==[o for o in z['objects'] if o['name']!='section_table'] and a['typed_pointer_fields']==z['typed_pointer_fields']
 diffs=[i for i,(x,y) in enumerate(zip(b,c)) if x!=y]
 report=dict(scope='Host-only header bytearray, never emitted; no XBE/ISO/payload file',source=a,current009=z,current009_difference_byte_count=len(diffs),existing009_changes_preserved_by_construction=True,loader='xemu 0.8.136 guest BIOS bios_retail_4627.bin; actual BIOS loader source and patch policy not established',status='STRUCTURAL_MODEL_PASS_ADOPTION_BLOCKED')
 out=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
 if '--check' in sys.argv:assert (D/'header_evidence.json').read_text(encoding='utf-8')==out
 else:(D/'header_evidence.json').write_text(out,encoding='utf-8')
 print(json.dumps(dict(status=report['status'],objects=len(a['objects']),typed_pointers=len(a['typed_pointer_fields']),unclassified_numeric_matches=sum(x['classification']=='unclassified_numeric_match' for x in a['raw_numeric_audit']),inverse_exact=True)))
if __name__=='__main__':main()



