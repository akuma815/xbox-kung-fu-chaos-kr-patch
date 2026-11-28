import pathlib,json,subprocess
O=pathlib.Path(__file__).parent; P=O.parents[1]
ff=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
r=subprocess.run([ff,'-hide_banner','-nostdin','-n','-threads','1','-framerate','1','-i',str(O/'source_still_%02d.png'),'-vf','scale=320:240,tile=3x5','-frames:v','1','-threads','1',str(O/'contact_sheet.png')],capture_output=True,creationflags=0x08004000)
(O/'contact_sheet.log').write_bytes(r.stderr);assert r.returncode==0
