from pathlib import Path
W=Path(__file__).parent
exec((W/'probe.py').read_text().split('strings=[]')[0])
rows=json.loads((R/'work/graphics_text_consumer_routes_001/text_instructions.json').read_text());print([r for r in rows if 1045620<=r[0]<=1045750]);print([r for r in rows if 0x1efd20<=r[0]<0x1efda0])
print([r for r in rows if 0x160440<=r[0]<0x16045d])
