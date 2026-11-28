from inspect_source import *
reviews=json.loads((R/'work/graphics_text_population_002/visual_reviews.json').read_text(encoding='utf8'))
for r in reviews:
 if r['asset_index']==58 and r.get('transcription'):
  n=r['name']; p=b.find(n.encode()+b'\0'); print(n,repr(r['transcription']),[hex(x) for x in refs(va(p))] if p>=0 else [])
