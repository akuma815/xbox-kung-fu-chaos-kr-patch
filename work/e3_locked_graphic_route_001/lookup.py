from pathlib import Path
W=Path(__file__).parent
exec((W/'probe.py').read_text().split('strings=[]')[0])
for a,z in [(0x1f00a0,0x1f0160),(0xff4c0,0xff560),(0x160440,0x1604b1)]:
 t='\n'.join(f'{i.address:08X} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(a):off(z)],a));(W/f'dis_{a:x}.txt').write_text(t);print(t)
