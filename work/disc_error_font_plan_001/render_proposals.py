from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import json,hashlib,io
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;F=R.parent.parent/'Font';H=lambda b:hashlib.sha256(b).hexdigest()
auth=R/'workspace/text/translation/disc_error_authored_001.json';assert H(auth.read_bytes())=='99e0a4d2140dcec85cce9a31aa3c011f1030a4c7456212ba15f94a5059648a01'
a=json.loads(auth.read_text('utf8'));text=a['entries'][0]['draft_text'];assert a['entries'][1]['draft_text']==text
out={'status':'Unselected static development font/layout proposals; fallback PNG geometry only; native sprite consumption unresolved','wording_sha256':H(text.encode()),'authored_sha256':H(auth.read_bytes()),'proposals':[]}
for name,fn,px,ss,pin in [('Galmuri','Galmuri11-Bold.ttf',12,1,'5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf',16,4,'39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 fp=F/fn;assert H(fp.read_bytes())==pin;ft=TTFont(fp);cm=ft.getBestCmap();assert all(ord(c) in cm for c in text if not c.isspace());font=ImageFont.truetype(str(fp),px*ss,layout_engine=ImageFont.Layout.BASIC)
 im=Image.new('RGBA',(512,256),(0,0,0,255));boxes=[]
 for line,cy in zip(text.splitlines(),[119,136]):
  bb=font.getbbox(line);tmp=Image.new('L',(600*ss,50*ss));ImageDraw.Draw(tmp).text((10*ss-bb[0],10*ss-bb[1]),line,font=font,fill=255);tmp=tmp.crop(tmp.getbbox())
  if ss>1:tmp=tmp.resize(((tmp.width+ss-1)//ss,(tmp.height+ss-1)//ss),Image.Resampling.BOX)
  w,h=tmp.size;assert w<=312 and h<=16,(name,w,h);x=(512-w)//2;y=cy-h//2;im.paste((255,255,255,255),(x,y,x+w,y+h),tmp);boxes.append([x,y,x+w,y+h])
 env=[96,108,416,148];outside=im.copy();outside.paste((0,0,0,255),env);assert outside.getextrema()==((0,0),(0,0),(0,0),(255,255));assert im.getchannel('A').getextrema()==(255,255)
 im.save(O/(name+'_proposal_512x256.png'));screen=Image.new('RGBA',(640,480),(0,0,0,255));screen.paste(im,(64,112));screen.save(O/(name+'_fallback_static_640x480.png'))
 mask=Image.new('L',(512,256));ImageDraw.Draw(mask).rectangle((env[0],env[1],env[2]-1,env[3]-1),fill=255);mask.save(O/'proposed_edit_envelope.png')
 out['proposals'].append({'font':name,'file':str(fp),'font_sha256':pin,'font_px':px,'supersample':ss,'fill':'white on opaque black','style':'No HUD outline, tint, gradient or shadow','lines':text.splitlines(),'line_bboxes':boxes,'edit_envelope_half_open':env,'envelope_status':'proposed source-centered body region, not human adopted','png_sha256':H((O/(name+'_proposal_512x256.png')).read_bytes()),'native_encoded':False,'human_approved':False,'selected_for_build':False,'distribution_eligible':False})
(O/'font_proposals.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False,indent=2))


