"""Bind bounded dynamic Final Cut prose to immutable source and target consumer evidence."""
import json
import hashlib
import re
from pathlib import Path
from prepare_translation_context import validate_baseline

ROOT=Path(__file__).resolve().parents[2]
DRAFT='workspace/text/translation/ui_finalcut_dynamic_draft_001.json'
OUT='workspace/text/reports/ui_finalcut_dynamic_001/context.json'
DOC='docs/ui_finalcut_dynamic_draft_001.md'

def sha(b):return hashlib.sha256(b).hexdigest()

def check_controls(source,draft):
    if '\n' in draft or '\r' in draft:raise ValueError('Real newline forbidden')
    pattern=r'<[^>]*>|\\.|[%{}]'
    source_tokens=re.findall(pattern,source); draft_tokens=re.findall(pattern,draft)
    if source_tokens!=draft_tokens:raise ValueError('Protected token sequence changed')
    if any(t not in ('<0.9>','\\n') for t in source_tokens):raise ValueError('Unestablished control')
    if '<0.9>' in source and not (source.startswith('<0.9>') and draft.startswith('<0.9>')):raise ValueError('Scale position changed')
    s=source.removeprefix('<0.9>').split('\\n');d=draft.removeprefix('<0.9>').split('\\n')
    if [not x for x in s]!=[not x for x in d]:raise ValueError('Blank segment changed')
    for a,b in zip(s,d):
        if re.findall(r'\d+',a)!=re.findall(r'\d+',b):raise ValueError('Numeric segment changed')
    if len(source)-len(source.rstrip(' '))!=len(draft)-len(draft.rstrip(' ')):raise ValueError('Trailing space changed')
    return dict(tokens=source_tokens,source_segments=s,draft_segments=d,semantic_segment_review='required',mechanical_status='PASS')

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Use new evidence outputs')
    dr=(ROOT/DRAFT).read_bytes();d=json.loads(dr);br=(ROOT/d['source_baseline']).read_bytes();b=json.loads(br)
    if sha(br)!=d['source_baseline_sha256']:raise ValueError('Baseline changed')
    source=(ROOT/b['source_path']).read_bytes();rows=validate_baseline(b,source);by={x['id']:x for x in rows}
    er=(ROOT/d['consumer_evidence']).read_bytes();ev=json.loads(er)
    if ev['source_sha256']!=sha(br):raise ValueError('Consumer baseline changed')
    if sha((ROOT/'extracted/disc/default.xbe').read_bytes())!=ev['xbe_sha256']:raise ValueError('XBE changed')
    sources={e['source_record']['id']:e for e in ev['entries']}
    policy=(ROOT/d['control_policy']).read_bytes();json.loads(policy)
    entries=[]
    for e in d['entries']:
        s=by[e['id']];c=sources[e['id']]
        if c['source_record']!=s:raise ValueError('Consumer source mismatch')
        entries.append(dict(id=e['id'],wording_id=d['draft_id']+':'+e['id'],source_record=s,source_line_sha256=sha(bytes.fromhex(s['raw_line_hex'])),controls=check_controls(s['raw_value'],e['draft_text']),consumer_entry_id=e['id'],consumer_evidence=d['consumer_evidence']))
    if len(entries)!=11 or len({e['id'] for e in entries})!=11:raise ValueError('Scope mismatch')
    report=dict(schema_version=1,purpose='protected_dynamic_finalcut_context',draft_path=DRAFT,draft_sha256=sha(dr),source_baseline_sha256=sha(br),source_inf_sha256=sha(source),consumer_evidence_sha256=sha(er),control_policy_sha256=sha(policy),entries=entries,mechanical_status='PASS',semantic_review='pending',runtime='NOT_RUN',distribution_eligible=False)
    raw=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8');(ROOT/OUT).parent.mkdir()
    with (ROOT/OUT).open('xb') as f:f.write(raw)
    if (ROOT/OUT).read_bytes()!=raw:raise ValueError('Readback mismatch')
    md=['# 파이널 컷 동적 문구 초안 001','','소비 경로가 확인된 11개 후보를 추가했습니다. 이름 삽입과 저장 성공 메시지를 구별하며 파일명 접두사로 쓰이지 않는 것으로 관찰된 IDS_FC_SAVE_NAME는 번역하지 않았습니다. 초안은 미승인·미반영입니다.','']
    for e,c in zip(d['entries'],entries):
        md+=['## '+c['source_record']['key'],'','- 원문: '+c['source_record']['raw_value'],'- 초안: '+e['draft_text']]+['- 검토: '+q for q in e.get('questions',[])]+['']
    md+=['실제 LF로 바꾸지 않고 줄바꿈 표기와 배율·첫 빈 구간을 보존했습니다. 기계적 구간 일치는 의미·줄 너비·실행 검증을 대체하지 않습니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(entries=11,draft_sha256=sha(dr),context_sha256=sha(raw),newline_tokens=sum(c['controls']['tokens'].count('\\n') for c in entries)),indent=2))

if __name__=='__main__':main()
