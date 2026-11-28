"""Protect a bounded fifteen-entry WOOD1 draft without selecting it for a build."""
import hashlib
import json
import re
from pathlib import Path
from prepare_translation_context import validate_baseline

ROOT=Path(__file__).resolve().parents[2]
DRAFT='workspace/text/translation/training_wood1_draft_001.json'
EVIDENCE='work/analysis/training_text_consumers_002.json'
EVIDENCE_SHA='b9ccb6d6ce90210f7d028abacbd7c445765acebe6bf0ac87bcc1e729f1fd4749'
OUTPUT='workspace/text/reports/training_wood1_001/context.json'
DOC='docs/training_wood1_draft_001.md'
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    if (ROOT/OUTPUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Do not overwrite evidence')
    dr=(ROOT/DRAFT).read_bytes();d=json.loads(dr);br=(ROOT/d['source_baseline']).read_bytes();b=json.loads(br)
    if sha(br)!=d['source_baseline_sha256']:raise ValueError('Source baseline mismatch')
    sr=(ROOT/b['source_path']).read_bytes();records=validate_baseline(b,sr);by={e['id']:e for e in records}
    er=(ROOT/EVIDENCE).read_bytes()
    if sha(er)!=EVIDENCE_SHA:raise ValueError('Consumer evidence changed')
    json.loads(er)
    if [e['id'] for e in d['entries']]!=['global_en:IDS_TRAIN_WOOD1_SUB'+str(i) for i in range(15)]:raise ValueError('Index domain changed')
    entries=[]
    for e in d['entries']:
        s=by[e['id']];text=e['draft_text'];tokens=re.findall(r'\\.|<[^>]*>|[%{}\r\n]',s['raw_value'])
        if any(t not in ('\\a','\\f','\\b','\\h') for t in tokens):raise ValueError('Unsupported control')
        if tokens!=re.findall(r'\\.|<[^>]*>|[%{}\r\n]',text):raise ValueError('Control order changed')
        source_combos=re.findall(r'\\[afbh](?:,\\[afbh])+',s['raw_value']);draft_combos=re.findall(r'\\[afbh](?:,\\[afbh])+',text)
        if source_combos!=draft_combos:raise ValueError('Combo grouping changed')
        if re.findall(r'\d+',s['raw_value'])!=re.findall(r'\d+',text):raise ValueError('Numbers changed')
        if len(s['raw_value'])-len(s['raw_value'].rstrip(' '))!=len(text)-len(text.rstrip(' ')):raise ValueError('Trailing spaces changed')
        entries.append(dict(id=e['id'],wording_id=d['draft_id']+':'+e['id'],source_record=s,source_line_sha256=sha(bytes.fromhex(s['raw_line_hex'])),protected_tokens=tokens,protected_combo_groups=source_combos,mechanical_status='PASS',stored_draft_utf16_units=len(text.encode('utf-16le'))//2))
    evidence_inputs={EVIDENCE:EVIDENCE_SHA}
    for key in ('dynamic_index_evidence','control_policy'):
        raw=(ROOT/d[key]).read_bytes();json.loads(raw);evidence_inputs[d[key]]=sha(raw)
    report=dict(schema_version=1,draft=DRAFT,draft_sha256=sha(dr),source_baseline_sha256=sha(br),source_inf_sha256=sha(sr),evidence_inputs=evidence_inputs,entries=entries,authored_records=15,source_index_order=list(range(15)),style='STYLE_HUD_SUBTITLE',font='FONT_SIMPLE',source_style_scale=0.9,nominal_rectangle=[640,200],nominal_rectangle_is_capacity_proof=False,action_tokens='controller-configuration-dependent; not fixed physical button names',mechanical_status='PASS',semantic_review='pending',runtime='NOT_RUN',human_approval='not_received',distribution_eligible=False,limits=['Full 15-entry source group does not prove every normal-play route.','Conditional index domain depends on identified source entity data without override.','Overflow has alignment/opacity handling, not verified automatic wrapping.','Actual glyph supply, complete draw metrics and runtime must still be tested.'])
    if (ROOT/DRAFT).read_bytes()!=dr or (ROOT/d['source_baseline']).read_bytes()!=br:raise ValueError('Inputs changed')
    raw=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8');(ROOT/OUTPUT).parent.mkdir()
    with (ROOT/OUTPUT).open('xb') as f:f.write(raw)
    if (ROOT/OUTPUT).read_bytes()!=raw:raise ValueError('Readback mismatch')
    md=['# 기본 콤보 훈련 자막 초안 001','','WOOD1의 0~14 전체 원문 순서에 대응하는 후보 15개입니다. 목인·콤보·반격 용어와 말투는 미승인이며 기존 게임 시험본에는 포함하지 않았습니다.','', 'SIMPLE/HUD_SUBTITLE의 기본 배율은 0.9이고 버튼 아이콘은 설정에 따라 정해집니다. 640×200 명목 영역은 실제 한글 줄 수용량이 아니며 자동 줄바꿈을 보장하지 않습니다.','']
    for e,c in zip(d['entries'],entries):
        md+=['## '+c['source_record']['key'],'','- 원문: '+c['source_record']['raw_value'],'- 초안: '+e['draft_text']]+['- 검토: '+q for q in e.get('questions',[])]+['']
    md+=['반격 안내는 아이콘 표기 순서 f→b를 보존하면서 방어를 먼저 하라는 원문 의미를 유지합니다. 콤보별 쉼표와 아이콘 배열도 정확히 보존합니다. 실제 버튼 입력이나 게임 화면을 사용한 검증은 하지 않았습니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(authored=15,protected_action_tokens=sum(len(e['protected_tokens']) for e in entries),context_sha256=sha(raw),draft_sha256=sha(dr)),indent=2))

if __name__=='__main__':main()
