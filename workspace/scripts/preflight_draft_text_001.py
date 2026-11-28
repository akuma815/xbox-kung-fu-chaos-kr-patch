"""In-memory lexical roundtrip of 240 proposals. NOT a product selection or build."""
import hashlib
import json
import re
from pathlib import Path
from prepare_translation_context import validate_baseline

ROOT=Path(__file__).resolve().parents[2]
OUT='qa/logs/draft_text_preflight_001.json'
DOC='docs/draft_text_preflight_001.md'
EXTRA=['workspace/text/translation/ui_results_menu_draft_001.json','workspace/text/translation/character_training_names_draft_001.json']

def sha(b):return hashlib.sha256(b).hexdigest()

def scan(value):
    if any(ord(c)<32 for c in value):raise ValueError('Embedded raw control')
    value.encode('utf-16le')
    tokens=[];i=0
    while i<len(value):
        c=value[i]
        if c=='\\':
            if i+1>=len(value) or value[i+1] not in 'nhfarsjtgbx':raise ValueError('Unknown escape')
            tokens.append(value[i:i+2]);i+=2;continue
        if c in '<>':
            if i!=0 or value[:5] not in ('<0.7>','<0.8>','<0.9>'):raise ValueError('Unknown or moved prefix')
            tokens.append(value[:5]);i+=5;continue
        if c in '%{}':raise ValueError('Undeclared formatting syntax')
        i+=1
    prose=value[5:] if tokens and tokens[0].startswith('<') else value
    return tokens,[s=='' for s in prose.split(r'\n')]

def validate(source,target):
    if scan(source)!=scan(target):raise ValueError('Token/blank-segment mismatch')
    if re.findall(r'\d+',source)!=re.findall(r'\d+',target):raise ValueError('Arabic numeric mismatch')
    if len(source)-len(source.rstrip(' '))!=len(target)-len(target.rstrip(' ')):raise ValueError('Trailing blank mismatch')

def recompose(raw,rows,proposals):
    out=bytearray();pos=0;plan=[]
    if set(proposals)-{r['id'] for r in rows}:raise ValueError('Unknown proposal ID')
    for r in rows:
        start=r['line_offset'];end=start+r['line_size']
        if start<pos:raise ValueError('Overlapping source spans')
        out.extend(raw[pos:start]);newstart=len(out)
        if r['id'] in proposals:
            validate(r['raw_value'],proposals[r['id']])
            replacement=(r['prefix']+proposals[r['id']]+r['suffix']).encode('utf-16le')
        else:replacement=raw[start:end]
        out.extend(replacement);plan.append((r,newstart,len(replacement)));pos=end
    out.extend(raw[pos:]);return bytes(out),plan

