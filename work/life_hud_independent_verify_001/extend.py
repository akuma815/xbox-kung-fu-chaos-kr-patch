from pathlib import Path
p=Path(__file__).with_name('verify.py');s=p.read_text('utf8').replace('(1100,10*120)','(1600,10*120)').replace('j*365+5','j*530+5')
s=s.replace("ck(len(actualblocks)==13091", "ck((P/'noop_001/global_en.txd').read_bytes()==bt and (P/'noop_001/global_en.group').read_bytes()==bj,'retained no-op exact')\nck(len(actualblocks)==13091")
s=s.replace("# Independent negative controls; never mutate frozen files.",'''# Actual XBE section mapping and fresh style/caller evidence.
import capstone
baseva=struct.unpack_from('<I',xbe,0x104)[0];ns,table=struct.unpack_from('<II',xbe,0x11c);sections=[]
for i in range(ns):
 flags,va,vs,off,rawsize=struct.unpack_from('<5I',xbe,table-baseva+i*56);sections.append((va,vs,off,rawsize))
def va_read(addr,n):
 for va,vs,off,rawsize in sections:
  if va<=addr and addr+n<=va+rawsize:return xbe[off+addr-va:off+addr-va+n]
 raise ValueError('VA unmapped')
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);dis=[]
for sl in js(F/'popup_source_slices.json'):
 addr=int(sl['start'],16);raw=va_read(addr,len(bytes.fromhex(sl['bytes'])));ck(raw.hex()==sl['bytes'] and H(raw)==sl['sha256'],'fresh popup source slice');dis.extend(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(raw,addr))
(O/'popup_actual_disassembly.txt').write_text('\\n'.join(dis),encoding='utf8')
ck(va_read(0x198592,2)==b'\\x6a\\x02' and va_read(0x1985bd,4)==b'\\x6a\\x00\\x6a\\x00','LAST style2 versus numeric0 caller')
ck(struct.unpack('<I',va_read(0x17e13c+2*4,4))[0]==0x17dca4,'style2 update jump')
ck(struct.unpack('<f',va_read(0x30ab40,4))[0]==32 and struct.unpack('<f',va_read(0x30ab3c,4))[0]==16,'style2 constants 32/16')
ck(va_read(0x17dca4,38).hex()=='d9059ca93000899e50010000d8642404899e54010000d9c0dec9d80d40ab3000d8053cab3000d95424'[:76],'style2 quadratic code')
# Independent negative controls; never mutate frozen files.''')
s=s.replace("ck(before==",'''reject('stale before bytes',lambda:ck(bytes([plan['writes'][0]['block']%256])*16==bytes.fromhex(plan['writes'][0]['before_hex']),'stale source'))
reject('duplicate overlapping writers',lambda:ck(len(set((w['writer'],w['block']) for w in plan['writes']+[plan['writes'][0]]))==len(plan['writes'])+1,'overlap'))
reject('mask enlargement',lambda:ck([0,0,512,64]==allowed['hud_1extra_life'][4],'mask'))
ck(before==''')
p.write_text(s,encoding='utf8')
