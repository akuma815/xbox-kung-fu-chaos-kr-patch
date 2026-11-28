"""Independent source-byte/context checker and in-memory adversarial fixtures.

Does not import the producer. Never mutates source files or published context.
"""
from pathlib import Path
import argparse,copy,hashlib,json,re,struct
import capstone
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent.parent
def sha(x):return hashlib.sha256(x).hexdigest()
def require(x,why):
 if not x:raise ValueError(why)
def validate(d):
 require(d['source_only'] and not d['runtime_verified'] and d['new_korean_drafts']==0,'claim boundary')
 cat=json.loads((ROOT/d['frozen_catalog']['path']).read_bytes());selected={r['id'] for r in cat['records']}
 require(len(selected)==753 and d['frozen_catalog']['records']==753,'frozen denominator')
 en=json.loads((ROOT/'workspace/text/source/global_en_strings.json').read_bytes())['records'];source={r['key']:r for r in en}
 exact=set(k for k in source if k.startswith(('STAT_','CHAMP_CLOSE_','IDS_STORY_SCORE_')))
 exact.update('IDS_C_RESULTS_LIFE_STAR IDS_STARS_OUT_OF IDS_PERCENTAGE IDS_SUB_MULTISTAT IDS_B_STATS_TITLE IDS_VARIETY_FAIL_LEVEL IDS_VARIETY_WIN_LEVEL IDS_INSTRUCT_TITLE IDS_SUDDEN_DEATH_TITLE IDS_CHAMP_INTRO_TITLE IDS_CHAMP_INTRO IDS_STORY_RES_BUTTON_FIN IDS_STORY_RES_SUBTITLE_FIN NC_TRAINING_FAILURE'.split())
 exact={k for k in exact if 'global_en:'+k not in selected}
 require(len(exact)==70 and {e['key'] for e in d['entries']}==exact and len(d['entries'])==70,'exact target population')
 require(d['scope']['total']==70 and d['scope']['stats']==46 and d['scope']['other']==14,'scope counts')
 cache={}
 def read(p):
  if p not in cache:cache[p]=(ROOT/p).read_bytes()
  return cache[p]
 for p,g in d['inputs'].items():require(sha(read(p))==g['sha256'] and len(read(p))==g['size'],'source guard:'+p)
 for e in d['entries']:
  require(e['source_record']==source[e['key']],'canonical source record')
  require(e['new_translation'] is None and not e['human_approved'] and not e['selected_for_build'] and not e['runtime_verified'],'entry state')
  require(set(e['languages'])=={'en','fr','de'},'language coverage')
  for l,r in e['languages'].items():
   raw=bytes.fromhex(r['raw_line_hex']);src=read(r['source_path']);a=r['line_offset']
   require(raw==src[a:a+r['line_size']] and len(raw)==r['line_size'] and sha(raw)==r['raw_line_sha256'],'raw row identity')
   require((r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le')==raw,'raw row parse')
   require(r['key']==e['key'] and r['id']==f'global_{l}:'+e['key'],'language identity')
 for f in d['full_functional_screens']:
  bb=read(f['path']);require(bytes.fromhex(f['raw_hex'])==bb and f['text']==bb.decode('cp1252'),'FES source')
  for tag in f['tags']:
   b=bytes.fromhex(tag['raw_hex']);require(bb[tag['byte_offset']:tag['byte_offset']+len(b)]==b,'FES attribute source')
 require(len(d['full_functional_screens'])==141,'functional screen scope')
 x=read('extracted/disc/default.xbe');base=struct.unpack_from('<I',x,0x104)[0];cnt,table=struct.unpack_from('<II',x,0x11c)
 ss=[struct.unpack_from('<9I',x,table-base+56*i) for i in range(cnt)]
 def offset(v,n):
  hits=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]];require(n>0 and len(hits)==1,'mapped source range');s=hits[0];return s[3]+v-s[1]
 dis=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 for r in d['bounded_disassembly']:
  b=bytes.fromhex(r['raw_hex']);v=int(r['va'],16);o=offset(v,len(b))
  require(o==r['file_offset'] and x[o:o+len(b)]==b and sha(b)==r['sha256'],'bounded raw bytes')
  ii=list(dis.disasm(b,v));require(sum(i.size for i in ii)==len(b),'whole instruction range')
  require([dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]==r['instructions'],'fresh instruction agreement')
 expected={str(i+1):'IDS_STORY_SCORE_'+s for i,s in enumerate(['ONE','TWO','THREE','FOUR','FIVE'])}
 require(d['film_rating_mapping']==expected,'film meaning mapping')
 cb=['MINUS_TWO','MINUS_TWO','MINUS_ONE','NONE','ONE','TWO'];require(d['closing_bonus_mapping']=={str(i):'CHAMP_CLOSE_'+s for i,s in enumerate(cb)},'life mapping')
 require(d['forest_denominator_resolution']['field']=='StarFive' and d['forest_denominator_resolution']['value']==25 and d['forest_denominator_resolution']['field_offset']=='0xc8','denominator property')
 for g in d['source_disc_slices']:
  p=ROOT/g['path'];require(p.stat().st_size==g['file_size'],'disc size')
  with p.open('rb') as f:f.seek(g['offset']);bb=f.read(g['size'])
  require(sha(bb)==g['sha256'],'objects source slice')
  f=d['forest_denominator_resolution']['source_configuration'];raw=bytes.fromhex(f['raw_hex']);require(bb[f['byte_offset']:f['byte_offset']+len(raw)]==raw,'forest source block')
 for k in ['IDS_INSTRUCT_TITLE','IDS_C_RESULTS_LIFE_STAR']:
  require(not d['literal_XBE_key_evidence'][k] and not any(k in f['target_keys'] for f in d['full_FES_scan']),'unresolved key remains unlinked')
 require({r['text'] for r in d['stat_key_table']}=={k for k in exact if k.startswith('STAT_')},'stat table coverage')
 require(d['value_semantics']['snapshot']['static_only'] is True,'value source claim')
 for l,ss in d['source_fontstyles'].items():
  fs={s['name']:s['font'] for s in ss}
  require(fs['STYLE_SINGLE_STAT_HEADER']=='FONT_ORNATE' and fs['STYLE_STAT_SINGLE_RESULT']=='FONT_ORNATE' and fs['STYLE_STATISTIC']=='FONT_NUMBER','font separation')
 return True

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');a=ap.parse_args()
 d=json.loads((HERE/'context.json').read_bytes());validate(d);tests=[dict(name='independent_original_validation',status='PASS')]
 fixtures=[
 ('missing_record',lambda x:x['entries'].pop()),
 ('wrong_target_id',lambda x:x['entries'][0].update(key='IDS_STORY_SCORE1')),
 ('scope_denominator',lambda x:x['scope'].update(total=69)),
 ('source_hash_mutation',lambda x:x['inputs']['extracted/disc/default.xbe'].update(sha256='0'*64)),
 ('source_value_mutation',lambda x:x['entries'][0]['languages']['en'].update(raw_value='Different')),
 ('source_offset_mutation',lambda x:x['entries'][0]['languages']['fr'].update(line_offset=0)),
 ('source_missing_language',lambda x:x['entries'][0]['languages'].pop('de')),
 ('unauthorized_draft_selection',lambda x:x['entries'][0].update(selected_for_build=True)),
 ('runtime_overclaim',lambda x:x.update(runtime_verified=True)),
 ('film_mapping_reversal',lambda x:x['film_rating_mapping'].update({'1':'IDS_STORY_SCORE_FIVE'})),
 ('zero_stars_wrong_lives',lambda x:x['closing_bonus_mapping'].update({'0':'CHAMP_CLOSE_NONE'})),
 ('denominator_guessed_attempts',lambda x:x['forest_denominator_resolution'].update(field='Attempts')),
 ('denominator_wrong_template_value',lambda x:x['forest_denominator_resolution'].update(value=9)),
 ('disassembly_byte_mutation',lambda x:x['bounded_disassembly'][0].update(raw_hex='00'+x['bounded_disassembly'][0]['raw_hex'][2:])),
 ('disassembly_instruction_mutation',lambda x:x['bounded_disassembly'][0]['instructions'][0].update(mnemonic='nop')),
 ('truncated_disassembly_range',lambda x:x['bounded_disassembly'][0].update(raw_hex=x['bounded_disassembly'][0]['raw_hex'][:-2])),
 ('FES_text_mutation',lambda x:x['full_functional_screens'][0].update(text='different')),
 ('invented_missing_key_route',lambda x:x['literal_XBE_key_evidence']['IDS_INSTRUCT_TITLE'].append({'va':'0x1234'})),
 ('label_numeric_font_conflation',lambda x:next(s for s in x['source_fontstyles']['en'] if s['name']=='STYLE_SINGLE_STAT_HEADER').update(font='FONT_NUMBER')),
 ]
 for name,fn in fixtures:
  v=copy.deepcopy(d);fn(v)
  try:validate(v)
  except (ValueError,AssertionError,KeyError):tests.append(dict(name=name,status='PASS',expected='reject'))
  else:raise AssertionError('bad fixture accepted:'+name)
 # Keep numeric helpers external to the context producer and source-bound.
 vals=d['value_semantics']['snapshot']['rows'];fmt={r['key']:r['format_type'] for r in vals}
 require(fmt['STAT_WOODEN_MAN_PERCENTAGE']==0 and fmt['STAT_STUNTMEN_ACCURACY']==2 and fmt['STAT_STAR_RATING']==5,'format distinction')
 tests.append(dict(name='independent_format_type_distinctions',status='PASS'))
 result=dict(status='PASS',checks=len(tests),tests=tests,source_preserved=True,source_only=True,negative_fixtures_mutated_in_memory_only=True,context_sha256=sha((HERE/'context.json').read_bytes()),check_script_sha256=sha(Path(__file__).read_bytes()),producer_imported=False)
 raw=(json.dumps(result,indent=2)+'\n').encode()
 out=HERE/'verification.json'
 if a.write:
  with out.open('xb') as f:f.write(raw)
 else:require(out.read_bytes()==raw,'verification report reproduction')
 print(raw.decode())
if __name__=='__main__':main()
