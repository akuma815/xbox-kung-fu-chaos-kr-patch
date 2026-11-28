import pathlib,struct,json,uuid
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_runtime_corruption_001';out={}
for k,f in [('source','work/nc_intro_subtitles_001/source_verified.wmv'),('candidate','work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv')]:
 b=(P/f).read_bytes();hs=struct.unpack_from('<Q',b,16)[0];n=struct.unpack_from('<I',b,24)[0];p=30;r=[]
 for i in range(n):
  guid=str(uuid.UUID(bytes_le=b[p:p+16]));sz=struct.unpack_from('<Q',b,p+16)[0];row=dict(offset=p,guid=guid,size=sz,hex=b[p:p+sz].hex() if sz<500 else None)
  if guid=='b7dc0791-a9b7-11cf-8ee6-00c00c205365':
   ds,es,flags=struct.unpack_from('<IIH',b,p+64);data=b[p+78:p+78+ds];row.update(stream_type=str(uuid.UUID(bytes_le=b[p+24:p+40])),data_size=ds,error_correction_size=es,flags=flags,type_data=data.hex(),error_correction=b[p+78+ds:p+78+ds+es].hex())
   if row['stream_type']=='bc19efc0-5b4d-11cf-a8fd-00805f5c442b':row['video_fields']=dict(zip(['width','height','reserved','format_data_size','biSize','biWidth','biHeight','biPlanes','biBitCount','biCompression','biSizeImage','biXPelsPerMeter','biYPelsPerMeter','biClrUsed','biClrImportant'],struct.unpack('<IIBHIiiHH4sIiiII',data[:51])));row['video_fields']['biCompression']=row['video_fields']['biCompression'].decode()
  r.append(row);p+=sz
 out[k]=r
(O/'asf_headers.json').write_text(json.dumps(out,indent=2),'utf-8')
for k,rs in out.items():
 print(k)
 for r in rs:
  print({x:y for x,y in r.items() if x!='hex'})
