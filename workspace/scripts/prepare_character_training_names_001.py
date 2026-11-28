"""Bind individually authored display-name candidates to a fixed source inventory."""
import hashlib
import json
import re
from pathlib import Path
from prepare_translation_context import validate_baseline

ROOT = Path(__file__).resolve().parents[2]
DRAFT = 'workspace/text/translation/character_training_names_draft_001.json'
INVENTORY = 'work/analysis/remaining_name_context_001.json'
OUT = 'workspace/text/reports/character_training_names_001/context.json'
DOC = 'docs/character_training_names_draft_001.md'

def sha(b): return hashlib.sha256(b).hexdigest()

def segments(value):
    if any(ord(c)<32 for c in value): raise ValueError('Raw control character forbidden')
    tokens = re.findall(r'\\.|<[^>]*>|[%{}]',value)
    if any(t not in (r'\n','<0.9>') for t in tokens): raise ValueError('Unknown control')
    if value.count('\\') != tokens.count(r'\n'): raise ValueError('Unknown backslash')
    if '<0.9>' in value and not value.startswith('<0.9>'): raise ValueError('Prefix moved')
    prose = value[5:] if value.startswith('<0.9>') else value
    return tokens,prose.split(r'\n')

def validate(source,target):
    st,ss=segments(source);tt,ts=segments(target)
    if st!=tt or [x=='' for x in ss]!=[x=='' for x in ts]:raise ValueError('Token or blank segment mismatch')
    if re.findall(r'\d+',source)!=re.findall(r'\d+',target):raise ValueError('Numeric mismatch')
    if source.endswith(' ')!=target.endswith(' '):raise ValueError('Trailing blank mismatch')
    target.encode('utf-16le')
    return st,ss,ts

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Use new versioned outputs')
    dr=(ROOT/DRAFT).read_bytes();draft=json.loads(dr)
    br=(ROOT/draft['source_baseline']).read_bytes()
    if sha(br)!=draft['source_baseline_sha256']:raise ValueError('Baseline identity')
    base=json.loads(br);sr=(ROOT/base['source_path']).read_bytes();by={r['id']:r for r in validate_baseline(base,sr)}
    ir=(ROOT/INVENTORY).read_bytes();inventory=json.loads(ir);inv={r['id']:r for r in inventory['records']}
    ids=[e['id'] for e in draft['entries']]
    if len(ids)!=22 or len(set(ids))!=22:raise ValueError('Scope changed')
    if len(draft['deferred_entries'])!=4 or set(ids)&{e['id'] for e in draft['deferred_entries']}:raise ValueError('Deferral scope conflict')
    for rel,h in inventory['inputs'].items():
        expected=h['sha256'] if isinstance(h,dict) else h
        if sha((ROOT/rel).read_bytes())!=expected:raise ValueError('Inventory input changed: '+rel)
    previous=json.loads((ROOT/'workspace/text/reports/draft_worklist_005.json').read_bytes())
    if set(ids)&{e['id'] for e in previous['records']}:raise ValueError('Already authored')
    entries=[];texts={e['id']:e['draft_text'] for e in draft['entries']}
    for e in draft['entries']:
        s=by[e['id']];i=inv[e['id']]
        if i['source_record']!=s or i['source_line_sha256']!=sha(bytes.fromhex(s['raw_line_hex'])):raise ValueError('Inventory source mismatch')
        tokens,ss,ts=validate(s['raw_value'],e['draft_text'])
        entries.append(dict(id=e['id'],wording_id=draft['draft_id']+':'+e['id'],source_record=s,source_line_sha256=i['source_line_sha256'],inventory_record_id=i['id'],protected_controls=tokens,source_segments=ss,draft_segments=ts,fes_references=i['fes_references'],xbe_exact_key_occurrences=i['xbe_exact_key_occurrences'],mechanical_status='PASS',font_or_layout_capacity='UNRESOLVED',semantic_review='pending'))
    pairs=[]
    for n in range(1,5):
        a=f'global_en:IDS_NC_TRAIN_{n}_TITLE';b=f'global_en:TIT_NC_TRAIN_{n}_TITLE'
        st,ss,ts=validate(by[a]['raw_value'],texts[a])
        if st!=['<0.9>',r'\n',r'\n'] or len(ts)!=3:raise ValueError('Expected three segments')
        if ' '.join(ts)!=texts[b]:raise ValueError('Paired candidate wording differs')
        pairs.append(dict(multiline_id=a,singleline_id=b,three_segment_wording_join=texts[b],source_segments=ss,draft_segments=ts,semantic_correspondence='requires_independent_and_human_review'))
    report=dict(schema_version=1,draft_path=DRAFT,draft_sha256=sha(dr),source_baseline_sha256=sha(br),source_inf_sha256=sha(sr),inventory_path=INVENTORY,inventory_sha256=sha(ir),entries=entries,paired_training_titles=pairs,authored=22,character_labels=14,training_title_labels=8,deferred_labels=4,literal_newline_tokens=8,scale_prefixes=4,human_approved=False,distribution_eligible=False,runtime='NOT_RUN',limits=['Four name labels are intentionally deferred, not authored.','Source name identity does not establish a publisher-approved Korean spelling or exact pronunciation.','Training title consumer and font/layout remain unresolved; no title was inserted in a game.','Colon and the training phrase are explicit wording/design candidates requiring human judgment.'])
    data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    md=['# 인물 이름·훈련 제목 초안001','','인물 이름14개와 훈련 제목8개의 미승인 후보입니다. 전체 이름과 짧은 이름, 세 줄 제목과 한 줄 제목을 쌍으로 다뤘습니다. Xui 및 Captain Won Ton 관련4개는 발음·표기 근거를 더 확인하기 위해 보류했습니다.','','훈련 제목은 <0.9>와 리터럴 줄바꿈2개씩을 보존했습니다. The Way of the를 수련의 길로 옮기고 콜론을 더한 제목 설계는 사람 검토 대상입니다. 이를 승인된 용어나 실제 화면 적합성으로 보지 않습니다.','']
    for e,c in zip(draft['entries'],entries):
        md+=['## '+c['source_record']['key'],'','- 원문: '+c['source_record']['raw_value'],'- 초안: '+e['draft_text']]+['- 검토: '+q for q in e.get('questions',[])]+['']
    md+=['원본·정식 원장·이전 초안·폰트·ISO003은 변경하지 않았습니다. 게임 실행이나 화면 입력을 하지 않았습니다.','']
    (ROOT/OUT).parent.mkdir()
    for path,content in ((OUT,data),(DOC,'\n'.join(md).encode('utf-8'))):
        with (ROOT/path).open('xb') as f:f.write(content)
        if (ROOT/path).read_bytes()!=content:raise ValueError('Final readback mismatch')
    if (ROOT/DRAFT).read_bytes()!=dr or (ROOT/INVENTORY).read_bytes()!=ir:raise ValueError('Concurrent input changed')
    print(json.dumps(dict(authored=22,deferred=4,draft_sha256=sha(dr),context_sha256=sha(data)),indent=2))

if __name__=='__main__':main()
