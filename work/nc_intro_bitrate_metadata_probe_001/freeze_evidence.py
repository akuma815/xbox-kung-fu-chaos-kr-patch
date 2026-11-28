import pathlib,sys,json,struct,hashlib,capstone
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_bitrate_metadata_probe_001';sys.path.insert(0,str(P/'work/video_subtitle_path_001'));from trace import b,off,va
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);rr=[]
for name,a,z in [('wmv2_ext_header',0x2902cf,0x290373),('picture_header',0x290edc,0x2912a8),('wmv2_tag_selection',0x293bc2,0x293c41),('ext_header_dispatch',0x28bb6f,0x28bbe3)]:
 raw=b[off(a):off(a)+z-a];ii=list(cs.disasm(raw,a));assert sum(i.size for i in ii)==len(raw);rr.append(dict(name=name,va=hex(a),end=hex(z),file_offset=off(a),bytes=raw.hex(),sha256=hashlib.sha256(raw).hexdigest(),instructions=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ii]))
hits=[];needle=struct.pack('<I',0x2b13bc);p=0
while (p:=b.find(needle,p))>=0:
 try:v=hex(va(p))
 except StopIteration:v=None
 hits.append(dict(file_offset=p,operand_va=v));p+=1
(O/'native_bitrate_evidence.json').write_text(json.dumps(dict(source_xbe_sha256=hashlib.sha256(b).hexdigest(),ranges=rr,global_address_literal_occurrences=hits,note='Literal occurrence scan is not a proof against indirect or alias-based accesses. Bounded instruction trace only.'),indent=2),'utf-8');print(hits)
