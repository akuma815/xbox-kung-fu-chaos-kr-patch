from pathlib import Path
import json, re, hashlib, copy, sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
A=ROOT/'workspace/text/translation/credits_authored_001.json'
C=ROOT/'work/credits_context_001/context.json'
S=ROOT/'extracted/jam/front_end_en/credits.inf'
sha=lambda b:hashlib.sha256(b).hexdigest()
AH='be0fdb469d1fa6080ace7418e1ee40a8c1462ff000986e4a34026d981ea8f420'
CH='85cf2da83ca87ef4b393d56385134a6f8fb75faa72e9cb4a673288d3751b50c1'
assert sha(A.read_bytes())==AH
assert sha(C.read_bytes())==CH
ctx=json.loads(C.read_text('utf8')); auth=json.loads(A.read_text('utf8'))
source=S.read_bytes(); assert sha(source)==auth['source_sha256']
assert source[:2]==b'\xff\xfe'
# Split UTF-16 code units rather than a potentially unaligned byte delimiter.
text=source[2:].decode('utf-16le'); assert text.endswith('\r\n')
rows=text[:-2].split('\r\n'); assert len(rows)==373
raw=[(s+'\r\n').encode('utf-16le') for s in rows]
assert b'\xff\xfe'+b''.join(raw)==source
headings={24,28,34,38,41,44,47,50,62,77,80,84,87,102,105,108,111,115,128,131,135,147,152,155,177,182,185,188,196,201,205,208,230,233,239,267,292,313,320}
mixed={51,63,64,*range(88,100),*range(136,146),148,149,150,156,189,197,198,202,209,210,268,269,270}
expected=headings|mixed|{22,100,294}
assert len(headings)==39 and len(mixed)==38 and len(expected)==80
legal={26,30,*range(326,330),*range(331,335),*range(336,340),*range(341,346)}
assert len(legal)==19
control=lambda s: re.match(r'^\{[^}]*\}',s).group(0) if s.startswith('{') else ''
spaces=lambda s:len(s)-len(s.rstrip(' '))
def capacity(seq):
    emitted=[]
    for i,s in enumerate(seq,1):
        c=control(s); body=s[len(c):]
        assert not any(x in body for x in ['{','}','\\','\r','\n','\0']),('forbidden',i)
        assert not body.startswith('<'),('prefix',i)
        n=len(body.encode('utf-16le'))//2
        assert n<=79,('payload',i,n)
        if not c or body: emitted.append(i)
    assert len(emitted)<=512,('slots',len(emitted))
    return emitted

def validate(entries):
    assert len(entries)==80,'count'
    ids=[e['line'] for e in entries]
    assert len(set(ids))==80 and set(ids)==expected,'scope'
    result=rows.copy()
    for e in entries:
        n=e['line']; d=e['draft_text']; src=rows[n-1]
        assert control(d)==control(src),('control',n)
        assert spaces(d)==spaces(src),('trailing',n)
        if n in mixed:
            # Only final role parenthesis may change, preserving preceding affiliation.
            prefix=src[:src.rfind('(')]
            assert d.startswith(prefix) and d.endswith(')'),('name_affiliation',n)
            assert d.count('(')==src.count('(') and d.count(')')==src.count(')'),('role_structure',n)
        if n==100: assert d.count('Bob & Barn')==1,('named_artist',n)
        if n==294: assert d.count('Criterion Software Ltd')==1 and d.count('RenderWare')==1,('platform_names',n)
        result[n-1]=d
    emitted=capacity(result)
    assert emitted==capacity(rows) and len(emitted)==366,'emitted_rows'
    out=b'\xff\xfe'+b''.join((s+'\r\n').encode('utf-16le') for s in result)
    assert sum(s!=d for s,d in zip(rows,result))==80
    for n in set(range(1,374))-expected: assert (result[n-1]+'\r\n').encode('utf-16le')==raw[n-1]
    for n in legal: assert result[n-1]==rows[n-1]
    return result,out
