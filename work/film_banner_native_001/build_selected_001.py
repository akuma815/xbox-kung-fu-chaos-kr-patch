import sys,json
sys.dont_write_bytecode=True
from PIL import Image
import pipeline as p
sp=p.R/'work/film_banner_font_001/development_selection_001.json';expected='da62cc089d1e11374152e6d409582f080665b62315a71bb3a9c535a44ac716b2'
p.require(p.H(sp.read_bytes())==expected,'Selection hash');s=json.loads(sp.read_text('utf8'));p.require(p.H((p.R/s['artwork_manifest_path']).read_bytes())==s['artwork_manifest_sha256']=='1fdc6546079ab9dc92ab9dd1480cf985eba33eee3a5ffcfb177b9f910e89e1d8','Artwork manifest hash');p.require(p.H(p.P.read_bytes())==s['source_plan_sha256'],'Source plan hash')
_,_,_,_,assets=p.baseline()
normalized={'alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','assets':{},'parent_selection_path':str(sp.relative_to(p.R)),'parent_selection_sha256':expected,'parent_selection':s}
for a in s['selected_artworks']:
 name=a['name'];im=Image.open(p.R/a['project_path']);im.load();p.require(list(im.size)==a['size'] and p.H(im.tobytes())==a['rgba_sha256'] and a['allowed_envelope']==assets[name]['rect'] and a['stroke_px']==1,'Selected geometry/rgba/1px');normalized['assets'][name]={'path':a['project_path'],'sha256':a['png_sha256']}
p.js(p.O/'normalized_selection_001.json',normalized)
p.build(p.O/'candidate_001',normalized)
