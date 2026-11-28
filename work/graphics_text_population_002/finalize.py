import json,hashlib
from pathlib import Path
O=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\graphics_text_population_002')
r=json.loads((O/'visual_reviews.json').read_text(encoding='utf8'));m=json.loads((O/'mip0_analysis.json').read_text(encoding='utf8'));t=json.loads((O/'textures.json').read_text(encoding='utf8'))
for x in r:
 if x['asset_index']==50 and x['texture_ordinal'] in [16,49,156]:
  x['review_method']+='; individual native-resolution PNG also viewed'
  x['transcription']={16:'Book page has text-like marks; no reliable transcription',49:'危',156:'$100,000'}[x['texture_ordinal']]
for x in m:
 n=x['texture_ordinal'];r.append(dict(asset_index=53,texture_ordinal=n,name=x['name'],png=x['analysis_mip0_png'],source_struct_sha256=x['struct_sha256'],review_method='Actual mip0 contact sheet viewed; exact length-prefixed block bounds for every mip validated, lower mip pixels not reviewed',population_status='unresolved',consumer_status='unresolved',visual_class='pixel_text_environment' if n in [76,80,90] else 'no_obvious_text_at_contact_sheet_scale',transcription={76:'RIP',80:'Clapperboard has small handwritten marks; transcription unresolved',90:'GM'}.get(n)))
for ai,txt in [(79,'Ein Problem mit der verwendeten Disc ist aufgetreten.\nMöglicherweise ist sie verschmutzt oder beschädigt.'),(81,'Le disque utilisé présente une anomalie.\nIl est peut-être sale ou endommagé.')]:
 for x in [z for z in t if z['asset_index']==ai]:r.append(dict(asset_index=ai,texture_ordinal=x['texture_ordinal'],name=x['name'],png=x['png'],source_struct_sha256=x['struct_sha256'],review_method='Actual loader regional contact sheet viewed',population_status='unresolved',consumer_status='unresolved',visual_class='pixel_text_error' if x['texture_ordinal']==1 else ('pixel_text_logo' if x['texture_ordinal']==2 else 'no_obvious_text_at_contact_sheet_scale'),transcription=txt if x['texture_ordinal']==1 else ('Kung Fu CHAOS [TM]' if x['texture_ordinal']==2 else None)))
(O/'visual_reviews.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf8')
print(len(r))

