"""Independent source/parser and structural review. All candidates remain in memory.
Default/--check is read-only; --write exclusively creates three review outputs.
No producer imports, source/canonical edits, asset outputs or automatic semantic choices.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REL=HERE.relative_to(ROOT).as_posix()
PKG='work/epilogue_rewards_package_001'
AUTH='workspace/text/translation/epilogue_rewards_authored_002.json'
CTX='work/epilogue_reward_context_001/context.json'
SRC='workspace/text/source/global_en_strings.json'
CAT='workspace/text/reports/draft_worklist_013.json'
ADDED=['IDS_PAYOFF_EXPLAIN','IDS_LOCK_TYPE_BIO','IDS_LOCK_TYPE_PAYOFF','IDS_LOCK_TYPE_CHARACTER']
RELEASE_FLAGS=['human_approval','wording_approved','layout_approved','presentation_approved','selected_for_build','selected_for_product_build','selected_for_development_build','selected_for_release_build','distribution_eligible','runtime_verified','glyph_coverage_verified','layout_verified']

def require(ok,why):
 if not ok: raise ValueError(why)
def digest(data):return hashlib.sha256(data).hexdigest()
def file_hash(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def encode(obj):return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def pairs(items):
 d={}
 for k,v in items:
  require(k not in d,'Duplicate JSON member: '+k);d[k]=v
 return d
def load(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'),object_pairs_hook=pairs)
def parse(raw,language='en'):
 require(raw[:2]==b'\xff\xfe','UTF16LE BOM missing')
 text=raw[2:].decode('utf-16-le'); pos=2; rows=[]; keys=set(); physical=[]
 for line in text.splitlines(keepends=True):
  encoded=line.encode('utf-16-le');physical.append(encoded)
  m=re.fullmatch(r'([A-Za-z0-9_]+)(\s*=\s*")(.*)("\r?\n?)',line)
  if m:
   key=m[1];require(key not in keys,'Duplicate source key: '+key);keys.add(key)
   rows.append(dict(id='global_'+language+':'+key,key=key,line_offset=pos,line_size=len(encoded),raw_line_hex=encoded.hex(),raw_value=m[3],prefix=m[1]+m[2],suffix=m[4]))
  else:require('=' not in line,'Unparsed keyed source line')
  pos+=len(encoded)
 require(pos==len(raw) and b'\xff\xfe'+b''.join(physical)==raw,'Parser physical bytes lost')
 return rows

def controls(text):
 parts=text.split('\\n')
 return dict(tokens=re.findall(r'\\.|<[^>]*>',text),digits=re.findall(r'\d+(?:\.\d+)?',text),quotes=text.count('"'),
  segment_quotes=[p.count('"') for p in parts],segment_count=len(parts),blank_indices=[i for i,p in enumerate(parts) if p==''],
  leading=[len(p)-len(p.lstrip(' ')) for p in parts],trailing=[len(p)-len(p.rstrip(' ')) for p in parts],nbsp=[p.count('\xa0') for p in parts])
def check_text(source,target):
 require(isinstance(target,str) and bool(target),'Empty or invalid draft text')
 require(not any(ord(c)<32 or c in '\u0085\u2028\u2029' for c in target),'Physical control or line separator')
 target.encode('utf-16-le')
 require(controls(source)==controls(target),'Protected token/digit/quote/blank/space difference')
 require(target.count('\\')==target.count('\\n'),'Unknown slash sequence')
 require(not any(c in target for c in '{}<>%'),'Unexpected markup')
 return controls(target)

def entry_map(entries):
 require(len(entries)==64,'Expected exactly64 authored entries')
 require(all(set(e)=={'id','draft_text'} for e in entries),'Unexpected authored entry fields')
 ids=[e['id'] for e in entries];require(len(set(ids))==64,'Duplicate authored ID')
 return {e['id']:e['draft_text'] for e in entries}
def validate_draft(draft,authored):
 require(draft['entries']==authored['entries'],'Packaged prose differs from authoring002')
 for flag in RELEASE_FLAGS:require(draft[flag] is False,'Unauthorized draft state: '+flag)
 require(draft['independent_review_completed'] is False,'Frozen package review state changed')
 return entry_map(draft['entries'])

def compose(raw,rows,proposals):
 result=bytearray();cursor=0
 for row in rows:
  start=row['line_offset'];end=start+row['line_size'];require(start>=cursor,'Overlapping source rows')
  result.extend(raw[cursor:start])
  result.extend((row['prefix']+proposals[row['id']]+row['suffix']).encode('utf-16-le') if row['id'] in proposals else raw[start:end])
  cursor=end
 result.extend(raw[cursor:]);return bytes(result)

def validate_guards():
 guards=load(REL+'/preservation_guards.json')
 for path,g in guards.items():
  p=ROOT/path;require(p.stat().st_size==g['size'] and file_hash(p)==g['sha256'],'Preserved input changed: '+path)
 return len(guards)

def build():
 binds=load(REL+'/bindings.json')
 for path,pin in binds['files'].items():require(file_hash(ROOT/path)==pin,'Review binding drift: '+path)
 guarded=validate_guards()
 auth,ctx,source,cat,draft,pkg=[load(p) for p in [AUTH,CTX,SRC,CAT,PKG+'/draft.json',PKG+'/context.json']]
 proposals=validate_draft(draft,auth); expected={r['id'] for r in ctx['records']}|{'global_en:'+k for k in ADDED}
 require(set(proposals)==expected and len(ctx['records'])==60,'60+4 scope mismatch')
 require(auth['human_approval'] is False and auth['selected_for_build'] is False,'Authored state promotion')
 require(pkg['exact_authored_input']==auth and pkg['exact_source_context']==ctx,'Packaged context altered')
 require(pkg['authored_order']==[e['id'] for e in auth['entries']],'Authored order changed')
 for flag in RELEASE_FLAGS:require(pkg[flag] is False,'Unauthorized package state: '+flag)
 catids=[x['id'] for x in cat['records']]
 require(len(catids)==len(set(catids))==668 and not set(catids)&set(proposals),'Catalog013 overlap/denominator error')
 raw=(ROOT/source['source_path']).read_bytes();require(digest(raw)==source['source_sha256'],'Original INF hash mismatch')
 rows=parse(raw);require(rows==source['records'] and len(rows)==1115,'Independent source parser differs from ledger')
 byid={r['id']:r for r in rows};source_index={r['id']:i for i,r in enumerate(rows)}
 joined={r['key']:r for r in ctx['records']+ctx['existing_context_records']}
 languages={}
 for lang in ['en','fr','de']:
  path=ctx['source_table_files'][lang]['path'];data=(ROOT/path).read_bytes();parsed=parse(data,lang)
  require(len(parsed)==1115,'Multilingual source count mismatch');languages[lang]={r['key']:r for r in parsed}
 checks={}
 for ident,text in proposals.items():
  checks[ident]=check_text(byid[ident]['raw_value'],text)
  for lang in ['en','fr','de']:
   record=joined[byid[ident]['key']]['languages'][lang];actual=languages[lang][record['key']]
   for k,v in actual.items():require(record[k]==v,'Same-disc source mismatch '+ident+' '+lang+' '+k)
 require(len(pkg['entries'])==64,'Package review row count changed')
 for entry in pkg['entries']:
  ident=entry['id'];require(entry['exact_authored_text']==proposals[ident] and entry['source_record']==byid[ident],'Package entry mismatch: '+ident)
  require(entry['source_record_index']==source_index[ident],'Package source index changed')
  for flag in RELEASE_FLAGS:require(entry[flag] is False,'Package entry unauthorized state')
 require(pkg['physical_source_order']==[r['id'] for r in rows if r['id'] in proposals],'Package physical order changed')
 complete_rows={lang:0 for lang in ['en','fr','de']}
 require(len(ctx['whole_current_biographies'])==9,'Nine biographies required')
 for bio in ctx['whole_current_biographies']:
  for lang,asset in bio['source_languages'].items():
   data=(ROOT/asset['path']).read_bytes();require(data.hex()==asset['raw_hex'] and digest(data)==asset['sha256'],'Complete biography source changed')
   require(len(data)==asset['size'],'Biography size changed');complete_rows[lang]+=asset['physical_row_count']
  prior=bio['biography_catalog_reference'];require(load(prior['draft_path'])==bio['current_complete_biography_draft'],'Current complete Korean biography changed')
 require(complete_rows=={'en':434,'fr':450,'de':446},'Whole biography row counts changed')
 current={r['id']:r for r in cat['records']};refcount=0
 for row in ctx['existing_context_records']:
  prior=row.get('existing_catalog_entry')
  if prior:
   require(current[prior['id']]['draft_text']==prior['draft_text'] and current[prior['id']]['wording_id']==prior['wording_id'],'Current name/menu/level reference drift')
   refcount+=1
 noop=compose(raw,rows,{})
 require(noop==raw and parse(noop)==rows,'All1115 no-op roundtrip differs')
 candidate=compose(raw,rows,proposals); reparsed=parse(candidate)
 require(len(reparsed)==1115 and [r['id'] for r in reparsed]==[r['id'] for r in rows],'Candidate source sequence/count changed')
 untouched=0
 for old,new in zip(rows,reparsed):
  if old['id'] in proposals:
   require(new['raw_value']==proposals[old['id']] and new['prefix']==old['prefix'] and new['suffix']==old['suffix'],'Candidate selected framing/prose changed')
  else:
   require(new['raw_line_hex']==old['raw_line_hex'],'Untouched source row changed');untouched+=1
 require(untouched==1051,'Untouched denominator changed')
 require(digest(candidate)==pkg['checks']['simulation_sha256'],'Independent candidate differs from producer result')
 negatives=[]
 def rejected(name,fn):
  try:fn()
  except (ValueError,KeyError,UnicodeError):negatives.append(name);return
  raise ValueError('Negative test accepted: '+name)
 rejected('duplicate_json_member',lambda:json.loads('{"x":1,"x":2}',object_pairs_hook=pairs))
 rejected('missing_authored_entry',lambda:entry_map(auth['entries'][:-1]))
 duplicate=copy.deepcopy(auth['entries']);duplicate[-1]=copy.deepcopy(duplicate[0]);rejected('duplicate_authored_id',lambda:entry_map(duplicate))
 def altered(ident,target):return lambda:check_text(byid[ident]['raw_value'],target)
 for name,key,target in [
  ('lost_intro_trailing_space','IDS_ISLAND_INTRO',proposals['global_en:IDS_ISLAND_INTRO'].rstrip()),
  ('lost_candi_leading_space','IDS_ISLAND_OUTRO_CANDI',proposals['global_en:IDS_ISLAND_OUTRO_CANDI'].replace('\\n ','\\n')),
  ('lost_captain_internal_quote','IDS_ISLAND_OUTRO_CAPTAIN',proposals['global_en:IDS_ISLAND_OUTRO_CAPTAIN'].replace('"','',1)),
  ('lost_monkey_terminal_segment','IDS_ISLAND_OUTRO_MONKEY',proposals['global_en:IDS_ISLAND_OUTRO_MONKEY'][:-2]),
  ('lost_blank_paragraph','IDS_ISLAND_OUTRO_NINJA',proposals['global_en:IDS_ISLAND_OUTRO_NINJA'].replace('\\n\\n','\\n',1)),
  ('candi_digits_changed','IDS_ISLAND_OUTRO_CANDI',proposals['global_en:IDS_ISLAND_OUTRO_CANDI'].replace('245','244')),
  ('wrong_captain_star_count','LOCK_CHARACTER_CAPTAIN',proposals['global_en:LOCK_CHARACTER_CAPTAIN'].replace('4','5')),
  ('raw_linefeed_instead_of_escape','IDS_ISLAND_OUTRO_MASTER',proposals['global_en:IDS_ISLAND_OUTRO_MASTER'].replace('\\n','\n',1)),
  ('introduced_control','IDS_ISLAND_INTRO',proposals['global_en:IDS_ISLAND_INTRO']+'\\x'),
  ('introduced_scale','IDS_SPECIAL_TITLE','<0.8>'+proposals['global_en:IDS_SPECIAL_TITLE'])]:rejected(name,altered('global_en:'+key,target))
 changed=copy.deepcopy(draft);changed['entries'][0]['draft_text']+='!';rejected('packaged_prose_change',lambda:validate_draft(changed,auth))
 promoted=copy.deepcopy(draft);promoted['human_approval']=True;rejected('approval_promotion',lambda:validate_draft(promoted,auth))
 duplicated=raw+bytes.fromhex(rows[0]['raw_line_hex']);rejected('duplicate_source_key',lambda:parse(duplicated))
 findings=load(REL+'/semantic_findings.json');require({r['id'] for r in findings['per_unit_observations']}==set(proposals),'Manual review does not cover exactly64')
 require(not findings['confirmed_semantic_errors'],'Review requires a reported error disposition')
 numeric_line_changes=[]
 for ident in proposals:
  before=[re.findall(r'\d+',p) for p in byid[ident]['raw_value'].split('\\n')];after=[re.findall(r'\d+',p) for p in proposals[ident].split('\\n')]
  if before!=after:numeric_line_changes.append(dict(id=ident,source_segment_digits=before,draft_segment_digits=after,classification='Descriptive placement difference; global order exact. No proved per-line numeric constraint.'))
 verification=dict(schema_version=1,status='PASS',implementation='Independent stdlib parser/checker; no package/context producer imported',
  source_records=1115,selected_rows=64,untouched_source_rows=1051,catalog013_rows=668,catalog_overlap=0,hypothetical_disjoint_union=732,catalog_changed=False,
  source_noop_exact=True,candidate_full_reparse_exact=True,candidate_size=len(candidate),candidate_sha256=digest(candidate),candidate_never_written=True,
  selected_multilingual_rows=192,whole_biography_assets=27,whole_biography_physical_rows=complete_rows,current_reference_bindings_checked=refcount,
  protected_newline_tokens=sum(c['tokens'].count('\\n') for c in checks.values()),protected_ascii_quotes=sum(c['quotes'] for c in checks.values()),
  terminal_empty_records=sum(proposals[i].endswith('\\n') for i in proposals),preserved_files_rehashed=guarded,
  original_iso_sha256='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',iso003_sha256='e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf',
  negative_tests_passed=len(negatives),negative_tests=negatives,numeric_segment_placement_observations=numeric_line_changes,
  artifact_outputs=['verification.json','review.json','review.md'],INF_emitted=False,JAM_emitted=False,XBE_emitted=False,font_emitted=False,ISO_emitted=False,
  UI_or_emulator_used=False,runtime_verified=False,human_approved_rows=0,release_eligible_rows=0)
 report=dict(schema_version=1,review_id='epilogue-rewards-independent-review-001',status='independently_reviewed_draft_needs_human_judgment',
  frozen_package_bindings={p:h for p,h in binds['files'].items() if p.startswith(PKG+'/')},authored_binding=dict(path=AUTH,sha256=file_hash(ROOT/AUTH)),
  context_binding=dict(path=CTX,sha256=file_hash(ROOT/CTX)),checker_binding=dict(path=REL+'/review_checks.py',sha256=file_hash(HERE/'review_checks.py')),
  findings_binding=dict(path=REL+'/semantic_findings.json',sha256=file_hash(HERE/'semantic_findings.json')),independent_semantic_review_completed=True,
  mechanical_verification=verification,confirmed_semantic_errors=findings['confirmed_semantic_errors'],open_human_judgments=findings['open_human_judgments'],
  per_unit_review=[dict(**r,source_text=byid[r['id']]['raw_value'],exact_reviewed_draft=proposals[r['id']],source_line_sha256=digest(bytes.fromhex(byid[r['id']]['raw_line_hex'])),
   draft_utf8_sha256=digest(proposals[r['id']].encode('utf-8'))) for r in findings['per_unit_observations']],
  source_consumer_limits=[
   'BIO requires completion of the actor\'s three miniseries episodes. PAYOFF requires the final Ninja Challenge scene at five stars as that actor. Miniseries per-episode win requirements remain template-specific.',
   'Candi/SPANKY accepts at least three stars on level5/scene2; Captain accepts at least four on level6/scene0. Shao and actor PAYOFF use five stars on level6/scene2. These do not authorize adding absent thresholds to source lock sentences.',
   'Source no-op and candidate tests are byte/parser checks, not game execution. Exact source frames, identities, CRLF, control tokens, spaces, quotes and numeric sequences are retained.',
   'The later UNLOCK registration adjunct corrects the generic subtitle dispatch citation to 0x14F769..0x14F781 for inspected unlockgeneric.fes. The shared getter0x145FC0 indexes the success-string table; the four NC example strings remain outside this64.',
   'Configured countdowns, coordinates and font style references do not prove rendered Korean fit, glyph supply, screen timing, parser tolerance, persistence or normal-play reachability.'
  ],human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False,all_old_artifacts_unchanged=True,
  limits=findings['limits']+['The frozen package continues to say independent review pending; this separately bound report supersedes that review-stage statement only, without mutating the package or granting approval.'])
 lines=['# Epilogue and rewards: independent review001','',
  '**Result:** 64/64 manually reviewed. No confirmed semantic errors found. 11 human judgment topics remain open. Human approval0; release eligibility0.','',
  '## Exact baseline','',
  '- Authored002: '+report['authored_binding']['sha256'],
  '- Frozen draft: '+binds['files'][PKG+'/draft.json'],
  '- Frozen context: '+binds['files'][PKG+'/context.json'],
  '- Original context60 plus four explicitly selected prelude/category headings. Old authored001 remains untouched and unselected.',
  '- Catalog013 remains668 with zero overlap.732 is a hypothetical disjoint union, not a catalog append or completed-game count.','',
  '## Independent checks','',
  '- Full original1115-row parse and exact no-op roundtrip passed. Candidate exists only in memory and reparses1115 rows; all1051 unselected source rows remain byte-identical.',
  '- All192 selected EN/FR/DE rows and27 complete biography assets checked. Biography physical rows: EN434, FR450, DE446.',
  '- Preserved58 literal newline tokens,2 ASCII internal quotes,2 terminal-empty records, numeric sequence, blank paragraph positions and per-segment edge spaces.',
  '- '+str(guarded)+' guarded files rehashed, including original ISO and ISO003. Canonical ledger, prior drafts, names, menu/level titles and14 saved aliases are unchanged.',
  '- '+str(len(negatives))+' negative tests rejected missing/duplicate scope, malformed framing, altered controls/numbers/quotes/spaces, prose drift and approval promotion.',
  '- MASTER200 and CANDI1/245 line placement differs descriptively from EN. Global digit sequences remain exact; no source/code rule makes those line positions protected.',
  '- No game asset, font or product emitted. No UI/emulator/window/input interaction.','',
  '## Source-context conclusions','',
  '- Miniseries completion unlocks biography; actor-specific Ninja Challenge completion unlocks epilogue. Candi3, Captain4 and final5-star gates remain distinct.',
  '- Complete biographies support the spiritual-noodle, invisibility-school, weapons/children\'s-TV, failed-pop-career, comedy-duo, charity/revenge and wrestling-peace jokes.',
  '- No invented nation/election/hereditary succession, adult-film genre, fundraiser, death or absolute disappearance was found.',
  '- The title 쿵푸 카오스 remains a candidate. The video/title image is unchanged.','',
  '## Open human choices','']
 for item in findings['open_human_judgments']:lines+=['- '+item['id']+' '+item['topic']+': '+item['choice']]
 lines+=['','These are semantic/presentation decisions, not automatically confirmed errors. No draft was rewritten.','',
  '## Per-unit review','']
 for item in report['per_unit_review']:lines+=['- '+item['id']+': '+item['evidence_summary']]
 lines+=['','## Remaining evidence limits','']+['- '+s for s in report['source_consumer_limits']]+['',
  'The frozen package\'s pending-review flags remain untouched. This report records independent review only; human wording approval, glyph coverage, layout and runtime are still pending.','',
  'Reproduce from project root:','',
  'python -B work/epilogue_rewards_review_001/review_checks.py --check','',
  'The checker validates its frozen bindings and guard hashes, recomputes mechanical evidence, and reproduces these recorded semantic findings. It does not automatically reperform semantic judgment. --write creates outputs only if all three are absent.','']
 return {'verification.json':encode(verification),'review.json':encode(report),'review.md':'\n'.join(lines).encode('utf-8')}

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');args=ap.parse_args();require(not(args.write and args.check),'Choose one mode')
 outputs=build()
 if args.write:
  require(all(not(HERE/n).exists() for n in outputs),'Review outputs already exist')
  for n,b in outputs.items():
   with (HERE/n).open('xb') as f:f.write(b)
   require((HERE/n).read_bytes()==b,'Final readback mismatch')
 elif args.check:
  for n,b in outputs.items():require((HERE/n).read_bytes()==b,'Recorded output differs: '+n)
 print(json.dumps(dict(status='PASS',mode='write' if args.write else 'check' if args.check else 'verify',outputs={n:digest(b) for n,b in outputs.items()}),indent=2))
