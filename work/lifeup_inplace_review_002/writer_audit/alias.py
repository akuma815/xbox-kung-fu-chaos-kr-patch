exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
print(dump(0xaa4b0,0xaa630))
