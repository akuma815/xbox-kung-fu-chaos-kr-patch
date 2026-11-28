exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
for a,z in [(0x38a70,0x38d00),(0x14e00,0x14e30),(0x14f20,0x15030),(0x1334e0,0x133520),(0xb02ad,0xb02e3)]:
 print(dump(a,z)); print()
