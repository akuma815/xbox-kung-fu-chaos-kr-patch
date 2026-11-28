import sys,pathlib,json,hashlib,subprocess
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_burnin_feasibility_001';S=P/'work/nc_intro_subtitles_001/source_verified.wmv'; F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
fontpath=pathlib.Path(r'C:\Windows\Fonts\malgunbd.ttf');text='라이트!';ft=TTFont(fontpath); cmap=ft.getBestCmap();assert all(ord(c) in cmap for c in text)
im=Image.new('RGBA',(640,368));d=ImageDraw.Draw(im);font=ImageFont.truetype(str(fontpath),32);box=d.textbbox((0,0),text,font=font,stroke_width=2);w=box[2]-box[0];x=(640-w)//2-box[0];y=321-box[3];d.text((x,y),text,font=font,fill='white',stroke_width=2,stroke_fill='black');actual=im.getbbox();assert actual[0]>=32 and actual[2]<=608 and actual[1]>=18 and actual[3]<=342
im.save(O/'diagnostic_overlay.png')
(O/'caption_design.json').write_text(json.dumps({'text':text,'purpose':'ARTIFICIAL diagnostic only, not dialogue aligned','active_interval_seconds':[1,3],'half_open':True,'font':str(fontpath),'font_sha256':hashlib.sha256(fontpath.read_bytes()).hexdigest(),'font_size':32,'rgba_bounds':actual,'source_frame':[640,368],'adopted_safe_view':[32,18,608,342],'display_y_bounds':[actual[1]*360/368,actual[3]*360/368],'missing_glyphs':[]},ensure_ascii=False,indent=2),encoding='utf8')
commands={}
for name in ['control','candidate']:
 args=[F,'-hide_banner','-nostdin','-n','-threads','2','-i',str(S)]
 if name=='candidate':args+=['-loop','1','-framerate','30000/1001','-i',str(O/'diagnostic_overlay.png'),'-filter_complex_threads','2','-filter_complex',"[0:v:0][1:v:0]overlay=enable='gte(t,1)*lt(t,3)':shortest=1,format=yuv420p[v]",'-map','[v]']
 else:args+=['-map','0:v:0']
 args+=['-map','0:a:0','-c:v','wmv2','-q:v','2','-pix_fmt','yuv420p','-threads','2','-fps_mode','passthrough','-c:a','copy','-map_metadata','0',str(O/(name+'.wmv'))]
 commands[name]=args
 r=subprocess.run(args,capture_output=True,creationflags=0x08000000|0x00004000);(O/(name+'_encode.log')).write_bytes(r.stderr);assert r.returncode==0,(name,r.stderr[-1500:]);print(name,(O/(name+'.wmv')).stat().st_size)
(O/'encode_commands.json').write_text(json.dumps(commands,indent=2))
