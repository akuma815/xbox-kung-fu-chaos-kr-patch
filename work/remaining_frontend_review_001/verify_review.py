import json,re,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
C=ROOT/'work/remaining_frontend_context_001/context.json'
A=ROOT/'workspace/text/translation/remaining_frontend_authored_001.json'
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(p.read_text('utf-8'))
def parse(b):
    text=b.decode('utf-16-le'); records=[]; offset=0
    for line in text.splitlines(keepends=True):
        m=re.fullmatch(r'([A-Za-z0-9_]+)(\s*=\s*")(.*)("\r?\n?)',line)
        if m: records.append(dict(id='global_en:'+m[1],prefix=m[1]+m[2],value=m[3],suffix=m[4],raw=line.encode('utf-16-le'),offset=offset))
        offset+=len(line.encode('utf-16-le'))
    assert len(records)==1115 and len({r['id'] for r in records})==1115
    return records
RATIONALES=[
'Immediate purchase imperative and title retained as game text; not assistant purchase authorization.',
'Incomplete functionality retained; no temporary connectivity diagnosis invented.',
'Unavailable game previews retained, not absence of combat opponents.',
'Main Feature rendered as the main film 본편, paired with 단편; not difficulty or download completeness.',
'Short Film rendered as 단편 and distinguished from main film.',
'This unnamed ninja plus exact Attack, Attack, Grab/Trip/Throw action sequence; no invented identity or physical button mapping.',
'Repeated enemy countering condition and alternatives a,f OR a,a,f retained; not an unconditional all-attacks claim.',
'Crimson identity retained as 진홍; full label remains distinct from formatted short label.',
'Jade identity retained as 비취, consistent with green corroboration; provisional term.',
'Cobalt identity retained as 코발트, consistent with blue corroboration; provisional term.',
'Golden identity retained as 황금; provisional term.',
'Crimson short label retains 0.8 scale and two rows; Korean color-before-team order is natural.',
'Jade short label retains 0.8 scale and two rows; same provisional color as full label.',
'Cobalt short label retains 0.8 scale and two rows; same provisional color as full label.',
'Golden short label retains 0.8 scale and two rows; same provisional color as full label.',
'Connect a controller to begin, polite phrasing; no invented Start input.',
'Start joins a player; exact English case and three rows retained. Actual CURSOR route uses ORNATE style9.',
'Connect controller to begin, 0.9 scale and three rows retained; no claimed placement.',
'Start selects CPU player, not a CPU match or second human; five rows and case retained. CURSOR ORNATE9.',
'Select your own character, distinct from opponent selection.',
'Choose opponents to fight against; no automatic adding implied.',
'Adding opponents is an ongoing automatic operation, distinct from selection.',
'파이널 컷 matches current catalog feature name; not human-approved terminology.',
'Replay-performance insult preserved, consistent with existing Final Cut subtitle; no data corruption claim.',
'Retire/dismiss character label supported by adjacent fire-actor subtitle; no permanence/unlock loss asserted.',
'Fire current actor and find another retained; saved film deletion not implied.',
'Trailer correctly means movie preview.',
'Thrilling preview of worlds greatest film preserved with playful boast.',
'Credits means makers/production staff 제작진, not currency or score.',
'Joking blame for making the game retained.',
'Future Presentations retains cinema framing and 0.7 scale; subtitle identifies other games.',
'Entertaining competitor games and previews preserved, not enemy fighters. 경쟁작 게임들의 is slightly redundant but not a confirmed semantic defect.',
'Quit demo question retained; 체험판 consistent within group.',
'Yes accepts leaving demo; 예 agrees with existing confirmation labels.',
'No declines quitting; 아니요 agrees with existing labels. Source default is not runtime observation.',
'Confirmation explicitly asks whether player really wants to leave.',
'Correct choice encourages staying/continuing; does not invert No action.'
]
for n in range(1,5): RATIONALES.append(f'Controller digit {n}, disconnection and polite reconnection only; no extra button. SYSTEM31.')
for n in range(1,5): RATIONALES.append(f'Controller digit {n}, reconnect and START to continue retained; not exclusive input claim. SYSTEM31.')
RATIONALES += ['No connected controllers and any-port connection retained, polite SYSTEM31 warning.', 'Disc problem plus possible dirt or damage retained; no certainty or invented repair instructions. SYSTEM31; source thisscreen mismatch remains unresolved.', 'Quit Demo action remains distinct from Quit Level.', 'Leave and buy full version joke retained; not an instruction to make a purchase.', '해제 follows formatted percentage without adding total completion or format placeholders.', 'Downloads label retained without asserting present service availability.', 'Get new extra content retained without asserting operational network service.', 'No downloads available retained without inventing network failure.']
assert len(RATIONALES)==53
LIMITS=['No human wording, terminology, tone or adaptation approval.','No Korean glyph supply, encoding, layout/clipping, runtime or release verification.','Team enum specific property/serializer join remains unresolved; full team labels lack joined consumer.','Attract/insert, retire and online producer/reachability remain held.','GAME warnings retain source START, not proof of exclusive accepted input or full physical input ABI.','Disc warning producer and mismatched thisscreen remain unresolved.','Demo service, lock defaults and EXIT_DEMO behavior are not runtime verified.','64 residual records are source-only holds/protected source, not unused exclusions; alias compatibility remains held.']
def validate(a,c,source):
    entries=a['entries']; ids=[e['id'] for e in entries]
    assert len(ids)==53 and len(set(ids))==53
    cm={e['id']:e for e in c['entries']}; expected={e['id'] for e in c['entries'] if e['category']=='other_nonempty_UI'}|{'global_en:IDS_REDNINJA_HINT_SUB','global_en:IDS_BLINDNINJA_HINT_SUB'}
    assert set(ids)==expected and len(cm)==117
    sm={r['id']:r for r in parse(source)}
    for e in entries:
        src=cm[e['id']]['languages']['en']; r=sm[e['id']]; t=e['draft_text']
        assert src['raw_value']==r['value'] and bytes.fromhex(src['raw_line_hex'])==r['raw'] and src['raw_line_sha256']==sha(r['raw'])
        assert re.findall(r'\\[A-Za-z]|<\d+(?:\.\d+)?>',r['value'])==re.findall(r'\\[A-Za-z]|<\d+(?:\.\d+)?>',t)
        assert '\r' not in t and '\n' not in t and '"' not in t and '\x00' not in t
        assert sorted(re.findall(r'(?<![A-Za-z])(?:Start|START|CPU)(?![A-Za-z])',r['value'].replace('\\n',' ')))==sorted(re.findall(r'(?<![A-Za-z])(?:Start|START|CPU)(?![A-Za-z])',t.replace('\\n',' ')))
        if 'DISCONNECT_' in e['id']: assert re.findall(r'\d',r['value'])==re.findall(r'\d',t)
    return cm,sm

