from pathlib import Path
import sys,hashlib,json,struct,ctypes as C,pefile,capstone
P=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_slice_compatibility_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
R={'media':{},'native':[],'encoder':[]}
files={'source':'nc_intro_subtitles_001/source_verified.wmv','iso015':'nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv','iso016':'nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv'}
for key,f in files.items():
 p=P/'work'/f;c=av.open(str(p));v=c.streams.video[0];extra=v.codec_context.extradata;x=int.from_bytes(extra,'big');packets=[]
 for q in c.demux(v):
  if q.size:packets.append({'index':len(packets),'pts':q.pts,'size':q.size,'key':q.is_keyframe,'head':bytes(q)[:12].hex(),'sha256':hashlib.sha256(bytes(q)).hexdigest()})
 R['media'][key]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'extra':extra.hex(),'fps':x>>27,'nominal_bitrate':(x>>16)&2047,'six_flags':[(x>>i)&1 for i in range(15,9,-1)],'slice_code':(x>>7)&7,'macroblock_rows':(v.height+15)//16,'packet_count':len(packets),'packets':packets};c.close()
sys.path.insert(0,str(P/'work/video_subtitle_path_001'));from trace import b,off
R['native_sha256']=hashlib.sha256(b).hexdigest();cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for name,a,z in [('extra_parser',0x2902cf,0x290373),('row_prediction',0x2906bb,0x290726),('row_decoder',0x2909cb,0x290a17),('slice_height',0x290e6d,0x290edc),('picture_calls_slice',0x290f5a,0x290f98)]:
 raw=b[off(a):off(a)+z-a];ins=list(cs.disasm(raw,a));R['native'].append({'name':name,'va':hex(a),'end':hex(z),'bytes':raw.hex(),'sha256':hashlib.sha256(raw).hexdigest(),'instructions':[f'{i.address:x} {i.mnemonic} {i.op_str}' for i in ins]})
p=Path(r'C:\Windows\System32\wmvxencd.dll');pe=pefile.PE(str(p));R['encoder_path']=str(p);R['encoder_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
for name,a,z in [('constructor_prologue',0xf990,0xfa4b),('processor_count_slice',0x10bcc,0x10cd6),('header_serialization',0xebd0,0xed3b),('slice_height_division',0x13a3e,0x13a63),('geometry_rows',0x19f26,0x19fea)]:
 raw=pe.get_data(a,z-a);ins=list(cs.disasm(raw,0x180000000+a));R['encoder'].append({'name':name,'rva':hex(a),'end_rva':hex(z),'bytes':raw.hex(),'sha256':hashlib.sha256(raw).hexdigest(),'instructions':[f'{i.address:x} {i.mnemonic} {i.op_str}' for i in ins]})
R['getsysteminfo_import']=[{'address':hex(x.address),'name':x.name.decode()} for d in pe.DIRECTORY_ENTRY_IMPORT for x in d.imports if x.name==b'GetSystemInfo']
buf=C.create_string_buffer(48);C.windll.kernel32.GetSystemInfo(C.byref(buf));R['current_GetSystemInfo']={'number_processors':struct.unpack_from('<I',buf.raw,32)[0],'raw':buf.raw.hex()}
(O/'evidence.json').write_text(json.dumps(R,indent=2),'utf-8')
print(json.dumps({k:{x:y for x,y in d.items() if x!='packets'} for k,d in R['media'].items()},indent=2));print(R['current_GetSystemInfo'])


