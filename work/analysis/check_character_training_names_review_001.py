"""Read-only, independently implemented checks for candidate batch 001. No game/UI writes."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {
    'workspace/text/translation/character_training_names_draft_001.json': 'cb5ce7509544b37a43326ddfd3dec32659bc79750dfe267aaab69d9a00315c61',
    'workspace/text/reports/character_training_names_001/context.json': 'ecb33eecb1615c019a417c2360639fca6e5bbab7346ca8d87c5762901f104173',
    'workspace/text/source/global_en_strings.json': '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    'extracted/jam/global_en/strings.inf': '7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441',
    'work/analysis/remaining_name_context_001.json': '375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291',
    'extracted/disc/default.xbe': 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
    'workspace/text/source/frontend_en_longtext_001.json': 'd69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f',
}

def verify():
    cache = {}
    checks = []
    def raw(path):
        if path not in cache:
            cache[path] = (ROOT/path).read_bytes()
        return cache[path]
    def sha(data):
        return hashlib.sha256(data).hexdigest()
    def check(condition, label):
        checks.append({'check': label, 'pass': bool(condition)})
    for path, expected in EXPECTED.items():
        check(sha(raw(path)) == expected, 'fixed baseline hash: '+path)
    draft = json.loads(raw('workspace/text/translation/character_training_names_draft_001.json'))
    context = json.loads(raw('workspace/text/reports/character_training_names_001/context.json'))
    source = json.loads(raw('workspace/text/source/global_en_strings.json'))
    inventory = json.loads(raw('work/analysis/remaining_name_context_001.json'))
    names = json.loads(raw('work/analysis/character_name_evidence_001.json'))
    bios = json.loads(raw('workspace/text/source/frontend_en_longtext_001.json'))
    source_rows = {r['id']: r for r in source['records']}
    context_rows = {r['id']: r for r in context['entries']}
    inv_rows = {r['id']: r for r in inventory['records']}
    draft_rows = {r['id']: r for r in draft['entries']}
    ids = list(draft_rows)
    deferred = {r['id'] for r in draft['deferred_entries']}
    expected_deferred = {'global_en:PLAYER_CAPTAIN','global_en:IDS_PLAYER_CAPTAIN_SHORT','global_en:PLAYER_XUITAN','global_en:IDS_PLAYER_XUITAN_SHORT'}
    check(len(ids)==len(draft['entries'])==22, 'exactly 22 unique draft IDs')
    check(set(ids)==set(context_rows), 'context exact ID coverage')
    check(deferred==expected_deferred and not deferred.intersection(ids), 'four deferred IDs absent from authored scope')
    check(set(inventory['recommended_next_batch']['ids'])-deferred==set(ids), '26 proposed IDs minus four deferred')
    check(draft['selected_for_build'] is False and draft['distribution_eligible'] is False and draft['human_approval']=='not_received', 'draft remains unselected and unapproved')
    check(context['draft_sha256']==sha(raw(context['draft_path'])), 'context binds exact draft')
    check(context['inventory_sha256']==sha(raw(context['inventory_path'])), 'context binds exact inventory')
    inf = raw(source['source_path'])
    xbe = raw('extracted/disc/default.xbe')
    roles = Counter()
    fes_files = set()
    token_total = 0
    row_results = []
    for id in ids:
        r = source_rows[id]
        c = context_rows[id]
        i = inv_rows[id]
        text = draft_rows[id]['draft_text']
        original = bytes.fromhex(r['raw_line_hex'])
        start = r['line_offset']
        check(c['source_record']==r==i['source_record'], id+': immutable source-record copies')
        check(inf[start:start+r['line_size']]==original, id+': actual INF byte slice')
        check(original.decode('utf-16le')==r['prefix']+r['raw_value']+r['suffix'], id+': reversible source framing')
        check(c['source_line_sha256']==sha(original)==i['source_line_sha256'], id+': exact source-line hashes')
        check(c['wording_id']==draft['draft_id']+':'+id, id+': wording identity')
        check('\n' not in text and '\r' not in text and '\\'*2 not in text, id+': no LF CR or doubled backslash')
        fmt = id.startswith('global_en:IDS_NC_TRAIN_')
        tokens = re.findall(r'<[^>]*>|\\.', text)
        expected_tokens = ['<0.9>', '\\n', '\\n'] if fmt else []
        check(tokens==expected_tokens==c['protected_controls'], id+': token set and order')
        srcseg = r['raw_value'][5:].split('\\n') if fmt else [r['raw_value']]
        seg = text[5:].split('\\n') if fmt else [text]
        check(srcseg==c['source_segments'] and seg==c['draft_segments'], id+': exact segment bindings')
        if fmt:
            check(text.startswith('<0.9>') and r['raw_value'].startswith('<0.9>'), id+': unchanged leading scale')
            check(len(seg)==3 and all(seg) and text.count('\\n')==2, id+': two literal separators and three nonempty segments')
            positions = [m.start() for m in re.finditer(re.escape('\\n'), text)]
            check(all([ord(ch) for ch in text[n:n+2]]==[92,110] for n in positions), id+': separator codepoints [92,110]')
            token_total += len(positions)
        rr = Counter()
        for f in c['fes_references']:
            data = raw(f['path']); tag = f['raw_tag_ascii'].encode('ascii'); pos = f['byte_offset']
            check(sha(data)==f['sha256'] and data[pos:pos+len(tag)]==tag, id+': FES byte reference '+f['path']+'@'+str(pos))
            check(f['attributes'][f['attribute']]==r['key'], id+': FES exact attribute value')
            expected_role = 'display_text_attribute' if f['attribute'] in {'title','cursortext'} else 'enum_or_state_selector_not_text_lookup_proof'
            check(f['role']==expected_role, id+': FES role separation '+f['attribute'])
            rr[f['role']]+=1; roles[f['role']]+=1;fes_files.add(f['path'])
        check(c['fes_references']==i['fes_references'], id+': inventory FES references preserved')
        check(not i['txt_occurrences'], id+': no claimed TXT display occurrences')
        for occurrence in c['xbe_exact_key_occurrences']:
            needle = r['key'].encode('ascii')+b'\0';pos=occurrence['file_offset']
            check(occurrence['encoding']=='ascii' and occurrence['byte_length']==len(needle) and xbe[pos:pos+len(needle)]==needle, id+': actual XBE key bytes')
            for ptr in occurrence['absolute_pointer_byte_candidates']:
                pos=ptr['file_offset']; value=occurrence['mapping']['virtual_address']
                check(int.from_bytes(xbe[pos:pos+4],'little')==value,id+': XBE pointer bytes @'+str(pos))
        row_results.append({'id':id,'source_line_sha256':sha(original),'fes_role_counts':dict(rr),'txt_occurrences':0,'xbe_exact_keys':len(c['xbe_exact_key_occurrences']),'source_segments':srcseg,'draft_segments':seg})
    pairs=[]
    for n in range(1,5):
        mid=f'global_en:IDS_NC_TRAIN_{n}_TITLE';sid=f'global_en:TIT_NC_TRAIN_{n}_TITLE'
        seg=draft_rows[mid]['draft_text'][5:].split('\\n')
        check(' '.join(seg)==draft_rows[sid]['draft_text'],mid+': one-line equals joined candidate segments')
        check(' '.join(source_rows[mid]['raw_value'][5:].split('\\n'))==source_rows[sid]['raw_value'],mid+': original title pairing')
        pairs.append({'multiline_id':mid,'singleline_id':sid,'source_segments':source_rows[mid]['raw_value'][5:].split('\\n'),'draft_segments':seg,'separator_codepoints':[92,110],'scale':'<0.9>','same_wording_join':True})
    bio_rows=0
    for entity in inventory['character_entities']:
        asset=next(a for a in bios['assets'] if a['name']==Path(entity['bio_path']).name)
        data=raw(entity['bio_path'])
        cast=next(a for a in names['cast'] if a['internal_key_token']==entity['internal_token'])
        check(sha(data)==asset['sha256']==entity['bio_sha256']==cast['bio_sha256'],entity['internal_token']+': actual bio hash')
        for r in asset['rows']:
            original=bytes.fromhex(r['raw_hex']);pos=r['offset']
            check(data[pos:pos+r['size']]==original and original.decode('utf-16le')==r['source_text']+r['line_ending'],r['id']+': actual bio row and decoding')
            bio_rows+=1
        header=next(r for r in asset['rows'] if r['id']==entity['bio']['id'])
        check(header['source_text']=='{t0}'+source_rows[entity['full_id']]['raw_value']==cast['bio_header']['source_text'],entity['internal_token']+': bio/full-name identity')
        for kind,id in [('full',entity['full_id']),('short',entity['short_id'])]:
            check(cast[kind]['id']==id and cast[kind]['raw_value']==source_rows[id]['raw_value'],id+': name evidence source identity')
    check(token_total==8,'eight literal newline tokens across four formatted titles')
    check(len([id for id in ids if ':PLAYER_' in id or ':IDS_PLAYER_' in id])==14,'fourteen character labels')
    # Recheck all read bytes, catching concurrent changes during this checker invocation.
    check(all((ROOT/path).read_bytes()==data for path,data in cache.items()),'all read inputs unchanged during verification')
    failures=[c for c in checks if not c['pass']]
    return {'checker':'check_character_training_names_review_001.py','status':'PASS' if not failures else 'FAIL','checks':len(checks),'failures':failures,'scope':{'authored':22,'character_labels':14,'training_title_labels':8,'deferred_labels':4,'literal_newline_tokens':token_total,'scale_prefixes':4,'fes_references':sum(roles.values()),'fes_files':len(fes_files),'fes_roles':dict(roles),'bios':9,'bio_rows':bio_rows},'input_sha256':{path:sha(data) for path,data in cache.items()},'entries':row_results,'pairs':pairs,'limits':['Read-only static checks, not translation approval.','No font coverage, geometry, render or runtime execution claim.','XBE pointer-byte equality is not an instruction or executed lookup proof.','Title consumer applicability of the existing token policy remains unresolved.','ISO/container source hashes not rehashed by this checker.']}

if __name__=='__main__':
    result=verify()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(0 if result['status']=='PASS' else 1)
