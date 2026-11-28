import pathlib,json,struct,uuid,hashlib
O=pathlib.Path('work/nc_intro_microsoft_tail_dummy_002');B=pathlib.Path('work/nc_intro_microsoft_wmv_candidate_001');out={}
for key,p in [('baseline',B/'nc_intro_microsoft_wmv8.wmv'),('tail7',O/'nc_intro_microsoft_wmv8_tail7.wmv')]:
 b=p.read_bytes();pos=30;rows=[]
 for i in range(struct.unpack_from('<I',b,24)[0]):
  guid=str(uuid.UUID(bytes_le=b[pos:pos+16]));size=struct.unpack_from('<Q',b,pos+16)[0]
  if guid=='b7dc0791-a9b7-11cf-8ee6-00c00c205365':
   ds=struct.unpack_from('<I',b,pos+64)[0];typ=str(uuid.UUID(bytes_le=b[pos+24:pos+40]));data=b[pos+78:pos+78+ds];rows.append({'type':typ,'type_data_hex':data.hex()})
   if typ=='bc19efc0-5b4d-11cf-a8fd-00805f5c442b':assert struct.unpack_from('<H',data,25)[0]==24 and struct.unpack_from('<I',data,31)[0]==706560 and data[-4:].hex()=='eee8be00'
  pos+=size
 out[key]=rows
assert out['baseline']==out['tail7'];(O/'container_type_data_verification.json').write_text(json.dumps(out,indent=2),encoding='utf-8');r=json.loads((O/'verification.json').read_text(encoding='utf-8'));print([(p['pts'],p['duration'],p['hex']) for p in r['packet_schedule'] if p['type']=='video'][-7:])
