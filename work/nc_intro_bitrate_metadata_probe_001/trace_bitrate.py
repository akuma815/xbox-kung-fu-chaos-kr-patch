import sys,pathlib,capstone,json,hashlib
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_bitrate_metadata_probe_001';sys.path.insert(0,str(P/'work/video_subtitle_path_001'));from trace import b,off
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);a=0x28bb6f;z=0x293aac;ii=list(cs.disasm(b[off(a):off(a)+z-a],a));hits=[]
for n,i in enumerate(ii):
 if '[esi + 0x20]' in i.op_str or '0x2b13bc]' in i.op_str:
  row={'hit':hex(i.address),'context':[f'{q.address:08x} {q.mnemonic} {q.op_str}' for q in ii[max(0,n-7):n+8]]};hits.append(row);print('\n'.join(row['context']),'\n')
(O/'bitrate_use_exploratory.json').write_text(json.dumps({'range':[hex(a),hex(z)],'last_decoded':hex(ii[-1].address+ii[-1].size),'note':'Linear bounded scan, references may belong to unrelated structures; context determines semantics, no whole-program absence proof','hits':hits},indent=2),'utf-8')
