import json, hashlib
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
p='workspace/text/translation/hud_feedback_authored_001.json'
b=(R/p).read_bytes(); assert H(b)=='29927b6f266e0a562a67913e33bdd3becf3ceac2d9f9f7286cda9a93a08ea931'
a=json.loads(b); txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
assert H(txd)==a['entries'][0]['source_asset']['sha256']
comp=json.loads((R/'work/remaining_translation_inventory_001/global_en_graphics_comparison_73.json').read_text(encoding='utf8'))
proof=json.loads((R/'work/remaining_translation_inventory_001/baseline_proof.json').read_text(encoding='utf8'))['009']
with (R/proof['iso']).open('rb') as f:
 f.seek(proof['direct_read_group_offset']); group=f.read(proof['direct_read_group_size'])
assert H(group)==proof['direct_read_group_sha256']
current=(R/'work/integrated_development_image_009/global_en.txd').read_bytes()
assert H(current)==proof['txd_sha256']; assert group.count(current)==1
actual=['GOOD KILL!','AMAZING KILL!!!','SO BORING!','YOU COOL!!','DONKEY!']
rows=[]
for e,s in zip(a['entries'],actual):
 t=e['texture']; raw=txd[t['struct_offset']:t['struct_offset']+t['struct_size']]
 assert H(raw)==t['struct_sha256']
 pn=R/e['source_png']; assert H(pn.read_bytes())==e['source_png_sha256']
 im=Image.open(pn).convert('RGBA'); assert im.size==(256,32); assert H(im.tobytes())==t['rgba_sha256']
 c=next(x for x in comp if x['identity']['name']==e['texture_name'])['native_009']
 cr=current[c['struct_offset']:c['struct_offset']+c['struct_size']]; assert cr==raw
 assert e['draft_text'].count('!')==s.count('!')
 rows.append(dict(id=e['id'],texture_name=e['texture_name'],draft=e['draft_text'],source_visual_transcription=s,prior_transcription=e['source_text_transcription'],punctuation_count=s.count('!'),source_png=e['source_png'],source_png_sha256=e['source_png_sha256'],source_rgba_sha256=t['rgba_sha256'],source_native_sha256=H(raw),current009_native_sha256=H(cr),current009_native_offset=c['struct_offset'],mechanical_identity='PASS',native_size=[256,32],visual_method='Individually viewed exact existing 256x32 PNG, not contact sheet or runtime capture',human_approval=False,selected_for_build=False,distribution_eligible=False,development_rendering_recommendation='WITHHOLD_CONTEXT' if e['texture_name']=='hud_donkey' else 'CONDITIONAL_DEVELOPMENT_ONLY'))
inputs=[p,'work/remaining_translation_inventory_001/global_en_graphics_comparison_73.json','work/remaining_translation_inventory_001/baseline_proof.json','work/remaining_hud_feedback_context_001/REPORT.md','work/remaining_hud_feedback_context_001/evidence.json','work/donkey_runtime_observation_001/REPORT.md','work/lifeup_branch_design_001/REPORT.md','work/ko_kill_semantics_context_001/REPORT.md']
d=dict(input_sha256={x:H((R/x).read_bytes()) for x in inputs},entries=rows,current009_group_sha256=H(group),current009_txd_sha256=H(current),whole_iso_rehashed=False,runtime='NOT_RUN',human_approval=False)
(O/'mechanical_review.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(rows,ensure_ascii=False,indent=2))
