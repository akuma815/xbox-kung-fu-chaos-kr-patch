import sys,pathlib,capstone
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');sys.path.insert(0,str(P/'work/video_subtitle_path_001'));from trace import b,off
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);a=0x28c134;z=0x28e000;ii=list(cs.disasm(b[off(a):off(a)+z-a],a))
for n,i in enumerate(ii):
 if i.mnemonic=='mov' and '+ 0x20]' in i.op_str and i.op_str.split(',')[0].endswith('0x20]'):
  print('\nHIT')
  for q in ii[max(0,n-7):n+5]:print(hex(q.address),q.mnemonic,q.op_str)
