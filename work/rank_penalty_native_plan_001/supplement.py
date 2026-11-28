from pathlib import Path
import json,hashlib,struct
from PIL import Image
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
# Reuse only read-only filesystem parser definitions, not producer execution.
s=(R/'work/integrated_image_independent_verify_007/verify.py').read_text(encoding='utf8')
ns={'__file__':str(O/'supplement.py')};exec(s[:s.index('req=ck')],ns)
iso=R/'build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso'
entries,_=ns['filesystem'](iso)
assets={}
with iso.open('rb') as f:
 for name in ['default.xbe','global_en.group']:
  e=entries[name];f.seek(e['sector']*2048);assets[name]=f.read(e['size'])
v=read('work/integrated_image_independent_verify_007/verification.json')
for n,b in assets.items(): assert H(b)==next(x['final'] for x in v['file_details'] if x['path']==n)
assert assets['global_en.group']==(R/'work/locked_label_native_codec_001/font_candidate_001/global_en.group').read_bytes()
add=read('work/hud_graphics_consumer_context_addendum_001/evidence.json');base=read('work/hud_graphics_consumer_context_001/context.json')
checked=[]
for e in add['evidence']+list(base['evidence'].values()):
 b=bytes.fromhex(e['raw_hex']);o=e['file_offset'];assert assets['default.xbe'][o:o+len(b)]==b;checked.append(e.get('name',str(o)))
pins=read('work/hud_rank_delay_review_001/fixed_pins.json')['pins']
for p in pins: assert H((R/p['path']).read_bytes())==p['sha256']
review=read('work/hud_rank_delay_review_001/review.json');worklist=read('workspace/text/reports/graphics_wording_worklist_007.json')
rows=[]
for e in review['entries']:
 im=Image.open(R/e['source_png']).convert('RGBA');w,h=im.size;a=im.getchannel('A');unseen={(x,y) for y in range(h) for x in range(w) if a.getpixel((x,y))>0};comps=[]
 while unseen:
  seed=next(iter(unseen));unseen.remove(seed);todo=[seed];c=[]
  while todo:
   q=todo.pop();c.append(q)
   for z in [(q[0]-1,q[1]),(q[0]+1,q[1]),(q[0],q[1]-1),(q[0],q[1]+1)]:
    if z in unseen:unseen.remove(z);todo.append(z)
  comps.append({'count':len(c),'bbox':[min(x for x,y in c),min(y for x,y in c),max(x for x,y in c)+1,max(y for x,y in c)+1],'blocks':sorted({(y//4)*(w//4)+x//4 for x,y in c})})
 comps.sort(key=lambda x:-x['count'])
 rows.append({'name':e['texture_name'],'wording':e['reviewed_draft_text'],'png_sha256':H((R/e['source_png']).read_bytes()),'rgba_sha256':H(im.tobytes()),'nonzero_alpha_components_4_connected':comps,'alpha_ascii_rows':[''.join('#' if a.getpixel((x,y))>=128 else '+' if a.getpixel((x,y)) else '.' for x in range(w)) for y in range(h)],'semantic_segmentation':'None adopted. Alpha connected components are not numeral/suffix masks. Exact shared-block semantic classification remains unresolved.'})
result={'ISO007_path':str(iso.relative_to(R)),'ISO007_whole_hash_inherited':v['hashes']['final'],'whole_iso_rehashed':False,'fresh_named_file_reads':{n:{'entry':entries[n],'sha256':H(b),'size':len(b)} for n,b in assets.items()},'source_consumer_slices_equal_selected_xbe':checked,'fixed_prior_pins_checked':len(pins),'wording_worklist_sha256':H((R/'workspace/text/reports/graphics_wording_worklist_007.json').read_bytes()),'rows':rows,'claim':'Static source/current identity and geometry only. No artwork, native changes, product build or runtime.'}
with (O/'supplement.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps({'slices_bound':len(checked),'components':[(r['name'],[(c['count'],c['bbox']) for c in r['nonzero_alpha_components_4_connected'][:6]]) for r in rows]},indent=2))
