from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/crate_label_proposal_001'
a=json.loads((R/'work/environment_graphics_review_001/authored_input_snapshot.json').read_text(encoding='utf8')); e=[x for x in a['entries'] if x['texture_name']=='din_crate'];assert [x['draft_text'] for x in e]==['파손 주의','취급 주의']
(O/'reviewed_wording_binding.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf8')
s=Image.open(O/'source_mip0.png').convert('RGBA');p=Image.open(O/'proposal_rgba_mip0.png').convert('RGBA');b=Image.open(O/'isolated_bc3_decode_mip0.png').convert('RGBA');m=Image.open(O/'editable_mask_mip0.png');changed=lambda a,c:sum(x!=y for x,y in zip(a.getdata(),c.getdata()));result=dict(source_to_rgba_changed_pixels=changed(s,p),source_to_bc3_changed_pixels=changed(s,b),rgba_to_bc3_changed_pixels=changed(p,b),mip0_mask_pixels=sum(v>0 for v in m.getdata()),source_alpha_extrema=s.getchannel('A').getextrema())
(O/'pixel_metrics.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(result)
