import av,pathlib,json
p=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_subtitles_001');c=av.open(str(p/'source_verified.wmv'));rows=[]
for packet in c.demux():
 if not packet.size:continue
 rows.append({'stream':packet.stream.type,'pts':packet.pts,'dts':packet.dts,'time_base':str(packet.time_base),'pts_seconds':float(packet.pts*packet.time_base) if packet.pts is not None else None,'duration':packet.duration,'size':packet.size,'pos':packet.pos})
c.close();summary={t:{'count':len([r for r in rows if r['stream']==t]),'first':[r for r in rows if r['stream']==t][:2],'last':[r for r in rows if r['stream']==t][-2:]} for t in ['audio','video']};(p/'quality_review_002/packet_times.json').write_text(json.dumps({'summary':summary,'packets':rows},indent=2));print(summary)
