import pathlib,json,subprocess,re
p=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work');o=p/'nc_intro_subtitles_001';e=json.loads((p/'non_title_subtitle_plan_001/evidence.json').read_text());q=o/'quality_review_002';q.mkdir(exist_ok=True)
cmd=[e['ffmpeg'],'-hide_banner','-nostdin','-threads','2','-i',str(o/'source_verified.wmv'),'-map','0:v:0','-an','-vf','showinfo','-threads','2','-f','null','-']
r=subprocess.run(cmd,capture_output=True,creationflags=0x08000000|0x00004000);(q/'video_decode.log').write_bytes(r.stderr);assert r.returncode==0
log=r.stderr.decode(errors='replace');rows=[]
for line in log.splitlines():
 if 'Parsed_showinfo' not in line or 'pts_time:' not in line:continue
 match=re.search(r'n:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:([^ ]+).*?duration:\s*(\d+)\s+duration_time:([^ ]+)',line)
 if match:rows.append({'frame':int(match[1]),'pts':int(match[2]),'pts_seconds':float(match[3]),'duration':int(match[4]),'duration_seconds':float(match[5])})
(q/'video_frame_times.json').write_text(json.dumps({'command':cmd,'frame_count':len(rows),'first':rows[:2],'last':rows[-2:],'frames':rows},indent=2));print('count',len(rows),'first',rows[:2],'last',rows[-2:])
