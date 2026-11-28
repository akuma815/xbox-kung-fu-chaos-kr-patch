from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Quarantine bounds are NOT text erasure masks. All source pixels remain protected.
regions=[{'id':'billboard_director','source_review_rect':[84,0,173,10],'barrier':'Small white credit over textured sky; source halo/background separation unresolved.'},{'id':'billboard_lucy','source_review_rect':[8,12,88,26],'barrier':'Yellow credit and dark shadow over patterned sky, not a flat fill.'},{'id':'billboard_chop','source_review_rect':[178,12,252,27],'barrier':'Yellow credit and dark shadow over patterned sky.'},{'id':'billboard_title','source_review_rect':[66,8,174,113],'barrier':'Irregular multi-line title; its rectangular envelope includes portrait silhouettes, bright contours and textured sky. Source text/shadow segmentation unapproved.'},{'id':'billboard_tagline','source_review_rect':[42,111,215,125],'barrier':'Yellow letters/halo cross left clothing, central art and right clothing/white outline. Source portrait/background below letters is not recoverable from this flattened image.'}]
protected=[{'id':'left_portrait_and_clothing','review_rect':[0,39,109,128]},{'id':'right_portraits_and_clothing','review_rect':[161,29,256,128]},{'id':'red_emblem','review_rect':[166,85,188,105]},{'id':'sky_and_panel_edges','review_rect':[0,0,256,128]}]
Image.new('L',(256,128),255).save(O/'protected_all_pixels.png');Image.new('L',(256,128),0).save(O/'authorized_cleanup_empty.png')
mask=Image.new('L',(256,128));d=ImageDraw.Draw(mask)
for r in regions:
 x0,y0,x1,y1=r['source_review_rect'];d.rectangle((x0,y0,x1-1,y1-1),fill=255)
mask.save(O/'review_quarantine_not_edit_mask.png')
(O/'protection_plan.json').write_text(json.dumps(dict(coordinates='Half-open source pixel rectangles [x0,y0,x1,y1]. Conservative review bounds, not exact glyph masks or permission to erase.',source_blocks=regions,protected_art=protected,cleanup_allowed_pixels=0,precise_glyph_segmentation=False,unknown_background='Any later reconstruction beneath source lettering is synthetic, never authentic recovery.',human_art_approval=False,runtime=False,native_output=False),indent=2),encoding='utf8')
(O/'artifact_manifest.json').write_text(json.dumps({str(p.relative_to(O)):H(p) for p in O.rglob('*') if p.is_file() and p.name!='artifact_manifest.json' and '__pycache__' not in p.parts},indent=2),encoding='utf8')
