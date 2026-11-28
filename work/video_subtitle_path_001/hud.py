from trace import *
print('clock import',hex(u(off(0x2d2d0c))))
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(388517888);ob=f.read(298937)
for name in [b'STYLE_HUD_SUBTITLE',b'STYLE_SUBTITLE']:
 p=ob.find(name);print(p,ob[p-25:p+600].decode('cp1252'))
# precise call windows to factory with push4 in preceding instructions
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for o in range(len(b)-5):
 if b[o]==0xe8:
  try:v=va(o)
  except StopIteration:continue
  if v+5+struct.unpack_from('<i',b,o+1)[0]==0x137fd0 and b'\x6a\x04' in b[o-22:o]:
   print('factory4candidate',hex(v));das(v-32,v+8)
