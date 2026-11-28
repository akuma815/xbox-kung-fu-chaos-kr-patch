import json,hashlib,struct,copy
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
P='workspace/text/translation/hud_action_score_authored_001.json'
EXPECTED='67d9bc0373fb319948cad997823a7245b16e13c82e3f23975ff1aa0ebc53fc45'
H=lambda b:hashlib.sha256(b).hexdigest()
NAMES='attack heavy trip fast throw kick jumpkick running taunt double triple combo counter spin_attack'.split()
TOKENS=list('mstfTcjridDCIw')
TEXTS=['ATTACK','HEAVY','TRIP','FAST','THROW','KICK','JUMP KICK','RUNNING!!!','TAUNT','DOUBLE','TRIPLE','COMBO','COUNTER','SPIN ATTACK']
FORMATS=['I\n %dp','i\n%dp','%d K C\n%dp','D K\n%dp','d K\n%dp','K\n%dp','S\n%dp','%d k C\n%dp','D k\n%dp','Dw\n%dp','d k\n%dp','dw\n%dp','%c\n%dp']

def check(j):
 c=json.loads((R/'work/hud_graphics_consumer_context_001/context.json').read_bytes())
 tx=(R/'extracted/jam/global_en/global_en.txd').read_bytes();xbe=(R/'extracted/disc/default.xbe').read_bytes()
 assert H(xbe)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 assert H(tx)=='07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
 for q in j['inputs']:assert H((R/q['path']).read_bytes())==q['sha256']
 assert [e['texture_name'] for e in j['entries']]==['hud_'+s for s in NAMES]
 assert all(j[k] is False for k in ['human_approval','selected_for_build','distribution_eligible'])
 base=struct.unpack_from('<I',xbe,0x104)[0];count,headers=struct.unpack_from('<II',xbe,0x11c)
 sections=[struct.unpack_from('<IIIII',xbe,headers-base+i*56) for i in range(count)]
 def offset(va):
  for flags,start,size,raw,rawsize in sections:
   if start<=va<start+rawsize:return raw+va-start
  raise AssertionError('Unmapped source VA')
 def rawcheck(r):
  assert offset(int(r['va'],16))==r['file_offset']
  raw=xbe[r['file_offset']:r['file_offset']+r['size']]
  assert raw.hex()==r['raw_hex'] and H(raw)==r['sha256']
  if 'instructions' in r:
   at=int(r['va'],16);out=b''
   for i in r['instructions']:
    assert int(i['va'],16)==at;data=bytes.fromhex(i['bytes']);out+=data;at+=len(data)
   assert out==raw
  return raw
 for k in ['alphabet_load','alphabet_select','alphabet_layout_draw','popup_two_lines','action_points','kill_points']:
  rawcheck(c['evidence'][k])
 for idx,e in enumerate(j['entries']):
  t=e['texture'];a=next(a for a in c['assets'] if a['texture']['name']==e['texture_name'])
  assert e['id']=='hud-action-score-001:'+e['texture_name']
  assert e['source_asset']==a['asset'] and t==a['texture']
  assert e['source_text_transcription']==TEXTS[idx]==a['review']['transcription']
  off=t['struct_offset'];native=tx[off:off+t['struct_size']]
  assert H(native)==t['struct_sha256'] and len(native)==92+t['pixel_size']
  assert struct.unpack_from('<I',native)[0]==t['platform']==5
  assert native[8:40].split(b'\0')[0].decode()==e['texture_name']
  fields=struct.unpack_from('<IHHHHBBBBI',native,72)
  assert fields==tuple(t[k] for k in ('rw_format','has_alpha','unknown','width','height','depth','mip_levels','type','xbox_format','pixel_size'))
  assert t['xbox_format']==15 and t['mip_levels']==1 and H(native[92:])==t['pixel_sha256']
  im=Image.frombytes('RGBA',(t['width'],t['height']),native[92:],'bcn',(3,'DXT5'))
  png=Image.open(R/e['source_png']).convert('RGBA')
  assert H((R/e['source_png']).read_bytes())==e['source_png_sha256']
  assert im.size==png.size and im.tobytes()==png.tobytes() and H(im.tobytes())==t['rgba_sha256']
  records=[r for r in c['alphabet47'] if r['texture']==e['texture_name']]
  assert e['selection_records']==records and len(records)==1
  r=records[0];raw=rawcheck(r['evidence'])
  assert r['token']==TOKENS[idx] and raw[0]==ord(TOKENS[idx])
  pointer=struct.unpack_from('<I',raw,4)[0];nameoff=offset(pointer)
  assert xbe[nameoff:xbe.index(b'\0',nameoff)].decode()==e['texture_name']
  assert struct.unpack_from('<ff',raw,8)==(r['width_units'],r['height_units'])
  assert r['evidence']['file_offset']==3470312+(r['index']-18)*40
  assert all(e[k] is False for k in ['human_approval','selected_for_build','distribution_eligible'])
 assert [f['text'] for f in j['protected_source_formats']]==FORMATS
 assert j['protected_source_formats']==[f for f in c['format_strings'] if f['text'] in FORMATS]
 for f in j['protected_source_formats']:assert rawcheck(f['evidence'])==f['text'].encode()+b'\0'
 return True

