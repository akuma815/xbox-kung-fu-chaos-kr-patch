"""Create-only deterministic credits draft package. Candidate credits stays in memory."""
from pathlib import Path
import json,re,struct,hashlib,copy,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
AUTH='workspace/text/translation/credits_authored_001.json'
CTX='work/credits_context_001/context.json'
AH='be0fdb469d1fa6080ace7418e1ee40a8c1462ff000986e4a34026d981ea8f420'
CH='85cf2da83ca87ef4b393d56385134a6f8fb75faa72e9cb4a673288d3751b50c1'
SH='565fea8e7810ac67858a4de82a8e28bf341ea38786b1240caf6d6f1b0f1e931a'
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def check(v,msg):
 if not v:raise ValueError(msg)
def parse(b):
 check(b[:2]==b'\xff\xfe','BOM');t=b[2:].decode('utf-16le',errors='strict')
 check(not re.search(r'(?<!\r)\n|\r(?!\n)|\x00',t),'line endings/NUL')
 chunks=t.split('\r\n');check(chunks[-1]=='','final CRLF');chunks.pop()
 rows=[];templates={};style=None;offset=2
 for i,s in enumerate(chunks,1):
  m=re.match(r'^\{[^}]+\}',s);control=m[0] if m else '';body=s[len(control):]
  check(not any(c in body for c in '{}\\<>'),'body control syntax')
  if control:
   m=re.fullmatch(r'\{t([0-6])\}',control)
   if m:style=templates[int(m[1])]
   else:
    m=re.fullmatch(r'\{hc f([02]) s([0-9.]+) r[0-9.]+ +g[0-9.]+ +b[0-9.]+ +T([0-6])\}',control)
    check(m is not None,'style definition');style=(int(m[1]),struct.unpack('<f',struct.pack('<f',float(m[2])))[0],control);templates[int(m[3])]=style
  check(style is not None,'missing style')
  raw=(s+'\r\n').encode('utf-16le');rows.append(dict(line=i,offset=offset,raw_hex=raw.hex(),source_text=s,control=control,body=body,style=style,emitted=bool(body) or not control,units=len(body.encode('utf-16le'))//2));offset+=len(raw)
 check(len(rows)==373,'physical count');check(sum(r['emitted'] for r in rows)==366,'emitted count');check(max(r['units'] for r in rows)<=79,'79 UTF16 units');check(sum(r['emitted'] for r in rows)<=512,'512 slots')
 return rows

def load():
 a=(ROOT/AUTH).read_bytes();c=(ROOT/CTX).read_bytes();check(sha(a)==AH,'authored hash');check(sha(c)==CH,'context hash');auth=json.loads(a);ctx=json.loads(c)
 src=(ROOT/'extracted/jam/front_end_en/credits.inf').read_bytes();check(sha(src)==SH,'source hash');sr=parse(src)
 check(auth['human_approval'] is False and auth['selected_for_build'] is False,'authored flags')
 check(auth['context_sha256']==CH and auth['source_sha256']==SH,'authored binding')
 for r,crow in zip(sr,ctx['languages']['en']['rows']):
  for k in ('line','offset','raw_hex','source_text','control','body','emitted'):check(r[k]==crow[k],'context/source '+k)
 protected={AUTH:AH,CTX:CH,**ctx['protected_inputs']}
 # Protect existing translation/source catalogs and drafts, not merely copied context metadata.
 for p in (ROOT/'workspace/text').rglob('*'):
  if p.is_file():protected[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
 fonts={}
 for n,name in ((0,'ornate'),(2,'simple')):
  rel=f'work/{name}_expanded_candidate_004/assets/fe_font_{name}.abc';raw=(ROOT/rel).read_bytes();protected[rel]=sha(raw);count=struct.unpack_from('<I',raw,24)[0];check(len(raw)==28+count*24,'ABC size')
  fonts[n]={}
  for i in range(1,count):
   bearing,width,advance,code=struct.unpack_from('<hhhH',raw,28+i*24+16);check(code not in fonts[n],'duplicate glyph');fonts[n][code]=(bearing,width,advance)
 return auth,ctx,src,sr,fonts,protected

def fragments(crow):
 body=crow['body'];line=crow['line']
 if crow['classification']=='mixed_name_and_role':
  parts=[];pos=0
  for m in re.finditer(r'\(([^()]*)\)',body):
   if m[1] in crow['translatable_fragments']:
    if pos<m.start():parts.append(body[pos:m.start()])
    pos=m.end()
  if pos<len(body):parts.append(body[pos:])
  return [x.strip() for x in parts if x.strip()]
 if line==100:return ['Bob & Barn']
 if line==294:return ['Criterion Software Ltd','RenderWare']
 if line==267:return ['Recon']
 return []

def make_draft(auth,ctx):
 selected={e['line']:e['draft_text'] for e in auth['entries']};cr=ctx['languages']['en']['rows']
 expected={r['line'] for r in cr if r['classification'] in ('translatable_heading','mixed_name_and_role')}|{22,100,294}
 check(set(selected)==expected and len(auth['entries'])==80,'80-row exact scope')
 d={k:copy.deepcopy(v) for k,v in auth.items() if k!='entries'}
 d.update(package_id='credits_package_001',authored_input=AUTH,authored_sha256=AH,review_state='needs_review',runtime_verified=False,distribution_eligible=False,entries=[])
 for r in cr:
  if r['line'] in selected:
   d['entries'].append(dict(id=r['id'],line=r['line'],source_offset=r['offset'],source_raw_hex=r['raw_hex'],source_text=r['source_text'],source_sha256=SH,control=r['control'],draft_text=selected[r['line']],protected_fragments=fragments(r),human_approval=False,selected_for_build=False,review_state='needs_review'))
 return d

def validate(d,baseline,src,sr):
 check(d['human_approval'] is False and d['selected_for_build'] is False and d['distribution_eligible'] is False and d['runtime_verified'] is False,'approval flags')
 check(len(d['entries'])==80,'entry count');check(len({e['id'] for e in d['entries']})==80,'stable ID uniqueness')
 byid={e['id']:e for e in baseline['entries']};replacements={}
 for e in d['entries']:
  check(e['id'] in byid,'stable ID');b=byid[e['id']]
  for k in ('line','source_offset','source_raw_hex','source_text','source_sha256','control','protected_fragments'):check(e[k]==b[k],'protected '+k)
  check(e['human_approval'] is False and e['selected_for_build'] is False,'entry approval')
  t=e['draft_text'];check(t.startswith(e['control']),'control prefix');body=t[len(e['control']):]
  check(not any(c in body for c in '{}\\<>\r\n\x00'),'new control/row')
  check(re.search(r'\s*$',t)[0]==re.search(r'\s*$',e['source_text'])[0],'trailing whitespace')
  for f in e['protected_fragments']:check(body.count(f)==b['source_text'].count(f),'proper-name/affiliation fragment')
  check(t==b['draft_text'],'authored prose binding')
  replacements[e['source_offset']]=(t+'\r\n').encode('utf-16le')
 check(d==baseline,'draft metadata/notes/order binding')
 candidate=b'\xff\xfe'+b''.join(replacements.get(r['offset'],bytes.fromhex(r['raw_hex'])) for r in sr)
 verify_candidate(candidate,sr,set(e['line'] for e in d['entries']))
 return candidate

def verify_candidate(candidate,sr,selected):
 rows=parse(candidate);unchanged=0
 for s,r in zip(sr,rows):
  check(s['control']==r['control'],'candidate control');check(s['style']==r['style'],'style persistence');check(s['emitted']==r['emitted'],'emission')
  check(re.search(r'\s*$',s['body'])[0]==re.search(r'\s*$',r['body'])[0],'candidate whitespace')
  if s['line'] not in selected:check(s['raw_hex']==r['raw_hex'],'unselected raw row');unchanged+=1
 check(unchanged==293,'293 unchanged rows')
 return rows

def tests(d,src,sr):
 results=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError,UnicodeError):results.append(dict(test=name,result='PASS rejected before write'));return
  raise AssertionError('mutation accepted: '+name)
 def mut(name,fn):
  x=copy.deepcopy(d);fn(x);reject(name,lambda:validate(x,d,src,sr))
 mut('source raw row',lambda x:x['entries'][0].update(source_raw_hex='0000'))
 mut('source offset',lambda x:x['entries'][0].update(source_offset=0))
 mut('stable ID',lambda x:x['entries'][0].update(id='changed'))
 mut('control prefix',lambda x:x['entries'][0].update(draft_text=x['entries'][0]['draft_text'].replace('{t6}','{t2}')))
 mut('proper name',lambda x:next(e for e in x['entries'] if e['line']==294).update(draft_text='{t2}Criterion Software RenderWare'))
 mut('affiliation',lambda x:next(e for e in x['entries'] if e['line']==138).update(draft_text=next(e for e in x['entries'] if e['line']==138)['draft_text'].replace('Weird Music','Weird')))
 mut('line injection',lambda x:x['entries'][0].update(draft_text=x['entries'][0]['draft_text']+'\r\n'))
 mut('trailing whitespace',lambda x:x['entries'][1].update(draft_text=x['entries'][1]['draft_text'].rstrip()))
 mut('top approval',lambda x:x.update(human_approval=True))
 mut('entry approval',lambda x:x['entries'][0].update(human_approval=True))
 mut('build selection',lambda x:x.update(selected_for_build=True))
 mut('notes',lambda x:x['notes'].append('tampering'))
 mut('row count',lambda x:x['entries'].pop())
 c=validate(d,d,src,sr);selected={e['line'] for e in d['entries']}
 reject('candidate BOM',lambda:verify_candidate(b'\x00\x00'+c[2:],sr,selected))
 reject('candidate raw legal row',lambda:verify_candidate(c.replace(next(bytes.fromhex(r['raw_hex']) for r in sr if r['control']=='{t3}' and r['body'].strip()),next((r['control']+'X'+r['body'][1:]+'\r\n').encode('utf-16le') for r in sr if r['control']=='{t3}' and r['body'].strip()),1),sr,selected))
 reject('candidate deleted row',lambda:verify_candidate(c[:-4],sr,selected))
 reject('candidate appended blank',lambda:verify_candidate(c+'\r\n'.encode('utf-16le'),sr,selected))
 reject('candidate malformed CRLF',lambda:verify_candidate(c.replace(b'\r\x00\n\x00',b'\n\x00',1),sr,selected))
 return results

def outputs():
 auth,ctx,src,sr,fonts,protected=load();d=make_draft(auth,ctx);c=validate(d,d,src,sr);rows=parse(c);results=tests(d,src,sr)
 metrics=[]
 for r in rows:
  f=fonts[r['style'][0]];missing=sorted({ord(ch) for ch in r['body'] if ord(ch) not in f});known=sum(f[ord(ch)][0]+f[ord(ch)][2] for ch in r['body'] if ord(ch) in f)*r['style'][1]
  metrics.append(dict(line=r['line'],font='ORNATE004' if r['style'][0]==0 else 'SIMPLE004',utf16_units=r['units'],missing_glyphs=[dict(codepoint=f'U+{v:04X}',character=chr(v)) for v in missing],known_glyph_width_only=known,complete_metric_width=None if missing else known,within_490=None if missing else known<=490,layout_status='blocked_missing_glyphs' if missing else ('static_width_overflow' if known>490 else 'static_width_only_runtime_unverified')))
 legal=[r['line'] for r in ctx['languages']['en']['rows'] if r['classification']=='protected_legal_attribution'];check(len(legal)==19,'legal count')
 for line in legal:check(sr[line-1]['raw_hex']==rows[line-1]['raw_hex'],'legal raw exact')
 report=dict(schema_version=1,package_id='credits_package_001',source_context=CTX,source_context_sha256=CH,protected_inputs=protected,scope=dict(physical_rows=373,emitted_slots=366,translated_rows=80,unchanged_raw_rows=293,legal_rows=legal,source_only_lines=[r['line'] for r in sr if r['line'] not in {e['line'] for e in d['entries']}],source_only_is_permanent_exclusion=False),candidate_in_memory_only=dict(sha256=sha(c),size=len(c),max_payload_units=max(r['units'] for r in rows),max_slots=512,payload_limit=79),fragment_bindings=[dict(id=e['id'],line=e['line'],fragments=[dict(source=f,candidate=f) for f in e['protected_fragments']]) for e in d['entries'] if e['protected_fragments']],platform_note="Row 294 English possessive 's is grammar, not part of Criterion Software Ltd. Exact company and RenderWare fragments remain.",metrics=metrics,missing_glyph_rows=[r['line'] for r in metrics if r['missing_glyphs']],complete_metric_overflow_rows=[r['line'] for r in metrics if r['within_490'] is False],runtime_verified=False,layout_pass=False,human_approval=False,selected_for_build=False,distribution_eligible=False,notes=auth['notes'])
 readme='''# Credits package 001\n\nCreate-only serialization of 80 individually authored row proposals. Authored Korean wording and notes are unchanged. Credits are separate from primary 1115 entries and nine biographies / 119 rows.\n\n373 physical rows, 366 emitted slots, 80 proposed rows and 293 byte-exact source-only rows. All 19 legal rows, blank rows, style definitions, control prefixes, BOM, CRLF and trailing whitespace are preserved. Stable source IDs, offsets, bytes and immutable input hashes bind each proposal. The candidate credits file is reconstructed in memory only and never emitted.\n\nScope: title row 22, 39 headings, 38 mixed name/role rows, row 100 other instruments and row 294 platform attribution. All other rows remain source-only pending review, not permanent exclusions. Ambiguous mastering rows 317/318 and original cast names remain unchanged. Protected fragment mappings explicitly preserve names and affiliations; row 294 possessive English grammar is not a company-name fragment.\n\nMetrics use accepted SIMPLE004 and ORNATE004 ABC assets. context.json lists every missing glyph and per-row widths. A known-glyph subtotal is not a complete width; missing coverage yields null complete width and null fit, never a layout pass. No font changes were made. Static width does not prove rendering or 185-second endpoint visibility.\n\nAll approval, build-selection, runtime and distribution flags remain false. Draft needs independent and human review. No source, canonical catalog, biography, older draft, font, ISO, game, live document or UI was changed.\n\nRun from any directory: python -B work/credits_package_001/serialize.py --verify (use the script absolute path if outside project). No flag creates outputs only if every output path is absent. All validation and mutation tests run before any write. --verify performs byte-exact reproduction and code-freeze verification without writing. test_contracts.py separately reruns mutation tests. repro.json binds deterministic deliverables; code_freeze.json binds serializer and test code.\n'''
 out={'draft.json':enc(d),'context.json':enc(report),'README.md':readme.encode(),'mutation_tests.json':enc(results)}
 for rel,h in protected.items():check(sha((ROOT/rel).read_bytes())==h,'protected file changed '+rel)
 freeze={p.name:sha(p.read_bytes()) for p in (OUT/'serialize.py',OUT/'test_contracts.py')};out['code_freeze.json']=enc(freeze)
 out['repro.json']=enc(dict(status='PASS',candidate_written=False,outputs={n:sha(b) for n,b in out.items()},candidate_sha256=sha(c),mutation_tests=len(results)))
 return out,report

def main():
 out,report=outputs()
 if '--verify' in sys.argv:
  for n,b in out.items():check((OUT/n).read_bytes()==b,'reproduction '+n)
 else:
  check(not any((OUT/n).exists() for n in out),'create-only: output exists')
  for n,b in out.items():
   with (OUT/n).open('xb') as f:f.write(b)
   check((OUT/n).read_bytes()==b,'final write '+n)
 print(json.dumps(dict(status='PASS',verify='--verify' in sys.argv,missing_glyph_rows=report['missing_glyph_rows'],overflow_rows=report['complete_metric_overflow_rows'],candidate=report['candidate_in_memory_only'])))
if __name__=='__main__':main()

