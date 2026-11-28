import json,pathlib,hashlib,struct,re,capstone
R=pathlib.Path.cwd();O=R/'work/crate_texture_consumer_001';H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads((R/p).read_text(encoding='utf8'));save=lambda n,x:(O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
inputs=['work/crate_label_proposal_001/source_binding.json','work/graphics_text_population_003/review_and_bind.py','work/graphics_text_population_003/dff_texture_refs.json','work/graphics_text_population_006/dff_texture_refs.json','work/graphics_text_population_006/consumer_hints.json','work/environment_graphics_review_001/REPORT.md','work/crate_label_proposal_002/REPORT.md','work/analysis/text_population_survey_001.json','extracted/disc/default.xbe','extracted/disc/levels.txt']
pins={p:H((R/p).read_bytes()) for p in inputs};save('input_pins_before.json',pins)
sur=J(inputs[-3]);bind=J(inputs[0]);c=next(c for c in sur['containers'] if c['container']=='dinosaur.level');iso=next((R/'original').glob('*.iso'));refs=[];memberpins=[];status=[];blocks=[]
def walk(b,a,z,path):
 while a<z:
  assert a+12<=z
  t,n,v=struct.unpack_from('<III',b,a);end=a+12+n;assert end<=z
  here=path+[(t,a,n)]
  if t==0x31e4b03 and any(t==7 for t,_,_ in path):
   d=b[a+12:end]
   if len(d)==2 and d==b'\x00\x00':a=end;continue
   assert len(d)>=22
   ver=struct.unpack_from('<H',d)[0];hdr=d[2:22];p=22+hdr[13]*8+(hdr[14]+hdr[15])*20;names=[]
   for slot in range(hdr[12]):
    name=d[p:p+32].split(b'\0')[0].decode('ascii');q=p;p+=32;count=d[p];p+=24+count*8
    names.append({'slot':slot,'name':name,'member_name_offset':a+12+q})
   assert p==len(d),(p,len(d))
   if any(x['name']=='din_crate' for x in names):refs.append({'member':m['name'],'member_index':m['index'],'member_iso_offset':m['iso_offset'],'member_sha256':H(b),'chunk_path':[{'type':hex(t),'offset':a,'size':n} for t,a,n in here],'version':ver,'texture_slots':names,'extension_hex':d.hex()})
  if t in {0x10,0x1a,0xf,8,7,6,0x14,0xe,3}:walk(b,a+12,end,here)
  a=end
 assert a==z
with iso.open('rb') as f:
 f.seek(c['iso_offset']);header=f.read(c['header_bytes_read']);assert H(header)==c['header_sha256']
 m=c['members'][0];f.seek(m['iso_offset']);txd=f.read(m['size']);assert H(txd)==bind['texture']['source_asset']['sha256'];t=bind['texture'];native=txd[t['struct_offset']:t['struct_offset']+t['struct_size']];assert H(native)==t['struct_sha256']
 for mip in bind['mips']:assert H(txd[mip['txd_offset']:mip['txd_offset']+mip['size']])==mip['sha256']
 save('source_identity.json',{'container_header_match':True,'member':m,'member_sha256':H(txd),'native_struct_sha256':H(native),'all_eight_mips_match':True,'baseline014_sha256_inherited_not_rehashed':'0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307','whole_iso_rehashed':False})
 for m in c['members']:
  if not m['name'].endswith(('.dff','.txt')):continue
  f.seek(m['iso_offset']);b=f.read(m['size']);memberpins.append(dict(m,sha256=H(b)))
  if m['name'].endswith('.dff'):
   before=len(refs);walk(b,0,len(b),[]);status.append({'member':m['name'],'extension_din_crate_count':len(refs)-before})
  elif m['name']=='din_entity.txt':
   # Preserve source byte offsets; each top-level entity body is brace-balanced.
   for match in re.finditer(rb'\t(C\w+) ([^\r\n]+)\s*\{',b):
    start=match.start();pos=b.index(b'{',start);depth=1;q=pos+1
    while depth:
     depth+=(b[q]==123)-(b[q]==125);q+=1
    block=b[start:q]
    if b'crate' in block.lower() or match.group(2)==b'the_raft':blocks.append({'offset':start,'end':q,'class':match.group(1).decode(),'name':match.group(2).decode(),'text':block.decode('ascii')})
save('material_extensions.json',refs);save('bounded_dinosaur_scan.json',status);save('entity_blocks.json',blocks);save('member_pins.json',memberpins)
inv=J('work/graphics_text_population_003/level_texture_inventory.json');save('same_name_txd_inventory.json',[x for x in inv if x['name']=='din_crate'])
b=(R/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 return next(s[3]+v-s[1] for s in ss if s[1]<=v<s[1]+s[4])
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);ev=[]
for a,z in [(0x194e70,0x194ecc),(0x195110,0x1952cf),(0x1952d0,0x1953f2),(0x195010,0x195070),(0x19e7f0,0x19e818),(0x1f00a0,0x1f00de),(0x1efeb0,0x1efef2),(0x1947a0,0x194914),(0x194914,0x194930),(0x1efd20,0x1efdb0)]:
 raw=b[off(a):off(z)];ev.append({'va':hex(a),'end':hex(z),'file_offset':off(a),'sha256':H(raw),'raw_hex':raw.hex(),'disassembly':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(raw,a)]})
save('disassembly_evidence.json',ev);after={p:H((R/p).read_bytes()) for p in inputs};assert pins==after;save('input_pins_after.json',after)
print('references',len(refs),'DFF',len(status),'models',sorted(set(r['member'] for r in refs)),'entity blocks',[(x['class'],x['name']) for x in blocks]);print('same name',len([x for x in inv if x['name']=='din_crate']))

