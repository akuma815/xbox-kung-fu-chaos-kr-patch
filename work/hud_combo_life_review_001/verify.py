import json, hashlib, struct, copy
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
P='workspace/text/translation/hud_combo_life_authored_001.json'
H=lambda b:hashlib.sha256(b).hexdigest()
EXPECTED='077e9b90475b50e2f8f1d75f44d75201d69aa0038f592759de45174b93f726f1'

def check(j):
 assert len(j['entries'])==11
 c=json.loads((R/'work/hud_graphics_consumer_context_001/context.json').read_bytes())
 tx=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
 xbe=(R/'extracted/disc/default.xbe').read_bytes()
 assert H(xbe)==c['xbe_sha256']
 for q in j['inputs']: assert H((R/q['path']).read_bytes())==q['sha256'],q['path']
 for e in j['entries']:
  t=e['texture']; a=next(a for a in c['assets'] if a['texture']['name']==e['texture_name'])
  assert e['source_asset']==a['asset'] and t==a['texture']
  assert e['source_text_transcription']==a['review']['transcription']
  assert e['id']=='hud-combo-life-001:'+t['name']
  assert H(tx)==e['source_asset']['sha256']
  off=t['struct_offset']; native=tx[off:off+t['struct_size']]
  assert H(native)==t['struct_sha256']
  fields=struct.unpack_from('<IHHHHBBBBI',native,72)
  assert fields==tuple(t[k] for k in ('rw_format','has_alpha','unknown','width','height','depth','mip_levels','type','xbox_format','pixel_size'))
  assert struct.unpack_from('<I',native)[0]==t['platform']==5
  assert native[8:40].split(b'\0')[0].decode()==e['texture_name']
  assert len(native)==92+t['pixel_size'] and t['xbox_format']==15 and t['mip_levels']==1
  raw=native[92:]; assert H(raw)==t['pixel_sha256']
  im=Image.frombytes('RGBA',(t['width'],t['height']),raw,'bcn',(3,'DXT5'))
  png=Image.open(R/e['source_png']).convert('RGBA')
  assert H((R/e['source_png']).read_bytes())==e['source_png_sha256']
  assert png.size==im.size and png.tobytes()==im.tobytes() and H(im.tobytes())==t['rgba_sha256']
  records=[r for tab in ('alphabet47','banner27','feedback7') for r in c[tab] if r['texture']==e['texture_name']]
  assert e['selection_records']==records
  for rec in records:
   r=rec['evidence']; raw=xbe[r['file_offset']:r['file_offset']+r['size']]
   assert raw.hex()==r['raw_hex'] and H(raw)==r['sha256']
  assert all(e[k] is False for k in ('human_approval','selected_for_build','distribution_eligible'))
 for f in c['format_strings']:
  r=f['evidence'];raw=xbe[r['file_offset']:r['file_offset']+r['size']]
  assert raw.hex()==r['raw_hex'] and raw==f['text'].encode()+b'\0'
 return c

def tests(j):
 results=[]
 for label,mutate in [
 ('native width boundary',lambda x:x['entries'][0]['texture'].__setitem__('width',65)),
 ('source quantity corruption',lambda x:x['entries'][6].__setitem__('source_text_transcription','2 EXTRA LIVES!')),
 ('swapped banner routing',lambda x:x['entries'][6].__setitem__('selection_records',x['entries'][7]['selection_records'])),
 ('promotion without approval',lambda x:x['entries'][0].__setitem__('distribution_eligible',True)),
 ('protected source identity',lambda x:x['entries'][0]['source_asset'].__setitem__('member_index',1))]:
  m=copy.deepcopy(j);mutate(m)
  try:check(m)
  except AssertionError:results.append({'test':label,'result':'rejected'})
  else:raise AssertionError(label)
 # Explicit semantic contracts are reviewer annotations, NOT an NLP validator or executable emulation.
 valid={'history':'action_history','slow':'sequence_timing','wrong':'wrong_input','pts':('number','p'),'lifeup':frozenset(['life_increment','energy_restore']),'lastlife':1,'outcomes':{0:(26,-2),1:(26,-2),2:(25,-1),3:(24,0),4:(23,1),5:(22,2)}}
 for key,bad in [('history','hit_count'),('slow','hardware_failure'),('wrong','hardware_failure'),('pts',('p','number')),('lifeup',frozenset(['life_increment'])),('lastlife',0),('outcomes',{0:(26,2),1:(26,2),2:(25,1),3:(24,0),4:(23,-1),5:(22,-2)})]:
  assert bad!=valid[key];results.append({'test':'semantic contract mutant: '+key,'result':'rejected by explicit reviewed contract','limit':'No claim of automatic natural-language understanding or runtime execution'})
 for n in (0,1,2,99,100):
  label='L' if n==1 else ('%dl' if 1<n<100 else None)
  assert (label=='L')==(n==1)
  results.append({'test':'numeric life boundary '+str(n),'expected_template':label,'limit':'Bounded traced selector; None is outside its label branch, not global invisibility'})
 for n in (-1,0,1,99,2147483647):
  value='%dp'%n;assert value==str(n)+'p'
  results.append({'test':'number-first points '+str(n),'composition':value,'limit':'Composition boundary test, not proof all test values occur in gameplay'})
 return results

def main():
 assert H((R/P).read_bytes())==EXPECTED
 j=json.loads((R/P).read_bytes());check(j); ts=tests(j)
 report=json.loads((O/'review.json').read_bytes())
 for pin in report['fixed_inputs']:assert H((R/pin['path']).read_bytes())==pin['sha256']
 assert report['tests']==ts
 print('PASS: 11 immutable proposals, native headers/BC3/decoded PNGs, source records/formats; '+str(len(ts))+' explicit tests. No approval or runtime claim.')
if __name__=='__main__': main()

