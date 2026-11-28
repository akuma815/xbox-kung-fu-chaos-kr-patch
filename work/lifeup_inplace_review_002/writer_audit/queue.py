exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
for a,z in [(0x2bc943,0x2bca80),(0x1833d0,0x183430),(0x1d1cc0,0x1d1d90)]:print(dump(a,z));print()
