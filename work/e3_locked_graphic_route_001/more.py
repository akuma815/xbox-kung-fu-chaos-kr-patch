from pathlib import Path
W=Path(__file__).parent
exec((W/'probe.py').read_text().split('strings=[]')[0])
for a,z in [(0x1604a0,0x160650),(0xfe000,0xfe140),(0x19e7f0,0x19e880)]:
 t='\n'.join(f'{i.address:08X} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(a):off(z)],a));(W/f'dis_{a:x}.txt').write_text(t);print(t)
rows=json.loads((R/'work/graphics_text_consumer_routes_001/text_instructions.json').read_text());q=[r for r in rows if 0xfd000<=r[0]<0x1038af and ('ebp,' in r[3] or '0x38d724' in r[3])]; print(q[-25:])
