import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent
for s in ['01','02']:
 d=json.loads((O/(s+'_decode_map.json')).read_text()); print(s,'packets',len(d['packets']),'last',d['packets'][-2:],'frames',len(d['native_frames']),'last',d['native_frames'][-1], 'chunks',d['wave_chunks'])
