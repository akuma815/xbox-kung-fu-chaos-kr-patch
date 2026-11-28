from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import json,hashlib,numpy as np
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/sunscreen_label_proposal_002'; H=lambda b:hashlib.sha256(b).hexdigest()
old=R/'work/sunscreen_label_proposal_001'; oldpins={p.name:H(p.read_bytes()) for p in old.iterdir() if p.is_file()}
fp=R.parents[1]/'Font/Galmuri7.ttf'; assert H(fp.read_bytes())=='3882bd35066c26b0392cd4963ff9b3c151041dec34adc9d5633d137d1d9b9855'
f=ImageFont.truetype(str(fp),8);ft=TTFont(fp);cmap=ft.getBestCmap();phrases=['선크림','차단지수 15','지수 15','지수'];metrics=[]
sheet=Image.new('RGB',(240,90),(45,45,45));d=ImageDraw.Draw(sheet)
for i,t in enumerate(phrases):
 assert all(ord(c) in cmap for c in t);im=Image.new('1',(128,20));ImageDraw.Draw(im).text((0,0),t,font=f,fill=1);bb=im.getbbox();g=im.crop(bb);g.save(O/f'phrase_{i}_native_mask.png');metrics.append(dict(text=t,ink_bbox=bb,ink_size=g.size,advance=f.getlength(t),pixels=int(np.array(g).sum())));sheet.paste((255,245,210),(2,i*21+3,2+g.width,i*21+3+g.height),g);d.text((90,i*21+2),str(g.size)+' em8',fill='white')
sheet.save(O/'font_native_assessment.png');sheet.resize((960,360),Image.Resampling.NEAREST).save(O/'font_assessment_4x.png')
a=Image.open(old/'source_mip0.png').convert('RGBA'); ar=np.array(a)
# Half-open manually bounded semantic envelopes, not authorized masks.
regions={'sun_and_rays_protect_context':[0,9,64,75],'SUN_CREAM_removal_envelope':[13,75,48,85],'FACTOR_only_removal_envelope':[18,86,48,98],'original15_protect_envelope':[49,88,57,98]}
colours={'sun_and_rays_protect_context':(0,255,255),'SUN_CREAM_removal_envelope':(255,0,255),'FACTOR_only_removal_envelope':(255,80,80),'original15_protect_envelope':(80,255,80)}
over=a.convert('RGB').resize((768,1536),Image.Resampling.NEAREST);od=ImageDraw.Draw(over)
for key,(x0,y0,x1,y1) in regions.items():od.rectangle((x0*12,y0*12,x1*12-1,y1*12-1),outline=colours[key],width=2)
over.crop((96,55*12,60*12,102*12)).save(O/'source_regions_crop_12x.png')
a.crop((8,55,60,102)).resize((624,564),Image.Resampling.NEAREST).save(O/'unannotated_source_crop_12x.png')
# Threshold is evidence of ambiguity, NOT safe cleanup. White/cream cores separate from orange,
# but compressed mixtures and pale background cannot be attributed from colour alone.
env=np.zeros((128,64),dtype=bool)
for k in ['SUN_CREAM_removal_envelope','FACTOR_only_removal_envelope']:
 x0,y0,x1,y1=regions[k];env[y0:y1,x0:x1]=True
core=env&(ar[:,:,0]>=230)&(ar[:,:,1]>=215)&(ar[:,:,2]>=165)
Image.fromarray(env.astype('uint8')*255).save(O/'removal_envelopes_NOT_APPROVED.png');Image.fromarray(core.astype('uint8')*255).save(O/'bright_core_NOT_SAFE_CLEANUP.png')
mark=ar.copy();mark[core,:3]=(255,0,255);Image.fromarray(mark).crop((8,55,60,102)).resize((624,564),Image.Resampling.NEAREST).save(O/'bright_core_overlay_12x.png')
# Grid isolates pixels and shared BC3 blocks around factor/15 boundary.
grid=a.convert('RGB').crop((12,72,60,100)).resize((768,448),Image.Resampling.NEAREST);gd=ImageDraw.Draw(grid)
for x in range(0,49,4):gd.line((x*16,0,x*16,447),fill=(50,120,255))
for y in range(0,29,4):gd.line((0,y*16,767,y*16),fill=(50,120,255))
grid.save(O/'source_bc3_grid_16x.png')
res=dict(status='ALTERNATIVE_WORDING_AND_MASK_ASSESSMENT_ONLY',phrases=metrics,font=dict(path=str(fp),sha256=H(fp.read_bytes()),em=8,render='Pillow mode1, no rescaling, no stroke edits',license=[n.toUnicode() for n in ft['name'].names if n.nameID in (13,14) and n.platformID==3]),regions_half_open=regions,bright_core_threshold={'r_min':230,'g_min':215,'b_min':165,'count':int(core.sum()),'safe_mask':False},old001_files=oldpins,source_rgba_sha256=H(a.tobytes()),selected=False,approved=False,encoded=False,runtime='NOT_RUN')
(O/'assessment.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8');assert all(H((old/p).read_bytes())==v for p,v in oldpins.items());print(json.dumps(metrics,ensure_ascii=True))