result,reconstructed=validate(auth['entries'])
# Independently bind every raw source slice and all machine-code evidence to original files.
for r in ctx['languages']['en']['rows']:
    assert r['source_text']==rows[r['line']-1]
    assert bytes.fromhex(r['raw_hex'])==raw[r['line']-1]
    assert source[r['offset']:r['offset']+r['size']]==raw[r['line']-1]
protected={}
for p,h in ctx['protected_inputs'].items():
    got=sha((ROOT/p).read_bytes()); assert got==h,p; protected[p]=got
xbe=(ROOT/'extracted/disc/default.xbe').read_bytes()
for e in ctx['evidence']+ctx['data_tables']:
    b=bytes.fromhex(e['bytes_hex']); assert xbe[e['file_offset']:e['file_offset']+len(b)]==b,e['id']
negative=[]
def reject(label,fn):
    try:fn()
    except (AssertionError,UnicodeError): negative.append({'test':label,'rejected':True})
    else:raise AssertionError('negative test unexpectedly accepted: '+label)
def mutate(n,fn):
    es=copy.deepcopy(auth['entries'])
    e=next(e for e in es if e['line']==n);e['draft_text']=fn(e['draft_text']);return es
for label,n,fn in [
('changed_title_style',22,lambda s:s.replace('t6','t2')),
('deleted_trailing_space',24,lambda s:s.rstrip()),
('renamed_person',51,lambda s:s.replace('Dean Ashton','Dean Ash')),
('removed_affiliation',138,lambda s:s.replace('(Weird Music) ','')),
('changed_named_artist',100,lambda s:s.replace('Bob & Barn','Bob')),
('changed_platform_company',294,lambda s:s.replace('Criterion Software Ltd','Criterion')),
('embedded_control',24,lambda s:s+'{t2}'),
('embedded_newline',24,lambda s:s+'\n'),
('embedded_NUL',24,lambda s:s+'\0'),
('backslash',24,lambda s:s+'\\'),
('surrogate',24,lambda s:s+'\ud800'),
('80_unit_body',24,lambda s:'{t1}'+'가'*79+' '),
('leading_angle_prefix',24,lambda s:'{t1}<test> '),
]: reject(label,lambda n=n,fn=fn:validate(mutate(n,fn)))
es=copy.deepcopy(auth['entries']);es[-1]['line']=317
reject('unapproved_mastering_row',lambda:validate(es))
reject('missing_row',lambda:validate(auth['entries'][:-1]))
reject('duplicate_row',lambda:validate(auth['entries']+[auth['entries'][0]]))
reject('513_display_slots',lambda:capacity(['']*513))
assert len(capacity(['']*512))==512
assert len(capacity(['가'*79]))==1
# A byte-for-byte replay is distinct from semantic approval.
assert validate(auth['entries'])[1]==reconstructed
(OUT/'credits_independent_reconstruction.bin').write_bytes(reconstructed)
notes={
22:'Korean text title remains t6/ORNATE, separate from animated logo; glyph and runtime work outstanding.',
38:'English Design Director and French conception control interpretation; German Grafikleitung is not adopted.',
51:'Senior remains senior/선임, not Lead; German total leadership wording is not imported.',
63:'Lead Artist is a leadership role, distinguished from Senior Programmer.',64:'Lead Animator retains animation function and lead responsibility.',
97:'Erhu and Chinese Violin gloss both retained semantically; wording is provisional instrument nomenclature.',
98:'Dizi and Chinese Flute gloss both retained semantically; 디쯔 requires human terminology preference.',
99:'Both Guzheng-Harp and Yangqin-Dulcimer preserved, in order, with conjunction. Source glosses do not assert technical identity.',
100:'Other instruments performance attribution remains Bob & Barn; 기타 modifies 악기, rather than adding a guitar credit.',
105:'Speech means dialogue in the story/writing context; French dialogues supports 대사.',
108:'Writing plus voiceover direction both retained in script/voice context.',
111:'Assistant producer role belongs to voice production; no added individuals.',
115:'Original English voice cast remains intact; no localized voice performers added.',
138:'Weird Music affiliation is distinct from Audio Lead and retained exactly.',
149:'Group Program Manager remains a program-management title, not programmer or inferred department.',
177:'Testing Development means test development within Microsoft studio credits, not development-stage gameplay testing.',
182:'Design Associate -> 디자인 협력 is a provisional functional rendering; precise employment grade is not established. Human role/tone choice remains open.',
239:'Deep Gameplay Testers retains depth qualifier unlike shorter FR/DE renderings.',
267:'Recon remains an untranslated potentially internal label; reconnaissance/security semantics not invented.',
292:'Special Thanks heading introduces both people and organizations/platforms. Korean 분들 is conventional but human may prefer a neutral heading; no required correction identified.',
294:'Criterion Software Ltd and RenderWare preserved; English possessive apostrophe-s is grammar, not part of company name.',
313:'Recorded and mixed at preserves both processes and location relationship; rows317–318 mastering ambiguity held untouched.',
320:'Voiceover recording locations remain distinct from cast/producer credits.'}
reviews=[]
for e in auth['entries']:
    n=e['line']; reviews.append({'line':n,'source_text':rows[n-1],'draft_text':e['draft_text'],'review_state':'independently_reviewed_development_proposal','finding':notes.get(n,'Meaning matches the English role/heading in its complete credit group; names and attribution order remain intact.'),'human_approved':False,'distribution_eligible':False})
