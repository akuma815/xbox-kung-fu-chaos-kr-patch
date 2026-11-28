exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
print(dump(0x3a420,0x3a850))