def verify_parse(blob,rows,proposals,plan):
    if blob[:2]!=b'\xff\xfe':raise ValueError('BOM')
    lines=blob[2:].decode('utf-16le').splitlines(keepends=True)
    if lines[0].strip()!='[strings]' or len(lines)!=len(rows)+1:raise ValueError('Header/count')
    pat=re.compile(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',re.DOTALL)
    seen=set();untouched=0
    for r,line,(_,start,size) in zip(rows,lines[1:],plan):
        m=pat.fullmatch(line)
        if not m or m['key']!=r['key'] or m['key'] in seen:raise ValueError('Key/order/duplicate')
        seen.add(m['key'])
        if m['prefix']!=r['prefix'] or m['suffix']!=r['suffix']:raise ValueError('Framing changed')
        if m['value']!=proposals.get(r['id'],r['raw_value']):raise ValueError('Decoded value mismatch')
        if blob[start:start+size]!=line.encode('utf-16le'):raise ValueError('Final range differs')
        if r['id'] not in proposals:
            if line.encode('utf-16le')!=bytes.fromhex(r['raw_line_hex']):raise ValueError('Unselected raw line changed')
            untouched+=1
    return untouched

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Use a new report revision')
    bp='workspace/text/source/global_en_strings.json';br=(ROOT/bp).read_bytes();base=json.loads(br);sp=base['source_path'];sr=(ROOT/sp).read_bytes();rows=validate_baseline(base,sr)
    previous=json.loads((ROOT/'workspace/text/reports/draft_worklist_005.json').read_bytes())
    paths=[b['draft'] for b in previous['batches']]+EXTRA
    inputs={bp:sha(br),sp:sha(sr),'workspace/text/translation/ko_strings.json':sha((ROOT/'workspace/text/translation/ko_strings.json').read_bytes())}
    proposals={};bindings=[];token_count=0
    source={r['id']:r for r in rows}
    for path in paths:
        b=(ROOT/path).read_bytes();d=json.loads(b);inputs[path]=sha(b)
        if d['source_baseline_sha256']!=sha(br):raise ValueError('Different baseline')
        for e in d['entries']:
            identity=e['id']
            if identity in proposals or identity not in source:raise ValueError('Conflicting identity')
            text=e['draft_text'];validate(source[identity]['raw_value'],text)
            tokens,blanks=scan(text);token_count+=len(tokens);proposals[identity]=text
            bindings.append(dict(id=identity,wording_id=d['draft_id']+':'+identity,draft_path=path,draft_sha256=sha(b),source_line_sha256=sha(bytes.fromhex(source[identity]['raw_line_hex'])),protected_tokens=tokens,blank_segments=blanks))
    if len(proposals)!=240:raise ValueError('Fixed scope must be240')
    no_op,plan=recompose(sr,rows,{})
    if no_op!=sr or verify_parse(no_op,rows,{},plan)!=1115:raise ValueError('Unchanged full roundtrip')
    simulated,plan=recompose(sr,rows,proposals)
    preserved=verify_parse(simulated,rows,proposals,plan)
    if preserved!=875:raise ValueError('Unchanged denominator')
    if any(sha((ROOT/p).read_bytes())!=h for p,h in inputs.items()):raise ValueError('Input changed')
    report=dict(schema_version=1,purpose='in_memory_lexical_feasibility_only_not_product_input',status='PASS',inputs=inputs,canonical_records=1115,proposal_records=240,untouched_records=preserved,protected_token_count=token_count,no_op_exact_roundtrip=True,proposal_simulation_size=len(simulated),proposal_simulation_sha256=sha(simulated),simulated_INF_saved=False,product_selection_changed=False,bindings=bindings,human_approval=False,distribution_eligible=False,runtime_verified=False,semantic_or_layout_approval=False,limits=['No INF/group/ISO/font product artifact was emitted.','Matching tokens and empty segments do not prove segment meaning preserved.','OPTION_SPACE and FC_NONE segment semantics remain unresolved.','Training title consumer/font is unresolved.','Existing ISO003 still contains only its63explicit development selections.','Glyph coverage and consumer capacity are independent gates; this simulation does not waive them.'])
    data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    with (ROOT/OUT).open('xb') as f:f.write(data)
    if (ROOT/OUT).read_bytes()!=data:raise ValueError('Report readback')
    md=['# 초안 텍스트 비적용 사전 검사001','','240개 후보의 원문 연결·UTF-16LE 직렬화·제어 토큰을 검사하고 메모리 안에서만 재구성했습니다. 실제 INF·JAM·ISO·폰트 파일을 생성하거나 선택하지 않았습니다.','',f'- 원문1,115개 전체 무변경 왕복 일치.','- 후보240개, 나머지875개 원본 행 바이트 일치.','- 키·순서·줄 경계·인용부호 프레이밍 유지.',f'- 보호 토큰{token_count}개와 빈 구간 모양 일치.','- 숫자·후행 공백·한글 UTF-16LE 인코딩 검사 통과.','','의미 이동·용어·문구·레이아웃·폰트 공급·실제 실행은 이 검사로 승인하지 않습니다. 저장 경고 OPTION_SPACE와 파이널 컷 FC_NONE의 구간 의미, 훈련 제목의 소비 경로는 별도 게이트입니다. ISO003은 기존63개만 포함합니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps({k:report[k] for k in ('status','proposal_records','untouched_records','protected_token_count','proposal_simulation_size','simulated_INF_saved')},indent=2))

if __name__=='__main__':main()
