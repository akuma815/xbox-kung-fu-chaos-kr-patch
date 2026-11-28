exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
print('vtable', [hex(u(off(0x3098d0)+i*4)) for i in range(22)])
print(dump(0x390e0,0x395e0))
