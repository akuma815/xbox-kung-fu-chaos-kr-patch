"""Protect and contextualize the authored 21-entry Final Cut menu draft."""
import hashlib
import json
import re
from pathlib import Path
from prepare_translation_context import parse_fes, validate_baseline

ROOT = Path(__file__).resolve().parents[2]
BASE = 'workspace/text/source/global_en_strings.json'
DRAFT = 'workspace/text/translation/ui_finalcut_menu_draft_001.json'
TARGET = 'workspace/text/reports/ui_finalcut_menu_001'
DOC = 'docs/ui_finalcut_menu_draft_001.md'
def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    if (ROOT/TARGET).exists() or (ROOT/DOC).exists(): raise FileExistsError('Use new evidence output')
    br, dr = (ROOT/BASE).read_bytes(), (ROOT/DRAFT).read_bytes()
    b, d = json.loads(br), json.loads(dr)
    if sha(br) != d['source_baseline_sha256']: raise ValueError('Baseline changed')
    sr = (ROOT/b['source_path']).read_bytes()
    rows = validate_baseline(b, sr); by = {e['id']:e for e in rows}; keys = {e['key']:e['id'] for e in rows}
    ids = [e['id'] for e in d['entries']]
    if len(ids) != 21 or len(set(ids)) != 21: raise ValueError('Scope mismatch')
    manifests = json.loads((ROOT/'work/analysis/jam_containers.json').read_text(encoding='utf-8'))
    manifest = {m['extracted_path'].replace('\\','/'):m['sha256'] for c in manifests['containers'] for m in c['members']}
    refs = {}; files = {}; scope_refs = set()
    for p in sorted((ROOT/'extracted/jam').rglob('*.fes')):
        raw = p.read_bytes(); rel = p.relative_to(ROOT).as_posix(); tags = parse_fes(raw)
        selected = [t for t in tags if any(keys.get(v) in ids for v in t['attributes'].values())]
        if not selected: continue
        if manifest.get(rel) != sha(raw): raise ValueError('FES source changed: '+rel)
        files[rel] = sha(raw)
        for t in tags:
            for a,v in t['attributes'].items():
                if v in keys: scope_refs.add(keys[v])
                if keys.get(v) in ids:
                    refs.setdefault(keys[v],[]).append(dict(path=rel,line=t['line'],tag=t['tag'],attribute=a,attributes=t['attributes'],raw_tag_ascii=t['raw_tag_ascii']))
    settings = json.loads((ROOT/'workspace/text/translation/ui_settings_draft_001.json').read_bytes())
    prior = {settings['draft_id']+':'+e['id']:e['draft_text'] for e in settings['entries']}
    entries=[]
    for e in d['entries']:
        source=by[e['id']]; text=e['draft_text']
        if not refs.get(e['id']): raise ValueError('Missing direct context: '+e['id'])
        for value in (source['raw_value'],text):
            if re.search(r'\\.|<[^>]*>|[{}%\r\n]',value): raise ValueError('Not token-free')
        if re.findall(r'\d+',source['raw_value']) != re.findall(r'\d+',text): raise ValueError('Numeric content changed')
        if len(source['raw_value'])-len(source['raw_value'].rstrip(' ')) != len(text)-len(text.rstrip(' ')): raise ValueError('Trailing spaces changed')
        if e.get('same_expression_as') and prior[e['same_expression_as']] != text: raise ValueError('Related expression mismatch')
        entries.append(dict(id=e['id'],source_key=source['key'],source_text=source['raw_value'],source_line_offset=source['line_offset'],source_line_size=source['line_size'],source_raw_line_hex=source['raw_line_hex'],source_line_sha256=sha(bytes.fromhex(source['raw_line_hex'])),wording_id=d['draft_id']+':'+e['id'],references=refs[e['id']],stored_source_utf16_units=len(source['raw_value'].encode('utf-16le'))//2,stored_draft_utf16_units=len(text.encode('utf-16le'))//2,token_policy='token-free; numeric values and trailing spaces exact'))
    if (ROOT/BASE).read_bytes()!=br or (ROOT/DRAFT).read_bytes()!=dr: raise ValueError('Concurrent input change')
    report=dict(schema_version=1,kind='protected_context_package',baseline_path=BASE,baseline_sha256=sha(br),source_inf_sha256=sha(sr),draft_path=DRAFT,draft_sha256=sha(dr),files=files,entries=entries,authored_entries=len(entries),direct_fes_files=len(files),other_scoped_keys=sorted(scope_refs-set(ids)),all_drafted_entries_token_free=True,related_expression_checks=6,runtime='NOT_RUN',human_approval='not_received',distribution_eligible=False,limits=['FES geometry is context, not proof of text fit.','Lock links may be indirect display paths.','Delete choice text is not execution proof.'])
    raw=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    (ROOT/TARGET).mkdir()
    with (ROOT/TARGET/'context.json').open('xb') as f:f.write(raw)
    if (ROOT/TARGET/'context.json').read_bytes()!=raw:raise ValueError('Readback mismatch')
    md=['# 파이널 컷 메뉴 초안 001','','새 후보 21개. 원본 및 확정 번역 원장은 그대로이며 게임에 반영하지 않았습니다. 원문 사실과 어조를 옮긴 미승인 후보로, 사람의 판단이나 실행 검증을 대체하지 않습니다.','',f'실제 FES {len(files)}개에 직접 연결했습니다. 음악 재생 목록과 개별 곡을 구분하고, 삭제 확인의 예/아니요 및 영구 삭제 의미를 분리했습니다.','']
    for e,c in zip(d['entries'],entries):
        md += ['## '+c['source_key'],'','- 원문: '+c['source_text'],'- 초안: '+e['draft_text'],'- 연결: '+', '.join(sorted({Path(x['path']).name+':'+str(x['line']) for x in c['references']}))]
        md += ['- 검토: '+q for q in e.get('questions',[])];md += ['']
    md+=['Good Or Bad의 해석과 Shao Ting 이름은 앞선 음향 묶음과 함께 검토하며 보류했습니다. 동적으로 표시되는 파일명·빈 목록·재생 메뉴는 별도로 소비 경로를 조사 중입니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(entries=len(entries),fes_files=len(files),references=sum(len(x['references']) for x in entries),draft_sha256=sha(dr),context_sha256=sha(raw)),indent=2))

if __name__=='__main__':main()
