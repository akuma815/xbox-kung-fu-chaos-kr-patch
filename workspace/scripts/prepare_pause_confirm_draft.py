"""Bind pause/quit/restart wording to original English/shared FES screens."""
import hashlib,json,re
from pathlib import Path
from prepare_translation_context import parse_fes,validate_baseline
ROOT=Path(__file__).resolve().parents[2]
DRAFT='workspace/text/translation/ui_pause_confirm_draft_001.json'
OUT='workspace/text/reports/ui_pause_confirm_001/context.json'
DOC='docs/ui_pause_confirm_draft_001.md'
def sha(b):return hashlib.sha256(b).hexdigest()
def source_id(value):return 'global_en:'+value if isinstance(value,str) else None

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Use new evidence output')
    dr=(ROOT/DRAFT).read_bytes();d=json.loads(dr);br=(ROOT/d['source_baseline']).read_bytes()
    if sha(br)!=d['source_baseline_sha256']:raise ValueError('Baseline mismatch')
    b=json.loads(br);sr=(ROOT/b['source_path']).read_bytes();rows=validate_baseline(b,sr);by={e['id']:e for e in rows};ids={e['id'] for e in d['entries']}
    if len(ids)!=len(d['entries']) or len(ids)!=38:raise ValueError('Scope mismatch')
    manifest={m['extracted_path'].replace('\\','/'):m['sha256'] for c in json.loads((ROOT/'work/analysis/jam_containers.json').read_bytes())['containers'] for m in c['members']}
    files={};refs={};screens=[]
    for folder in ['global_en','front_end_en','global_common']:
        for f in sorted((ROOT/'extracted/jam'/folder).glob('*.fes')):
            raw=f.read_bytes();tags=parse_fes(raw);rel=f.relative_to(ROOT).as_posix()
            if not any(source_id(v) in ids for t in tags for v in t['attributes'].values()):continue
            if sha(raw)!=manifest[rel]:raise ValueError('FES mismatch: '+rel)
            files[rel]=sha(raw);screens.append(dict(path=rel,tags=tags))
            for t in tags:
                for k,v in t['attributes'].items():
                    identity=source_id(v)
                    if identity in ids:refs.setdefault(identity,[]).append(dict(path=rel,line=t['line'],tag=t['tag'],attribute=k,attributes=t['attributes'],raw_tag_ascii=t['raw_tag_ascii']))
    entries=[];settings=json.loads((ROOT/'workspace/text/translation/ui_settings_draft_001.json').read_bytes())
    prior={settings['draft_id']+':'+e['id']:e['draft_text'] for e in settings['entries']}
    for e in d['entries']:
        s=by[e['id']];text=e['draft_text'];a=re.findall(r'\\.|<[^>]*>|[%{}\r\n]',s['raw_value']);z=re.findall(r'\\.|<[^>]*>|[%{}\r\n]',text)
        if a!=z or any(t not in ['<0.7>','<0.8>'] for t in a):raise ValueError('Controls mismatch')
        if a and not (s['raw_value'].startswith(a[0]) and text.startswith(a[0])):raise ValueError('Scale prefix moved')
        if re.findall(r'\d+',s['raw_value'])!=re.findall(r'\d+',text):raise ValueError('Numeric content changed')
        if not refs.get(e['id']):raise ValueError('Missing direct context')
        if s['raw_value']!=s['raw_value'].rstrip(' ') or text!=text.rstrip(' '):raise ValueError('Unexpected trailing blank')
        if e.get('same_expression_as') and prior[e['same_expression_as']]!=text:raise ValueError('Related wording mismatch')
        entries.append(dict(id=e['id'],wording_id=d['draft_id']+':'+e['id'],source_record=s,source_line_sha256=sha(bytes.fromhex(s['raw_line_hex'])),references=refs[e['id']],protected_controls=a,mechanical_status='PASS'))
    if (ROOT/DRAFT).read_bytes()!=dr or (ROOT/d['source_baseline']).read_bytes()!=br:raise ValueError('Concurrent input change')
    rep=dict(schema_version=1,draft_path=DRAFT,draft_sha256=sha(dr),source_baseline_sha256=sha(br),source_inf_sha256=sha(sr),files=files,screens=screens,entries=entries,authored=38,english_or_shared_fes=len(files),references=sum(len(x['references']) for x in entries),semantic_review='pending',runtime='NOT_RUN',distribution_eligible=False)
    data=(json.dumps(rep,ensure_ascii=False,indent=2)+'\n').encode('utf-8');(ROOT/OUT).parent.mkdir()
    with (ROOT/OUT).open('xb') as f:f.write(data)
    if (ROOT/OUT).read_bytes()!=data:raise ValueError('Readback mismatch')
    md=['# 일시정지·종료 확인 초안001','','38개 새로운 문구 후보입니다. 게임 계속하기·영화/장면 건너뛰기·스테이지 재시작·게임 종료를 구분하고 진행 상황 손실을 명시했습니다. 기존 설정·리플레이 공통 문구는 중복 집계하지 않습니다.','',f'실제 영어 또는 공통 FES {len(files)}개, 참조 {rep["references"]}개에 연결했습니다. 단순 화면 구조를 실행 동작 검증으로 간주하지 않습니다.','']
    for e,c in zip(d['entries'],entries):
        md+=['## '+c['source_record']['key'],'','- 원문: '+c['source_record']['raw_value'],'- 초안: '+e['draft_text']]+['- 검토: '+q for q in e.get('questions',[])]+['']
    md+=['문구·스테이지/영화/장면 용어·어조는 미승인입니다. 원본과 빈 정식 번역 원장, ISO002는 그대로입니다. 실제 일시정지·진행 손실·재시작·입력 또는 게임 실행은 하지 않았습니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(authored=38,fes=len(files),references=rep['references'],draft_sha256=sha(dr),context_sha256=sha(data)),indent=2))

if __name__=='__main__':main()