report={'schema_version':1,'scope':'80 individually authored credits-row development proposals; not whole-credits completion','authored_sha256':AH,'context_sha256':CH,'source_sha256':sha(source),'reconstruction_sha256':sha(reconstructed),'confirmed_defects':[],'counts':{'physical_rows':373,'target_rows':80,'untouched_raw_rows':293,'legal_preserved':19,'display_slots':366,'slot_capacity':512,'payload_capacity_utf16_units':79,'max_target_payload_units':max(len(result[n-1][len(control(result[n-1])):].encode('utf-16le'))//2 for n in expected)},'negative_tests':negative,'positive_boundary_tests':['79 payload units accepted','512 emitted slots accepted'],'protected_inputs_verified':protected,'machine_evidence_ranges_verified':len(ctx['evidence'])+len(ctx['data_tables']),'semantic_reviews':reviews,'open_decisions':['All proposals require human review; Design Associate role/tone and instrument terminology remain provisional.','Font supply, Korean glyphs, 490-pixel width, runtime scrolling/endpoint and 185-second behavior are not proven.','Source-only mastering rows317–318 remain unresolved. No complete-credits claim.'],'package_comparison':'pending frozen serializer output'}
(OUT/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
print(json.dumps({k:v for k,v in report.items() if k not in ['semantic_reviews','protected_inputs_verified']},ensure_ascii=False,indent=2))
# Frozen package check, separate from serializer implementation.
import struct, subprocess
P=ROOT/'work/credits_package_001'
PD='c813bcbf1f15fa7146d9be3fb228b45e80425bf5c32e02a4288da56d36593134'
PC='28c57851e67f167d680389e2289e5117aef5f4be64f6a065044591c9ef3ef096'
assert sha((P/'draft.json').read_bytes())==PD
assert sha((P/'context.json').read_bytes())==PC
pd=json.loads((P/'draft.json').read_text('utf8'));pc=json.loads((P/'context.json').read_text('utf8'))
assert [{'line':e['line'],'draft_text':e['draft_text']} for e in pd['entries']]==auth['entries']
assert validate(pd['entries'])[1]==reconstructed
for e in pd['entries']:
    n=e['line'];assert e['source_text']==rows[n-1] and bytes.fromhex(e['source_raw_hex'])==raw[n-1]
    offset=2+sum(map(len,raw[:n-1]));assert e['source_offset']==offset
    assert e['id']==f'front_end_en/credits.inf@{offset:08x}'
    assert e['human_approval'] is False and e['selected_for_build'] is False
    for f in e['protected_fragments']:assert e['draft_text'].count(f)==e['source_text'].count(f)
for k in ['human_approval','selected_for_build','runtime_verified','distribution_eligible']:
    assert pd[k] is False and pc[k] is False
assert pc['layout_pass'] is False
for name,h in json.loads((P/'repro.json').read_text('utf8'))['outputs'].items():assert sha((P/name).read_bytes())==h
for name,h in json.loads((P/'code_freeze.json').read_text('utf8')).items():assert sha((P/name).read_bytes())==h
for name,h in pc['protected_inputs'].items():assert sha((ROOT/name).read_bytes())==h
assert pc['candidate_in_memory_only']['sha256']==sha(reconstructed)
assert pc['candidate_in_memory_only']['size']==len(reconstructed)
font_maps={}
for font in ['ornate','simple']:
    b=(ROOT/f'work/{font}_expanded_candidate_004/assets/fe_font_{font}.abc').read_bytes()
    count=int.from_bytes(b[24:28],'little');assert len(b)==28+count*24
    font_maps[0 if font=='ornate' else 2]={}
    for i in range(1,count):
        bearing,width,advance,cp=struct.unpack_from('<hhhH',b,28+i*24+16)
        assert cp not in font_maps[0 if font=='ornate' else 2]
        font_maps[0 if font=='ornate' else 2][cp]=bearing+advance
missing_rows=[];missing_chars=set()
for metric,s,r in zip(pc['metrics'],result,ctx['languages']['en']['rows']):
    body=s[len(control(s)):];mapping=font_maps[r['style']['font']]
    missing=sorted(set(ord(ch) for ch in body if ord(ch) not in mapping))
    assert metric['missing_glyphs']==[{'codepoint':f'U+{cp:04X}','character':chr(cp)} for cp in missing]
    if missing:
        missing_rows.append(r['line']);missing_chars.update(missing)
        assert metric['complete_metric_width'] is None and metric['within_490'] is None
    else:
        scale=struct.unpack('<f',struct.pack('<f',r['style']['scale']))[0]
        width=sum(mapping[ord(ch)] for ch in body)*scale
        assert metric['complete_metric_width']==width
        assert metric['within_490']==(width<=490)
assert missing_rows==pc['missing_glyph_rows']
run=subprocess.run([sys.executable,'-B',str(P/'serialize.py'),'--verify'],cwd=ROOT,capture_output=True,text=True,encoding='utf8')
assert run.returncode==0,run.stderr
report['package_comparison']={'status':'PASS','draft_sha256':PD,'context_sha256':PC,'byte_exact_reconstruction':True,'serializer_verify_stdout':run.stdout.strip(),'missing_glyph_rows':len(missing_rows),'missing_codepoints':[f'U+{cp:04X}' for cp in sorted(missing_chars)],'protected_package_inputs_verified':len(pc['protected_inputs'])}
(OUT/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
(OUT/'README.md').write_text('''# Independent credits review 001

Reviewed all 80 parent-authored Korean row proposals against the complete English credits and corresponding French/German context. No definite semantic defect identified. All remain development proposals requiring human review; Design Associate and Chinese instrument terminology are explicitly provisional. Recon remains unexpanded. Mastering rows 317/318, cast spellings and legal rows remain untouched.

review.py reconstructs 373 physical rows from the immutable English source, checks all 293 untouched rows and 19 legal rows, exact controls and trailing spaces, protected names/affiliations, 366 emitted slots, 79-unit payload and 512-slot capacities. It checks 33 XBE evidence ranges and original source hashes. 17 negative mutations are rejected; exact capacity boundaries pass. Each target has a source/draft review record in review.json.

The independent reconstruction binary is a local research comparison artifact only, not a game/build input or distributable patch. Its SHA-256 matches the serializer in-memory reconstruction. Frozen package source fields, stable IDs, authored prose, flags, manifest, code hashes and font metrics are independently checked. Serializer --verify is also replayed without writes. Missing glyphs are not treated as zero-width success.

No human approval, whole-credits completion, font coverage, layout/runtime, scroll-end visibility or release claim. No source, canonical catalog, biography, font, ISO, live document or UI changes.

Replay: python -B work/credits_review_001/review.py
''','utf8')
print(json.dumps(report['package_comparison'],ensure_ascii=False,indent=2))
