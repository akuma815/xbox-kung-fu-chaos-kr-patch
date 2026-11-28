import pathlib,json,subprocess
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_burnin_feasibility_001';S=P/'work/nc_intro_subtitles_001/source_verified.wmv';F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];commands={}
for name in ['control','candidate']:
 args=[F,'-hide_banner','-nostdin','-n','-threads','2','-i',str(S)]
 if name=='candidate':args+=['-loop','1','-framerate','30000/1001','-i',str(O/'diagnostic_overlay.png'),'-filter_complex_threads','2','-filter_complex',"[0:v:0][1:v:0]overlay=enable='gte(t,1)*lt(t,3)':shortest=1,format=yuv420p[v]",'-map','0:a:0','-map','[v]']
 else:args+=['-map','0:a:0','-map','0:v:0']
 args+=['-c:v','wmv2','-b:v','1727710','-pix_fmt','yuv420p','-threads','2','-fps_mode','passthrough','-c:a','copy','-map_metadata','0','-packet_size','20480',str(O/(name+'_bitrate.wmv'))];commands[name]=args
 r=subprocess.run(args,capture_output=True,creationflags=0x08000000|0x00004000);(O/(name+'_bitrate_encode.log')).write_bytes(r.stderr);assert r.returncode==0;print(name,(O/(name+'_bitrate.wmv')).stat().st_size)
(O/'encode_bitrate_commands.json').write_text(json.dumps(commands,indent=2))