def tests(j):
 out=[]
 changes=[('wrong stable ID',lambda x:x['entries'][0].__setitem__('id','wrong')),('duplicate unit with same count',lambda x:x['entries'].__setitem__(1,copy.deepcopy(x['entries'][0]))),('missing unit',lambda x:x['entries'].pop()),('source transcription',lambda x:x['entries'][0].__setitem__('source_text_transcription','ACTION')),('native width boundary',lambda x:x['entries'][0]['texture'].__setitem__('width',129)),('native source identity',lambda x:x['entries'][0]['source_asset'].__setitem__('member_index',1)),('case-sensitive throw/trip token',lambda x:x['entries'][4]['selection_records'][0].__setitem__('token','t')),('double/triple selector swap',lambda x:x['entries'][9].__setitem__('selection_records',x['entries'][10]['selection_records'])),('score number/PTS role reversal',lambda x:x['protected_source_formats'][0].__setitem__('text','I\n p%d')),('KO/KILL case collapse',lambda x:x['protected_source_formats'][7].__setitem__('text','%d K C\n%dp')),('remove spin multiplicity recipe',lambda x:x['protected_source_formats'].__delitem__(9)),('spin double/triple swap',lambda x:x['protected_source_formats'][11].__setitem__('text','Dw\n%dp')),('promotion without approval',lambda x:x['entries'][0].__setitem__('distribution_eligible',True))]
 for name,fn in changes:
  mutant=copy.deepcopy(j);fn(mutant)
  try:check(mutant)
  except AssertionError:out.append({'test':name,'result':'rejected'})
  else:raise AssertionError('Mutation survived: '+name)
 # Prose is deliberately outside mechanically decidable checks.
 mutant=copy.deepcopy(j);mutant['entries'][0]['draft_text']='의미가 다른 임시 검사 문장';assert check(mutant)
 out.append({'test':'changed prose crosses semantic review boundary','result':'mechanical check passes; exact input pin invalidates reviewed wording; human semantic review required'})
 for n in [-1,0,1,2,3,4,99,2147483647]:
  for token in ['m','s','t','f','w','T','c','j','r']:
   s='%c\n%dp'%(token,n);assert s.split('\n')==[token,str(n)+'p']
  out.append({'test':'score composition boundary '+str(n),'result':'number precedes PTS; action selector unchanged','limit':'Not gameplay reachability or integer-overflow emulation'})
 return out

def main():
 assert H((R/P).read_bytes())==EXPECTED
 j=json.loads((R/P).read_bytes());check(j);ts=tests(j)
 report=json.loads((O/'review.json').read_bytes())
 assert report['tests']==ts
 for q in report['fixed_inputs']:assert H((R/q['path']).read_bytes())==q['sha256']
 print('PASS: 14 immutable proposals; native TXD headers/BC3 pixels and PNG identity; exact XBE selectors, code regions and 13 formats; '+str(len(ts))+' controls. No semantic approval or runtime claim.')
if __name__=='__main__':main()


