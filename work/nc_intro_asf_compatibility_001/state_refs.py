import sys,pathlib,capstone,json
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_compatibility_001';sys.path[:0]=[str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'),str(P/'work/video_subtitle_path_001')];from trace import b,off
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.skipdata=True
rows=[]
for i in cs.disasm(b[off(0x285000):off(0x28f000)],0x285000):
 if any(s in i.op_str for s in ['0xa26','0x9f8','0x9f0']):rows.append(f'{i.address:08x} {i.mnemonic} {i.op_str}')
(O/'state_references.json').write_text(json.dumps(rows,indent=2));print('\n'.join(rows))
