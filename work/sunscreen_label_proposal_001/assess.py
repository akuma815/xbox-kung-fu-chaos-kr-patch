from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
import json,hashlib,struct
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/sunscreen_label_proposal_001'; H=lambda b:hashlib.sha256(b).hexdigest()
author=R/'workspace/text/translation/environment_graphics_authored_001.json'; entries=[e for e in json.loads(author.read_text(encoding='utf-8'))['entries'] if 'suncream_' in e['id']]; e=entries[0]; z=e['source_asset'];o=e['native_struct_offset']
source=next((R/'original').glob('*.iso')); current=R/'build/poc_integrated_1014_014/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_Dev_014.iso'
with source.open('rb') as f:f.seek(z['iso_offset']); b=f.read(z['size'])
with current.open('rb') as f:f.seek(z['iso_offset']); c=f.read(z['size'])
assert H(b)==z['sha256'] and b==c
assert H(b[o:o+e['native_struct_size']])==e['native_struct_sha256']
q=o+88;mips=[]
for level in range(e['mip_levels']):
 w=max(1,e['dimensions'][0]>>level);h=max(1,e['dimensions'][1]>>level);n=struct.unpack_from('<I',b,q)[0];q+=4;assert n==((w+3)//4)*((h+3)//4)*16
 raw=b[q:q+n];im=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5'));im.save(O/f'source_mip{level}.png');mips.append(dict(level=level,size=[w,h],member_payload_offset=q,iso_payload_offset=z['iso_offset']+q,bytes=n,bc3_sha256=H(raw),rgba_sha256=H(im.tobytes())));q+=n
assert q==o+e['native_struct_size']
im=Image.open(O/'source_mip0.png').convert('RGBA');prior=Image.open(R/e['source_png']).convert('RGBA');assert im.tobytes()==prior.tobytes()
fontpath=Path('C:/Windows/Fonts/malgunbd.ttf');tt=TTFont(fontpath); cmap=tt.getBestCmap();phrases=[x['draft_text'] for x in entries];assert phrases==['선크림','차단지수 15'];assert all(ord(ch) in cmap for t in phrases for ch in t)
metrics=[]; sheet=Image.new('RGB',(400,210),(40,40,40));d=ImageDraw.Draw(sheet)
for i,size in enumerate(range(7,13)):
 f=ImageFont.truetype(str(fontpath),size)
 for j,t in enumerate(phrases):
  box=f.getbbox(t);row=dict(text=t,em_pixels=size,ink_bbox=box,ink_width=box[2]-box[0],ink_height=box[3]-box[1],advance=f.getlength(t));metrics.append(row)
  d.text((5+j*170,5+i*34),f'{size}px: ',fill='white');d.text((50+j*170,5+i*34-box[1]),t,font=f,fill=(255,245,210))
sheet.save(O/'font_fit_native_diagnostic.png');sheet.resize((1200,630),Image.Resampling.NEAREST).save(O/'font_fit_3x_diagnostic.png')
# Source-only spatial annotation, no replacement or clean-background claim.
mask=Image.new('L',im.size);md=ImageDraw.Draw(mask);md.rectangle((13,75,47,84),fill=255);md.rectangle((18,86,56,97),fill=255);mask.save(O/'candidate_text_envelopes_UNAPPROVED.png')
im.crop((10,72,59,100)).resize((588,336),Image.Resampling.NEAREST).save(O/'source_text_crop_12x.png')
fontmeta={str(n.nameID):n.toUnicode() for n in tt['name'].names if n.nameID in (0,1,2,5,13,14)}
pins={str(p.relative_to(R)):H(p.read_bytes()) for p in [author,R/'work/environment_graphics_review_001/REPORT.md',R/'work/environment_graphics_review_001/fixed_input_pins.json',R/'work/graphics_text_population_006/REPORT.md',R/'work/graphics_text_population_006/consumer_hints.json',R/'work/integrated_development_image_014/PACKAGE_FREEZE.json',R/e['source_png']]}
result=dict(status='FIT_ASSESSMENT_NOT_A_PROPOSAL',authored_entries=entries,source_iso=str(source),current014_iso=str(current),current014_recorded_sha256='0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307',full_iso_hash_recomputed=False,source_current014_entire_member_byte_identical=True,source_current014_member_sha256=H(b),native_header_hex=b[o:o+88].hex(),mips=mips,font=dict(path=str(fontpath),sha256=H(fontpath.read_bytes()),metadata=fontmeta,redistributed=False),fit_metrics=metrics,pins=pins,consumer='UNKNOWN',human_approved=False,selected_for_build=False,release_eligible=False,runtime='NOT_RUN')
(O/'evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(metrics,ensure_ascii=True,indent=2));print(json.dumps(fontmeta,ensure_ascii=True))

# Full native scale identity comparison. Left original, right current014; not a proposal.
comparison=Image.new('RGBA',(128,128));comparison.paste(im,(0,0));comparison.paste(prior,(64,0));comparison.save(O/'source_current014_native_comparison.png')
# Verify source bindings are still unchanged at end.
assert all(H((R/p).read_bytes())==v for p,v in pins.items())
