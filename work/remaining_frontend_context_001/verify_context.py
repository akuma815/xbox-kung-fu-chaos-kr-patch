"""Independent context artifact checks plus controlled rejection tests; no source writes."""
from pathlib import Path
import argparse,collections,copy,hashlib,json,re,struct,subprocess,sys
import capstone
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
PIN='bf3e23a0066011299ec5c0f5e8c81003c0eed32f32b905d27990bb21baa26d17'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda x:(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def jr(p):return json.loads((ROOT/p).read_bytes())
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--create',action='store_true');args=ap.parse_args()
 raw=(HERE/'context.json').read_bytes();assert sha(raw)==PIN
 c=json.loads(raw);guards=json.loads((HERE/'source_guards.json').read_bytes())
 assert guards['inputs']==c['inputs'] and guards['source_disc_slices']==c['source_disc_slices']
 source=jr('workspace/text/source/global_en_strings.json');source_order=[r['key'] for r in source['records']]
 source_by={r['key']:r for r in source['records']}
 groups=[{r['id'].split(':',1)[1] for r in jr('workspace/text/reports/draft_worklist_014.json')['records']},set(jr('work/settings_control_context_001/context.json')['scope']['primary_keys_in_source_order']),{r['key'] for r in jr('work/remaining_reward_context_001/context.json')['records']},{r['key'] for r in jr('work/results_statistics_context_001/context.json')['entries']}]
 assert [len(x) for x in groups]==[753,82,93,70]
 for i,a in enumerate(groups):
  for b in groups[i+1:]:assert not a&b
 residual=[k for k in source_order if k not in set().union(*groups)]
 files={}
 for p,g in guards['inputs'].items():
  b=(ROOT/p).read_bytes();assert len(b)==g['size'] and sha(b)==g['sha256'],p
  files[p]=b
 for s in guards['source_disc_slices']:
  f=ROOT/s['path'];assert f.stat().st_size==s['file_size']
  with f.open('rb') as h:h.seek(s['offset']);b=h.read(s['size'])
  assert sha(b)==s['sha256']
 xbe=files['extracted/disc/default.xbe'];u=lambda o:struct.unpack_from('<I',xbe,o)[0]
 secs=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+56*i) for i in range(u(0x11c))]
 def off(v):return next(s[3]+v-s[1] for s in secs if s[1]<=v<s[1]+s[4])
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 def validate(d):
  assert d['source_only'] and not d['new_Korean_authored'] and not d['runtime_verified']
  assert d['scope']['not_whole_game'] is True
  assert d['scope']['keys_in_source_order']==residual
  assert [e['key'] for e in d['entries']]==residual
  assert d['scope']['category_counts']==dict(sorted(collections.Counter(e['category'] for e in d['entries']).items()))
  assert len(d['entries'])==117
  for e in d['entries']:
   assert e['id']=='global_en:'+e['key']
   assert not e['human_approved'] and not e['build_selected'] and not e['runtime_verified'] and e['new_translation'] is None
   assert e['current_catalog014_draft'] is None
   assert e['language_nonempty']=={l:bool(s['raw_value']) for l,s in e['languages'].items()}
   for lang,s in e['languages'].items():
    assert s['key']==e['key'] and s['id']=='global_'+lang+':'+e['key']
    bb=bytes.fromhex(s['raw_line_hex']);f=files[s['source_path']];a=s['line_offset']
    assert f[a:a+s['line_size']]==bb and len(bb)==s['line_size']
    assert sha(bb)==s['raw_line_sha256']
    assert (s['prefix']+s['raw_value']+s['suffix']).encode('utf-16le')==bb
    assert s['literal_newline_segments']==s['raw_value'].split('\\n')
    assert s['controls']==[dict(character_offset=m.start(),token=m[0]) for m in re.finditer(r'\\.|<[^>]*>',s['raw_value'])]
   assert e['languages']['en']['raw_line_hex']==source_by[e['key']]['raw_line_hex']
   if e['category']=='english_empty_hold':assert e['languages']['en']['raw_value']==''
   if e['category']=='save_related_hold':assert e['key'].endswith('_SAVE') or e['key']=='IDS_FC_SAVE_NAME'
   if e['category']=='protected_nonprose':assert e['languages']['en']['raw_value'] in ['<0.8>P1','<0.8>P2','<0.8>P3','<0.8>P4','<0.7>CPU','P1','P2','P3','P4','<0.8>CPU','/','.',':','50000+']
  for f in d['full_functional_screens']:
   bb=bytes.fromhex(f['raw_hex']);assert bb==files[f['path']] and sha(bb)==f['sha256'] and bb.decode('cp1252')==f['text']
   for t in f['tags']:
    bb=bytes.fromhex(t['raw_hex']);assert files[f['path']][t['byte_offset']:t['byte_offset']+len(bb)]==bb and bb.decode('cp1252')==t['text']
  for q in d['bounded_disassembly']:
   bb=bytes.fromhex(q['raw_hex']);v=int(q['va'],16);assert q['file_offset']==off(v) and xbe[off(v):off(v)+len(bb)]==bb and sha(bb)==q['sha256']
   ins=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in md.disasm(bb,v)]
   assert ins==q['instructions'] and sum(len(bytes.fromhex(i['raw_hex'])) for i in ins)==len(bb)
  for k,e in d['literal_XBE_evidence'].items():
   actual=[m.start() for m in re.finditer(re.escape(k.encode()+b'\0'),xbe) if m.start()==0 or xbe[m.start()-1]==0]
   assert [x['file_offset'] for x in e['exact_ascii_NUL']]==actual
   for q in e['exact_ascii_NUL']:
    refs=[m.start() for m in re.finditer(re.escape(struct.pack('<I',int(q['va'],16))),xbe)]
    assert [x['file_offset'] for x in q['pointer_candidates']]==refs
  return True
 assert validate(c)
 tests=[]
 def reject(name,mutate):
  x=copy.deepcopy(c);mutate(x)
  try:validate(x)
  except (AssertionError,KeyError,ValueError):tests.append(dict(name=name,expected='reject',passed=True));return
  raise AssertionError('failed to reject '+name)
 def row(x,k):return next(e for e in x['entries'] if e['key']==k)
 reject('omitted_residual',lambda x:x['entries'].pop())
 reject('duplicate_residual',lambda x:x['entries'].__setitem__(1,copy.deepcopy(x['entries'][0])))
 reject('in_scope_translation_injected',lambda x:row(x,'IDS_UNLOCKED').update(new_translation='Unauthorized drafted text'))
 reject('false_human_approval',lambda x:x['entries'][0].update(human_approved=True))
 reject('false_whole_game_claim',lambda x:x['scope'].update(not_whole_game=False))
 reject('wrong_source_offset',lambda x:x['entries'][0]['languages']['en'].update(line_offset=0))
 reject('changed_action',lambda x:row(x,'IDS_REDNINJA_HINT_SUB')['languages']['en'].update(raw_value='Try Using \\a,\\a,\\f Against This Ninja.'))
 reject('newline_replaced_by_real_LF',lambda x:row(x,'IDS_CONTROL_DISCONNECT_1')['languages']['en'].update(raw_value='Controller 1 has been disconnected.\nPlease reconnect.'))
 reject('scale_changed',lambda x:row(x,'PLAYER_TEAM_ONE')['languages']['en'].update(raw_value='<0.7>Team\\nCrimson'))
 reject('save_name_trailing_space_lost',lambda x:row(x,'IDS_FC_SAVE_NAME')['languages']['en'].update(raw_value='Final Cut'))
 reject('German_backfill_of_English_empty',lambda x:row(x,'IDS_INSTRUCT_COMBAT_STINKY_FREE')['languages']['en'].update(raw_value=row(x,'IDS_INSTRUCT_COMBAT_STINKY_FREE')['languages']['de']['raw_value']))
 reject('warning_source_SCREEN_identity_changed',lambda x:next(f for f in x['full_functional_screens'] if f['path'].endswith('global_en/warnload.fes')).update(text='corrected screen identity'))
 reject('fabricated_disassembly_semantics',lambda x:x['bounded_disassembly'][0]['instructions'][0].update(mnemonic='nop'))
 reject('lost_XBE_reference',lambda x:x['literal_XBE_evidence']['IDS_REDNINJA_HINT_SUB']['exact_ascii_NUL'][0].update(pointer_candidates=[]))
 negative_scope=[]
 # Independent exact partition fixtures exercise collision/unknown/ordering rejection, not the live source.
 def partition(universe,groups,res):
  flat=[k for g in groups for k in g];assert len(flat)==len(set(flat));assert set(flat)<=set(universe)
  assert res==[k for k in universe if k not in flat]
 assert partition(['a','b','c'],[['a'],['b']],['c']) is None
 for name,g,r in [('scope_overlap',[['a'],['a']],['b','c']),('scope_unknown',[['a'],['z']],['b','c']),('scope_wrong_residual',[['a']],['c','b'])]:
  try:partition(['a','b','c'],g,r)
  except AssertionError:negative_scope.append(dict(name=name,passed=True))
  else:raise AssertionError(name)
 empty=[e for e in c['entries'] if e['category']=='english_empty_hold'];assert len(empty)==33
 de_nonempty=[e['key'] for e in empty if e['languages']['de']['raw_value']];assert len(de_nonempty)==19
 assert all(e['languages']['fr']['raw_value']=='' for e in empty)
 for lang in ['en','fr','de']:
  f=next(f for f in c['full_functional_screens'] if f['path']==f'extracted/jam/global_{lang}/warnload.fes')
  assert next(t for t in f['tags'] if t['tag']=='SCREEN')['attributes']['thisscreen']=='warncontrollerall.fes'
  f=next(f for f in c['full_functional_screens'] if f['path']==f'extracted/jam/global_{lang}/confirmdemoquit.fes');opts=[t['attributes'] for t in f['tags'] if t['tag']=='OPTION']
  assert opts[0]['text']=='IDS_CONFIRM_DEMO_QUIT_YES' and opts[0]['command']=='EXIT_DEMO'
  assert opts[1]['text']=='IDS_CONFIRM_DEMO_QUIT_NO' and opts[1]['active']=='true' and opts[1]['backbutton']=='true'
 command_runs=[]
 for command in [[sys.executable,'-B',str(HERE/'build_context.py'),'--check'],[sys.executable,'-B',str(HERE/'warning_trace/analyze.py'),'check'],[sys.executable,'-B',str(HERE/'warning_trace/adjunct_001_analyze.py'),'check']]:
  q=subprocess.run(command,capture_output=True,text=True,encoding='utf-8');assert q.returncode==0,q.stdout+q.stderr
  command_runs.append(dict(script=Path(command[2]).relative_to(ROOT).as_posix(),mode=command[-1],exit_code=q.returncode))
 for p,g in guards['inputs'].items():assert sha((ROOT/p).read_bytes())==g['sha256'],p
 assert sha((HERE/'context.json').read_bytes())==PIN
 report=dict(context_sha256=PIN,status='PASS_source_artifact_only',runtime_verified=False,counts=dict(residual=117,supporting_records=362,full_screens=207,guarded_inputs=len(guards['inputs']),english_empty=33,German_nonempty_among_English_empty=19,all_three_empty=14),positive_artifact_checks=['exact disjoint residual/source order','all351 source language rows raw-byte roundtrip','all source+ISO-slice input guards','all207 full source FES bytes/tags','all own XBE range bytes/disassembly','all117 literal search populations and pointer candidates','preserved source disc-warning identity','declared demo No default','no new translation/approval/build/runtime/whole-game claim'],negative_tests=tests+negative_scope,exact_reproduction=command_runs,release_eligible=False,limits=['No exhaustive consumer closure, Korean authoring/review, render metrics or runtime validation.','Existing source classifications do not declare any residual globally unused.'])
 bb=blob(report);dst=HERE/'verification.json'
 if args.create:
  assert not dst.exists(),'create-only output exists';dst.write_bytes(bb)
 else:assert dst.read_bytes()==bb,'verification report mismatch'
 print(json.dumps(dict(status=report['status'],negative_tests=len(tests)+len(negative_scope),context_sha256=PIN),indent=2))
if __name__=='__main__':main()
