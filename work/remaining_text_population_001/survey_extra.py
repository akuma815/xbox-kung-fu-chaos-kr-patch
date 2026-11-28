import pathlib,json,sys,hashlib,collections,struct,re
sys.dont_write_bytecode=True
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/remaining_text_population_001';sys.path.insert(0,str(P/'workspace/scripts'));from survey_text_populations import parse_metadata
s=json.loads((P/'work/analysis/text_population_survey_001.json').read_text());iv=json.loads((O/'disc_scope.json').read_text());out=[];effects=[]
with (P/s['source']['path']).open('rb') as f:
 for e in iv:
  if e['path'].endswith('.streams'):
   f.seek(e['offset']);pre=f.read(12);n=struct.unpack_from('<I',pre,4)[0];assert n<=16*1024*1024;f.seek(e['offset']);h=f.read(n);start,length=struct.unpack_from('<II',h,4); assert start+length==e['size']; count=struct.unpack_from('<I',h,0x220)[0]; assert 0x22c+28*count<=start; m=[]
   for k in range(count):
    ro=0x22c+28*k; v=struct.unpack_from('<7I',h,ro); ns=ro+v[1]; assert 0x22c+28*count<=ns<start; ne=h.index(b'\0',ns); name=h[ns:ne].decode('ascii'); off=v[2]*2048; assert start<=off and off+v[3]<=e['size']; m.append(dict(name=name,offset=off,size=v[3],record_offset=ro,iso_offset=e['offset']+off))
   out.append(dict(path=e['path'],iso_offset=e['offset'],bytes=e['size'],header_sha256=hashlib.sha256(h).hexdigest(),members=m))
  if e['path'].endswith('.efx'):
   f.seek(e['offset']);b=f.read(e['size']);t=b.decode('ascii');(O/'readers'/e['path'].replace('/','__')).write_text(t,encoding='utf8',newline='');effects.append(dict(path=e['path'],iso_offset=e['offset'],bytes=e['size'],sha256=hashlib.sha256(b).hexdigest(),encoding='ascii',prefix=t[:140]))
(O/'stream_metadata.json').write_text(json.dumps(out,indent=2));(O/'effect_inventory.json').write_text(json.dumps(effects,indent=2));print('STREAMS',len(out),sum(len(x['members']) for x in out),collections.Counter(pathlib.Path(m['name']).suffix for x in out for m in x['members']));print('EFX',len(effects),sum(x['bytes'] for x in effects))