def main():
    assert sha(A.read_bytes())=='6622dd627d4ba513ce4cbb449086c876dd2815aaab2ceb2e3c11a53baf916998'
    assert sha(C.read_bytes())=='bf3e23a0066011299ec5c0f5e8c81003c0eed32f32b905d27990bb21baa26d17'
    a=read(A);c=read(C);source=(ROOT/'extracted/jam/global_en/strings.inf').read_bytes();cm,sm=validate(a,c,source)
    for path,meta in c['inputs'].items(): assert sha((ROOT/path).read_bytes())==meta['sha256'],path
    tests=[]
    for name,mut in [('missing_entry',lambda x:x['entries'].pop()),('duplicate_entry',lambda x:x['entries'].__setitem__(0,x['entries'][1])),('unknown_id',lambda x:x['entries'][0].update(id='global_en:IDS_PRESS_START')),('wrong_action',lambda x:x['entries'][5].update(draft_text=x['entries'][5]['draft_text'].replace('\\g','\\f'))),('removed_newline',lambda x:x['entries'][11].update(draft_text=x['entries'][11]['draft_text'].replace('\\n',''))),('changed_controller_digit',lambda x:x['entries'][37].update(draft_text=x['entries'][37]['draft_text'].replace('1','2')))]:
        x=json.loads(json.dumps(a));mut(x)
        try: validate(x,c,source)
        except AssertionError: tests.append(dict(test=name,rejected=True))
        else: raise AssertionError(name)
    parts=[];pos=0;drafts={e['id']:e['draft_text'] for e in a['entries']}
    for r in sm.values():
        parts.append(source[pos:r['offset']]);parts.append((r['prefix']+drafts[r['id']]+r['suffix']).encode('utf-16-le') if r['id'] in drafts else r['raw']);pos=r['offset']+len(r['raw'])
    parts.append(source[pos:]); rebuilt=b''.join(parts); reparsed=parse(rebuilt)
    changed=[r['id'] for r in reparsed if r['raw']!=sm[r['id']]['raw']]; assert set(changed)==set(drafts)
    assert all(r['value']==drafts.get(r['id'],sm[r['id']]['value']) for r in reparsed)
    result=dict(authored_sha256=sha(A.read_bytes()),context_sha256=sha(C.read_bytes()),source_sha256=sha(source),input_guards_verified=len(c['inputs']),records=1115,changed=53,untouched_exact=1062,reconstructed_sha256=sha(rebuilt),negative_tests=tests)
    pkg=ROOT/'work/remaining_frontend_package_001'; files={f.name:sha(f.read_bytes()) for f in pkg.iterdir() if f.is_file()}; result['package_files']=files
    pd=read(pkg/'draft.json');pc=read(pkg/'context.json')
    assert files['draft.json']=='c5038e7633caa95edfc831a48bbfb575997fbe0f20db09b1e8a1ada26122ada8'
    assert files['context.json']=='444aaaa9fe9552fb893dd13ce668a1d9d1b0f8c14954a0483f22290af991385e'
    assert pd['entries']==a['entries'] and pc['exact_authored_input']==a and pc['exact_source_context']==c
    assert pc['checks']['simulation_sha256']==sha(rebuilt) and pc['checks']['simulation_size']==len(rebuilt)
    assert {e['id']:e['exact_authored_text'] for e in pc['entries']}==drafts
    assert len(pc['source_only_records'])==64
    for e in pc['source_only_records']: assert e==cm[e['id']] and e['id'] not in drafts
    for e in pc['entries']:
        r=sm[e['id']];sr=e['source_record']
        assert sr['raw_value']==r['value'] and bytes.fromhex(sr['raw_line_hex'])==r['raw']
    result['package_simulation_hash_matches']=True
    result['INF_emitted']=False
    rows=[]
    for e,note in zip(a['entries'],RATIONALES):
        ctx=cm[e['id']]; rows.append(dict(id=e['id'],draft_text=e['draft_text'],draft_utf8_sha256=sha(e['draft_text'].encode()),source_line_sha256=ctx['languages']['en']['raw_line_sha256'],source_languages={lang:v['raw_value'] for lang,v in ctx['languages'].items()},semantic_verdict='no_confirmed_error_in_bounded_independent_review',rationale=note,human_approval=False,runtime_verified=False,distribution_eligible=False))
    review=dict(schema_version=1,reviewer='independent_review_remaining_frontend_drafts',exact_scope=53,source_only_scope=64,confirmed_defects=[],limits=LIMITS,entries=rows,verification=result)
    outputs={'review.json':json.dumps(review,ensure_ascii=False,indent=2)+'\n','verification.json':json.dumps(result,ensure_ascii=False,indent=2)+'\n'}
    for name,text in outputs.items():
        dest=OUT/name
        if '--check' in sys.argv: assert dest.read_text('utf-8')==text,name
        else:
            with dest.open('x',encoding='utf-8',newline='') as f:f.write(text)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
