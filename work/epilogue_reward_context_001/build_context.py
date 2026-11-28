"""Reproducible source-only epilogue/reward context. No Korean prose or game writes.

--create creates new guards and reports, refusing existing outputs. --check is read-only.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LANGS = ('en', 'fr', 'de')
ACTORS = [
 ('LAM', 'lam', 'MASTER'), ('NINJA', 'nin', 'NINJA'),
 ('CHOP', 'cho', 'CHOP'), ('SPANKY', 'spa', 'CANDI'),
 ('LUCY', 'luc', 'LUCY'), ('CHIKI', 'chi', 'MONKEY'),
 ('CAPTAIN', 'cap', 'CAPTAIN'), ('XUITAN', 'xui', 'XUI'),
 ('ANG_WU', 'ang', 'SHAO')]
ADDED = ['IDS_SPECIAL_TITLE', 'IDS_SPECAIL_BUTTON_BIOS',
 'IDS_SPECIAL_SUBTITLE_BIOS', 'IDS_SPECAIL_BUTTON_PAYOFF',
 'IDS_SPECIAL_SUBTITLE_PAYOFF', 'IDS_BIO_MENU_TITLE']
MENU_UNITS = [
 {'unit': 'main_menu_special_features', 'keys': ['IDS_MAIN_MENU_BUTTON_SPECIAL', 'IDS_MAIN_MENU_SUBTITLE_SPECIAL'], 'scope': 'existing_catalog_context_only'},
 {'unit': 'special_features_title', 'keys': ['IDS_SPECIAL_TITLE'], 'scope': 'new_target'},
 {'unit': 'cast_bios_option', 'keys': ['IDS_SPECAIL_BUTTON_BIOS', 'IDS_SPECIAL_SUBTITLE_BIOS'], 'scope': 'new_target'},
 {'unit': 'cast_bios_screen_title', 'keys': ['IDS_BIO_MENU_TITLE'], 'scope': 'new_target'},
 {'unit': 'island_scenes_option', 'keys': ['IDS_SPECAIL_BUTTON_PAYOFF', 'IDS_SPECIAL_SUBTITLE_PAYOFF'], 'scope': 'new_target'}]
CONTEXT_KEYS = ['IDS_MAIN_MENU_BUTTON_SPECIAL', 'IDS_MAIN_MENU_SUBTITLE_SPECIAL',
 'IDS_MAIN_MENU_BUTTON_STORY', 'IDS_MAIN_MENU_BUTTON_VARIETY',
 'IDS_CHAR_TITLE_SINGLE', 'IDS_BUTTON_SELECT', 'IDS_BUTTON_BACK',
 'IDS_SCIFI_DELETED_TITLE', 'TIT_SCIFI_DELETED_TITLE',
 'IDS_WAREHOUSE_MAIN_TITLE', 'TIT_WAREHOUSE_MAIN_TITLE',
 'IDS_INSTRUCT_NC_WAREHOUSE_DS', 'IDS_PAYOFF_EXPLAIN',
 'IDS_LOCK_TYPE_BIO','IDS_LOCK_TYPE_PAYOFF','IDS_LOCK_TYPE_CHARACTER']
EXCLUDED = [
 'IDS_SPECAIL_BUTTON_TRAILER', 'IDS_SPECIAL_SUBTITLE_TRAILER',
 'IDS_SPECAIL_BUTTON_FIANL_CUT', 'IDS_SPECIAL_SUBTITLE_FINAL_CUT',
 'IDS_SPECAIL_BUTTON_CREDITS', 'IDS_SPECIAL_SUBTITLE_CREDITS',
 'IDS_SPECAIL_BUTTON_DEMO', 'IDS_SPECIAL_SUBTITLE_DEMO',
 'IDS_SPECAIL_BUTTON_ONLINE', 'IDS_SPECIAL_SUBTITLE_ONLINE', 'LOCK_PREVIEWS']
NOTES = {
 'NINJA': {
  'sequence': ['Returns to his home town in Delaware to a hero\'s welcome.', 'Sets up The Ninja Invisibilty School, attracting Ninja wannabes and perverts from around the globe.'],
  'biography_link': 'The biography establishes a ninja enthusiast and kung-fu-film actor. Delaware is supplied by the epilogue, not by the biography\'s zodiac Born field.',
  'cautions': ['Preserve both groups in the punchline. Do not infer a sexual act, a real school or a named Delaware town.', 'Invisibilty is the exact source spelling. No silent English correction is performed.']},
 'MASTER': {
  'sequence': ['Decides to give up his former pursuit and start a themed fast-food chain combining Kung Fu and spiritually-modified noodles.', 'Sho-Yu now has over 200 restaurants around the world.'],
  'biography_link': 'Meditation, spirituality, the meaning of life and Nothingness in the biography supply the ascetic contrast with a worldwide fast-food chain.',
  'cautions': ['Over 200 means more than 200, not exactly 200.', 'Spiritually-modified is the written joke; do not replace it with a confirmed genetic-engineering process.']},
 'LUCY': {
  'sequence': ['Trades her cannon for a mike and hosts a successful children\'s TV show.', 'Promises to return to film once her mail-order bazooka arrives.'],
  'biography_link': 'The biography describes an action-film actor and names Babydoll as her shotgun. The epilogue says cannon, mike and bazooka; it does not rename Babydoll or make these all the same object.',
  'cautions': ['Mike means microphone here, supported by FR micro and DE Mikro, not a person named Mike.', 'Return is a promise conditional on delivery, not an already completed return.', 'The juxtaposition is the joke. No attack on children or her TV audience is stated.']},
 'CANDI': {
  'sequence': ['Leaves film for a pop-music career.', 'Quits after only 1 hit out of 245 singles.', 'Is now rumoured to be filming a series of movies exclusive to a major Dutch network.'],
  'biography_link': 'The biography establishes film, exercise-video and self-help-video work. It does not identify the Dutch network or the films\' genre.',
  'cautions': ['Retain the exact 1/245 contrast and rumour status.', 'An adult-entertainment innuendo may be considered during human adaptation, but the text and FR/DE do not confirm pornography, a specific broadcaster or sexual acts. Do not explicate it as a fact.']},
 'MONKEY': {
  'sequence': ['Becomes president like his father before him.'],
  'biography_link': 'The biography supplies the immortality legend and work in Ting\'s experimental cinema. It does not name a father, a nation or a political office.',
  'cautions': ['Do not name a real president, family, country or dynasty. No specific real-world allusion is established.', 'DE adds an election verb. English only states became president; do not silently import a verified election history.', 'EN and FR end in a literal backslash-n, preserving a terminal empty display segment.']},
 'CHOP': {
  'sequence': ['Chop & Styx form their own comedy duo.', 'Have performed to packed crowds in Germany for a number of years.'],
  'biography_link': 'The paired biography identifies Chop and his son Styx, ages 50 and 2 in that earlier profile, and describes Chop\'s acting career. Both names participate in the epilogue duo.',
  'cautions': ['Do not calculate updated ages or supply an exact duration from a number of years.', 'Do not turn this into a solo career, a touring date or a confirmed German-comedy stereotype.', 'EN and FR end in a literal backslash-n; DE does not. Preserve source-specific differences.']},
 'XUI': {
  'sequence': ['Founds a charity for people who lost a loved one in a deadly circus accident.', 'Invites donations to the Deadly Circus Bloody Revenge Trust.'],
  'biography_link': 'Her biography explicitly says a rival circus\'s midget elephant killed her entire family and pets and that acting finances revenge. Her charity name preserves the unresolved revenge motif under charitable language.',
  'cautions': ['The epilogue expands beneficiaries to all those with such losses. Do not reduce it to compensation solely for Xui.', 'Do not turn the fictional donation line into real charity guidance or invent a recipient address.', 'The exact official-looking trust name is a narrative name, not a technical move label.']},
 'CAPTAIN': {
  'sequence': ['Uses his success to found the Won Ton Organization to fight for "truth, justice and other heroic things."', 'Is currently organizing a Sing-a-Thon to promote peace and understanding in professional wrestling.'],
  'biography_link': 'The biography lists wrestling among his hobbies, himself as the hero of his sole feature, and an advertising slogan about bringing dirt to justice. It does not identify a real organization or charity.',
  'cautions': ['Keep the internal quotation and its deliberately vague final item.', 'Sing-a-Thon is a singing marathon, supported by FR/DE, and is being organized, not completed.', 'The peace/understanding goal is specifically in professional wrestling. Do not generalize it to all world conflict.', 'FR begins with <0.9>; EN does not. This is per-language evidence, not permission to copy its scale into another route.']},
 'SHAO': {
  'sequence': ['Directs an experimental art film in which he runs naked for 2 hours while chased by zombie nurses.', 'The film is banned in 120 countries and never released.', 'He has not been seen in public since.'],
  'biography_link': 'Shao Ting\'s biography describes his Hong Kong filmmaking, and Monkey\'s biography identifies Ting\'s earlier experimental short. The epilogue gives no film title.',
  'cautions': ['Keep 2 hours and 120 countries, the ban and non-release as separate claims. Do not resolve the absurdity by changing never released.', 'Nudity and pursuit are fictional, non-explicit comic events, not a sexual act.', 'Not seen in public does not establish death, total disappearance or imprisonment. DE is broader; retain the English public qualifier.']}}

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(obj): return (json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
def source_keys():
 keys=['LOCK_GAME_BIO','LOCK_GAME_PAYOFF']
 for a,_,_ in ACTORS:
  lock='WU' if a=='ANG_WU' else a
  for family in ('BIO','PAYOFF'):
   keys.extend([f'LOCK_{family}_{lock}', f'LOCK_{family}_{lock}_S'])
 for a in ('CAPTAIN','SPANKY','ANG_WU'):
  keys.extend([f'LOCK_CHARACTER_{a}', f'LOCK_CHARACTER_{a}_S'])
 keys+=['IDS_ISLAND_INTRO']+[f'IDS_ISLAND_OUTRO_{x[2]}' for x in ACTORS]
 assert len(keys)==len(set(keys))==54
 return keys

def utf16_rows(raw):
 assert raw[:2]==b'\xff\xfe'
 rows=[];offset=2
 for order,line in enumerate(raw[2:].decode('utf-16le').splitlines(keepends=True)):
  b=line.encode('utf-16le');assert raw[offset:offset+len(b)]==b
  ending='\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
  txt=line[:-len(ending)] if ending else line
  rows.append(dict(order=order,offset=offset,size=len(b),raw_hex=b.hex(),text=txt,line_ending=ending,
   leading_spaces=len(txt)-len(txt.lstrip(' ')),trailing_spaces=len(txt)-len(txt.rstrip(' '))))
  offset+=len(b)
 assert offset==len(raw)
 return rows

def parse_table(raw, lang):
 records={};rows=utf16_rows(raw)
 for row in rows:
  m=re.fullmatch(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',row['text'])
  if not m: assert row['text']=='[strings]' or not row['text'];continue
  key=m['key'];assert key not in records
  val=m['value'];prefix=m['prefix'];suffix=m['suffix']+row['line_ending']
  assert (prefix+val+suffix).encode('utf-16le').hex()==row['raw_hex']
  parts=val.split('\\n')
  records[key]=dict(id=f'global_{lang}:{key}',key=key,physical_order=row['order'],line_offset=row['offset'],
   line_size=row['size'],raw_line_hex=row['raw_hex'],raw_line_sha256=sha(bytes.fromhex(row['raw_hex'])),
   prefix=prefix,raw_value=val,suffix=suffix,raw_value_hex=val.encode('utf-16le').hex(),
   literal_backslash_n_segments=[dict(index=i,text=t,leading_spaces=len(t)-len(t.lstrip(' ')),trailing_spaces=len(t)-len(t.rstrip(' ')),is_empty=t=='') for i,t in enumerate(parts)],
   literal_backslash_n_count=val.count('\\n'),terminal_empty_segment=val.endswith('\\n'),
   internal_quote_positions=[i for i,c in enumerate(val) if c=='"'],
   lexical_controls=[dict(offset=m.start(),text=m.group()) for m in re.finditer(r'\\.|<[^>]*>',val)],
   numbers=re.findall(r'\d+(?:\.\d+)?',val),utf16_units=len(val.encode('utf-16le'))//2)
 return records

def build():
 inputs={}
 def read(rel):
  rel=str(rel).replace('\\','/');b=(ROOT/rel).read_bytes()
  inputs[rel]=dict(sha256=sha(b),size=len(b));return b
 def jread(rel):return json.loads(read(rel).decode('utf-8-sig'))
 jam=jread('work/analysis/jam_containers.json')
 members={m['extracted_path'].replace('\\','/'):dict(m,container=c['container'],container_sha256=c['sha256']) for c in jam['containers'] for m in c['members']}
 def asset(rel):
  b=read(rel);assert sha(b)==members[rel]['sha256'],rel
  return dict(path=rel,sha256=sha(b),size=len(b),manifest_member=members[rel],raw_hex=b.hex())
 source=jread('workspace/text/source/global_en_strings.json');catalog=jread('workspace/text/reports/draft_worklist_012.json')
 assert source['record_count']==len(source['records'])==1115
 assert catalog['authored_unique_primary_records']==len(catalog['records'])==573
 catalog_ids={x['id'] for x in catalog['records']}
 bykey={x['key']:x for x in source['records']}
 tables={};sources={}
 for lang in LANGS:
  rel=f'extracted/jam/global_{lang}/strings.inf';sources[lang]=asset(rel);tables[lang]=parse_table(bytes.fromhex(sources[lang]['raw_hex']),lang)
  # Full source table raw is retained in the protected file, not redundantly embedded here.
  del sources[lang]['raw_hex']
 for k,r in bykey.items():
  q=tables['en'][k]
  assert q['raw_line_hex']==r['raw_line_hex'] and q['line_offset']==r['line_offset'] and q['raw_value']==r['raw_value']
 packages=[];other_ids=set()
 for name,expected in [('training_lessons',58),('combat_rules_rounds',16),('character_panel',21)]:
  path=f'work/{name}_package_001/draft.json';d=jread(path);ids={x['id'] for x in d['entries']};assert len(ids)==expected
  assert not ids & catalog_ids and not ids & other_ids
  packages.append(dict(path=path,sha256=inputs[path]['sha256'],count=len(ids),status='context_only_existing_draft_not_approval',snapshot=d));other_ids |= ids
 primary=source_keys();selected=set(primary+ADDED);assert len(selected)==60
 assert not {f'global_en:{k}' for k in selected} & (catalog_ids|other_ids)
 ordered=[r['key'] for r in source['records'] if r['key'] in selected];assert len(ordered)==60
 records=[dict(id=f'global_en:{k}',key=k,scope='primary_54' if k in primary else 'added_menu_6',languages={l:tables[l][k] for l in LANGS}) for k in ordered]
 contextkeys=list(CONTEXT_KEYS)
 # Whole current names and poster-title versus technical-label context remain references.
 contextkeys += [f'PLAYER_{a}' for a,_,_ in ACTORS]+[f'IDS_PLAYER_{a}_SHORT' for a,_,_ in ACTORS]
 for r in source['records']:
  if r['key'].startswith('IDS_SC_') or re.fullmatch(r'IDS_.*_(MF|DS)_SAVE',r['key']):contextkeys.append(r['key'])
 contextkeys=list(dict.fromkeys(contextkeys));assert all(k in tables['en'] for k in contextkeys)
 context_records=[dict(key=k,existing_catalog_entry=next((r for r in catalog['records'] if r['id']==f'global_en:{k}'),None),languages={l:tables[l][k] for l in LANGS}) for k in contextkeys]
 bios=jread('workspace/text/reports/biography_worklist_001.json');assert len(bios['profiles'])==9
 profiles=[]
 for actor,code,outro in ACTORS:
  profile=next(x for x in bios['profiles'] if x['source_asset']==f'specialcasttext{code}.inf')
  draft=jread(profile['draft_path']);assert inputs[profile['draft_path']]['sha256']==profile['draft_sha256']
  langs={}
  for lang in LANGS:
   rel=f'extracted/jam/front_end_{lang}/specialcasttext{code}.inf';s=asset(rel);s['physical_rows']=utf16_rows(bytes.fromhex(s['raw_hex']))
   # Reading view only; never a reinsertion representation.
   s['reading_view']='\n'.join(re.sub(r'^\{[^}]*\}','',row['text']) for row in s['physical_rows'])
   s['physical_row_count']=len(s['physical_rows']);s['terminal_CRLF']=bytes.fromhex(s['raw_hex']).endswith(b'\r\x00\n\x00')
   n=0
   for row in reversed(s['physical_rows']):
    if row['text']!='':break
    n+=1
   s['trailing_physical_blank_rows']=n
   s['eof_virtual_empty_split_part']='not_a_physical_row; source ends after delimiter' if s['terminal_CRLF'] else None
   langs[lang]=s
  profiles.append(dict(actor=actor,code=code,outro_key=f'IDS_ISLAND_OUTRO_{outro}',biography_catalog_reference=profile,
   current_complete_biography_draft=draft,current_complete_name_entries=[x for x in context_records if x['key'] in [f'PLAYER_{actor}',f'IDS_PLAYER_{actor}_SHORT']],
   source_languages=langs,narrative_context=NOTES[outro]))
 fes=[]
 fepath=ROOT/'extracted/jam/front_end_en'
 fenames=['mainmenu.fes','specialfeatures.fes','specialcastmenu.fes','payoffcharacter.fes']
 fenames += [p.name for p in fepath.glob('specialcasttext*.fes')]
 for name in fenames:
  rel=f'extracted/jam/front_end_en/{name}';s=asset(rel);txt=bytes.fromhex(s['raw_hex']).decode('latin1');s['source_text']=txt
  s['tags']=[dict(tag=m.group(1),attributes=dict(re.findall(r'(\w+)="([^"]*)"',m.group(2)))) for m in re.finditer(r'<([A-Z]+)\b([^>]*)>',txt)]
  fes.append(s)
 for name in ['pausepayoff.fes','payoffgameoutro.fes','payoffintro.fes','payoffload.fes','payoffoutro.fes','payoffpreoutro.fes']:
  for lang in LANGS:
   rel=f'extracted/jam/global_{lang}/{name}';s=asset(rel);s['source_text']=bytes.fromhex(s['raw_hex']).decode('latin1');fes.append(s)
 mappings=[]
 for actor,code,outro in ACTORS:
  biofes=next(x for x in fes if x['path'].endswith('/specialcastmenu.fes'))
  payoff=next(x for x in fes if x['path'].endswith('/payoffcharacter.fes'))
  options={name:[t for t in src['tags'] if t['tag']=='OPTION' and t['attributes'].get('gamevalue')==f'PLAYER_{actor}'] for name,src in [('bio',biofes),('payoff',payoff)]}
  assert all(len(x)==2 for x in options.values())
  regular=next(t for t in options['bio'] if t['attributes']['gamevalue2']=='PLAYER_OUTFIT_ONE')
  screen=next(x for x in fes if x['path'].endswith('/'+regular['attributes']['nextscreen']))
  scrolly=next(t for t in screen['tags'] if t['tag']=='SCROLLY');assert scrolly['attributes']['textfile']==f'specialcasttext{code}.inf'
  mappings.append(dict(actor=actor,biography_code=code,outro_key=f'IDS_ISLAND_OUTRO_{outro}',menu_options=options,biography_screen=screen['path'],scrolly=scrolly,
   outro_mapping_evidence='consumer_trace companion independently resolves numeric actor slots; key spelling is not the sole mapping evidence'))
 names=jread('workspace/text/translation/character_names_draft_002.json')
 dependencies={}
 for path in [
  'workspace/config/source_profile.json', 'work/analysis/inf_escape_policy_001.json',
  'work/analysis/character_bio_consumer_001.json','work/analysis/character_bio_context_001.json',
  'work/analysis/character_bio_context_002.json','work/analysis/level_save_alias_context_002.json',
  'work/analysis/miniseries_context_001.json','work/analysis/instruction_text_consumer_002.json',
  'work/analysis/ui_font_consumers_001.json','work/analysis/current_reference_consistency_001.json']:
  d=jread(path);dependencies[path]=dict(path=path,sha256=inputs[path]['sha256'])
 # These files are produced independently in the isolated consumer_trace directory.
 tracefiles=[HERE/'consumer_trace'/name for name in ('consumer_evidence.json','consumer_evidence_v002.json')]
 assert all(p.is_file() for p in tracefiles),'consumer_trace JSON must be complete before packaging'
 traces=[]
 xbe=read('extracted/disc/default.xbe');assert sha(xbe)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 for p in tracefiles:
  path=p.relative_to(ROOT).as_posix();d=jread(path);traces.append(dict(path=path,sha256=inputs[path]['sha256'],report=d))
  if 'source_xbe_sha256' in d:assert d['source_xbe_sha256']==sha(xbe)
  for sourcepath,digest in d.get('source_hashes',{}).items():assert sha(read(sourcepath))==digest
  for sourcepath,meta in d.get('sources',{}).items():
   if 'sha256' in meta:assert sha(read(sourcepath))==meta['sha256']
 consumer_doc=read('work/epilogue_reward_context_001/consumer_trace/report_v002.md').decode('utf-8')
 latest=next(t['report'] for t in traces if t['path'].endswith('consumer_evidence_v002.json'))
 assert [(x['actor'],x['outro']) for x in latest['actor_mapping']]==[(a,'IDS_ISLAND_OUTRO_'+o) for a,_,o in ACTORS]
 protected=[k for k in contextkeys if re.fullmatch(r'IDS_.*_(MF|DS)_SAVE',k)]
 assert len(protected)==14
 report=dict(schema_version=1,package_id='epilogue-reward-context-001',purpose='source_context_only_no_new_Korean_prose_or_build_input',
  status=dict(translation_authored=False,human_approval=False,runtime_verified=False,distribution_eligible=False,selected_for_build=False),
  denominator=dict(source_primary_records=1115,existing_catalog_unique=573,existing_new_reviewed=74,existing_pending=21,primary_requested=54,added_menu=6,new_context_targets=60,
   categories={'island_intro_outro':10,'bio_lock_and_success':18,'payoff_lock_and_success':18,'game_bio_payoff_locks':2,'character_lock_and_success':6,'added_menu_labels_descriptions':6},
   source_sequence_keys=ordered,primary_keys=primary,added_keys=ADDED,existing_overlap=0,new_package_overlap=0,biographies_as_context=9,biography_language_assets=27,
   newly_discovered_context_only_rows=4,context_only_keys=['IDS_PAYOFF_EXPLAIN','IDS_LOCK_TYPE_BIO','IDS_LOCK_TYPE_PAYOFF','IDS_LOCK_TYPE_CHARACTER']),
  source_table_files=sources,source_table_record_counts={l:len(tables[l]) for l in LANGS},
  biography_source_physical_rows={l:sum(p['source_languages'][l]['physical_row_count'] for p in profiles) for l in LANGS},
  records=records,complete_menu_units=MENU_UNITS,
  whole_current_biographies=profiles,current_name_draft_context_only=names,actor_mapping=mappings,
  existing_context_records=context_records,existing_new_draft_packages_context_only=packages,
  separate_unselected_special_feature_rows=[dict(key=k,languages={l:tables[l][k] for l in LANGS},reason='not_required_for_epilogue_and_cast_bio_unit; no_unused_claim') for k in EXCLUDED],
  protected_save_aliases=dict(count=14,keys=protected,policy='unchanged; existing persistence compatibility evidence applies; no migration or rewrite'),
  frontend_source_evidence=fes,consumer_reports=traces,current_consumer_summary=consumer_doc,
  consumer_report_authority='report_v002.md supplements and supersedes v001 unresolved predicate/actor-mapping findings; original evidence retained unchanged',dependencies=dependencies,
  semantic_contract=[
   'Narrative text describes fictional performers after the film. No named or spoken narrator is established by the prose alone.',
   'The common intro says Later in the bahamas ... with a trailing space. This caption does not establish that each later career event takes place in the Bahamas.',
   'Read each complete epilogue together with its whole biography and current name references before drafting.',
   'Keep NC completion, character-specific NC completion and miniseries completion distinct. Static consumer evidence is in the companion trace.',
   'LOCK_CHARACTER_SPANKY names Close Encounter singular; LOCK_GAME_CHAMPIONSHIP uses Encounters plural. Do not normalize source bytes.',
   'The referenced level titles are IDS_SCIFI_DELETED_TITLE/TIT_SCIFI_DELETED_TITLE and IDS_WAREHOUSE_MAIN_TITLE/TIT_WAREHOUSE_MAIN_TITLE. Existing Korean titles are candidates, not newly approved terms.',
   'Character-panel poster titles, fictional film titles, and technical move names have different referents. No animation is inferred from text.',
   'All current names, biography prose and 14 save aliases are immutable context; nothing is promoted, merged, renamed or reflowed.',
   'French/German are same-disc supporting evidence. They do not override English or establish Korean approval.',
   'Special Features uses the film-extras framing. Its Cast Bios subtitle calls the fictional actors lonely and underpaid; the Island Scenes subtitle invokes rich-and-famous lifestyles. Do not turn this satire into factual claims about real performers.',
   'IDS_PAYOFF_EXPLAIN precedes the island intro in the configured FES chain and praises the player for passing Shao Ting\'s final test. The literal KUNG FU CHAOS title remains source branding; this context does not approve a Korean title spelling.',
   'Raw source sequences, CRLF, inline escapes, internal quotes, spaces and terminal empty segments remain explicit. Reading views are not insertion inputs.',
   'FES geometry is not a Hangul width budget. No font route is assigned by ID spelling; only proved consumer routes apply.',
   'Absent exact references are unresolved or bounded negative evidence, never proof of unused strings.'],
  unresolved=['Human terminology and narrative wordplay review; target Hangul glyph/width/layout and normal-play runtime checks remain open.',
   'Any open consumer/scene-order questions in the independent trace remain open; source-only context does not replace runtime evidence.'],
  inputs=inputs)
 return report

def make_md(d):
 lines=['# Epilogue, rewards and related Special Features context 001','',
  'Source-only context. No Korean prose was drafted. No UI, emulator, process, focus, input, build, save or canonical-file changes.',
  '', '## Exact scope', '',
  '54 requested rows + 6 complete related menu rows = **60 new context targets**. All are disjoint from catalog012 (573), reviewed new packages (74) and pending character panel (21). The existing 1,115-row primary extraction is unchanged.',
  '', 'The nine complete biography sources are preserved in all three languages: 434 EN physical rows, 450 FR and 446 DE (1,330 total physical rows across 27 assets). These are context, not 1,330 new translation targets.',
  '', 'The added six are: '+', '.join(ADDED)+'. The main-menu Special Features label/description are existing context, not new targets. Trailer, Final Cuts, Credits, Previews and Downloads remain separately listed, not silently included or called unused.',
  '', 'Four additional unselected context rows complete the preceding narrative and reward headings: IDS_PAYOFF_EXPLAIN, IDS_LOCK_TYPE_BIO, IDS_LOCK_TYPE_PAYOFF and IDS_LOCK_TYPE_CHARACTER. They are separate from the 60 new targets and are recommended for a later scope decision, not silently selected.',
  '', '## Source and consumer contract', '']
 lines += ['- '+s for s in d['semantic_contract']]
 lines += ['', '## Consumer evidence', '']
 for x in d['consumer_reports']:lines+=['- '+x['path']+' (SHA-256 '+x['sha256']+'). Full report is embedded in JSON.']
 lines+=['',d['consumer_report_authority'],'',d['current_consumer_summary'],'']
 lines+=['','## Preceding explanation and reward categories (context only)','']
 for r in d['existing_context_records']:
  if r['key'] in d['denominator']['context_only_keys']:
   lines += ['### '+r['key'],'']
   for lang in LANGS:lines += [lang.upper()+': '+r['languages'][lang]['raw_value'],'']
 lines += ['', '## Full logical narratives and review cautions','']
 records={x['key']:x for x in d['records']}
 for p in d['whole_current_biographies']:
  key=p['outro_key'];lines+=['### '+p['actor']+' / '+key,'']
  for lang in LANGS:
   lines += [lang.upper()+' source (literal escapes shown):', '',records[key]['languages'][lang]['raw_value'],'']
  lines+=['Sequence:']+['- '+s for s in p['narrative_context']['sequence']]+['',p['narrative_context']['biography_link'],'']
  lines+=['- '+s for s in p['narrative_context']['cautions']]
  lines+=['','Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):','',p['source_languages']['en']['reading_view'],'']
 lines+=['## Source-order target list','']
 for i,r in enumerate(d['records']):
  lines += [f"### {i+1}. {r['key']} [{r['scope']}]",'']
  for lang in LANGS:lines += [lang.upper()+': '+r['languages'][lang]['raw_value'],'']
 lines+=['','## Verification and limits','','Run `python work/epilogue_reward_context_001/build_context.py --check` and `python work/epilogue_reward_context_001/test_context.py`. Guards pin every consumed source/context file. JSON and Markdown reproduce byte-for-byte. A guard mismatch blocks reuse rather than silently changing the evidence baseline.','',
 'The JSON contains raw EN/FR/DE lines for all targets, source sequence, internal quote positions, literal control tokens, per-segment spaces/numbers/terminal empty segments; complete source bytes and physical rows for 27 biographies; whole nine current biography drafts and names; exact menu option-to-player-to-biography links; and source identity/dependency hashes.', '',
 'This is not a translation draft, product build input, human approval, final layout or runtime observation.']
 return ('\n'.join(lines)+'\n').encode('utf-8')

def validate(d, check_inputs=True):
 assert d['denominator']['new_context_targets']==60
 assert {x['key'] for x in d['records']}==set(source_keys()+ADDED)
 assert len(d['records'])==60
 assert all(value is False for value in d['status'].values())
 assert all(r['scope']==('primary_54' if r['key'] in source_keys() else 'added_menu_6') for r in d['records'])
 assert d['denominator']['existing_overlap']==d['denominator']['new_package_overlap']==0
 original=json.loads((ROOT/'workspace/text/source/global_en_strings.json').read_text(encoding='utf-8'))
 expected_order=[x['key'] for x in original['records'] if x['key'] in set(source_keys()+ADDED)]
 assert [x['key'] for x in d['records']]==expected_order
 for lang in LANGS:
  current=parse_table((ROOT/f'extracted/jam/global_{lang}/strings.inf').read_bytes(),lang)
  for r in d['records']:assert r['languages'][lang]==current[r['key']]
 assert len(d['whole_current_biographies'])==9
 assert d['biography_source_physical_rows']==dict(en=434,fr=450,de=446)
 for p in d['whole_current_biographies']:
  for lang in LANGS:
   a=p['source_languages'][lang];raw=bytes.fromhex(a['raw_hex']);assert sha(raw)==a['sha256']
   assert raw==(ROOT/a['path']).read_bytes()
   assert a['physical_rows']==utf16_rows(raw)
   assert b'\xff\xfe'+b''.join(bytes.fromhex(x['raw_hex']) for x in a['physical_rows'])==raw
  ref=p['biography_catalog_reference'];current=json.loads((ROOT/ref['draft_path']).read_text(encoding='utf-8'))
  assert current==p['current_complete_biography_draft']
 assert len(d['actor_mapping'])==9
 for m in d['actor_mapping']:
  assert m['scrolly']['attributes']['textfile']==f"specialcasttext{m['biography_code']}.inf"
 assert len(d['protected_save_aliases']['keys'])==14
 assert d['current_name_draft_context_only']==json.loads((ROOT/'workspace/text/translation/character_names_draft_002.json').read_text(encoding='utf-8'))
 if check_inputs:
  for path,meta in d['inputs'].items():
   b=(ROOT/path).read_bytes();assert len(b)==meta['size'] and sha(b)==meta['sha256'],path+' input mismatch'
 return True

def main():
 ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--create',action='store_true');g.add_argument('--check',action='store_true');a=ap.parse_args()
 d=build();validate(d);outputs={'context.json':blob(d),'context.md':make_md(d),'source_guards.json':blob(d['inputs'])}
 if a.check:
  for name,b in outputs.items():assert (HERE/name).read_bytes()==b, name+' reproduction mismatch'
  print('PASS: source guards, 60 disjoint targets, 27 complete source biographies, exact JSON/MD reproduction')
 else:
  assert all(not (HERE/n).exists() for n in outputs),'refuse overwrite'
  for name,b in outputs.items():
   with (HERE/name).open('xb') as f:f.write(b)
  print(json.dumps({n:dict(sha256=sha(b),size=len(b)) for n,b in outputs.items()},indent=2))

if __name__=='__main__':main()
