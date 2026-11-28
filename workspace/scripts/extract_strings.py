"""Create a protected survey extraction and untranslated ledger; not a product build."""
import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    source=ROOT/'extracted/jam/global_en/strings.inf';raw=source.read_bytes()
    if raw[:2]!=b'\xff\xfe':raise ValueError('Expected UTF-16LE BOM')
    text=raw[2:].decode('utf-16le');lines=text.splitlines(keepends=True)
    if lines[0].strip()!='[strings]':raise ValueError('Unexpected table header')
    offset=2+len(lines[0].encode('utf-16le'));rows=[];seen=set();rebuilt=bytearray(raw[:offset])
    pattern=re.compile(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',re.DOTALL)
    for line in lines[1:]:
        m=pattern.fullmatch(line)
        if not m or m['key'] in seen:raise ValueError('Invalid or duplicate record')
        seen.add(m['key']);line_bytes=line.encode('utf-16le')
        row=dict(id='global_en:'+m['key'],key=m['key'],line_offset=offset,line_size=len(line_bytes),raw_line_hex=line_bytes.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix'])
        if (row['prefix']+row['raw_value']+row['suffix']).encode('utf-16le')!=line_bytes:raise ValueError('Lexical roundtrip failed')
        rebuilt.extend(bytes.fromhex(row['raw_line_hex']));offset+=len(line_bytes);rows.append(row)
    if bytes(rebuilt)!=raw or offset!=len(raw):raise ValueError('Full table roundtrip failed')
    baseline=dict(schema_version=1,phase='survey_extraction_not_build_contract',source_path='extracted/jam/global_en/strings.inf',source_sha256=sha(raw),encoding='UTF-16LE BOM',record_count=len(rows),scope='Only global_en strings.inf; not all game text',control_semantics='unresolved; raw value and lexical framing preserved without interpretation',records=rows)
    dest=ROOT/'workspace/text/source/global_en_strings.json';blob=(json.dumps(baseline,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    if dest.exists() and dest.read_bytes()!=blob:raise FileExistsError('Protected baseline differs; explicit migration required')
    if not dest.exists():dest.write_bytes(blob)
    ledger=ROOT/'workspace/text/translation/ko_strings.json'
    if not ledger.exists():
        obj=dict(schema_version=1,phase='untranslated_survey_ledger_not_build_input',source_baseline='workspace/text/source/global_en_strings.json',source_baseline_sha256=sha(blob),entries=[dict(id=r['id'],translation='',review_state='untranslated',notes='') for r in rows])
        ledger.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    current=json.loads(ledger.read_text(encoding='utf-8'))
    if current['source_baseline_sha256']!=sha(blob) or {r['id'] for r in current['entries']}!={r['id'] for r in rows}:raise ValueError('Ledger baseline or IDs mismatch')
    result=dict(source_sha256=sha(raw),source_baseline_sha256=sha(blob),record_count=len(rows),unique_keys=len(seen),unchanged_roundtrip=True,control_semantics_verified=False,game_consumer_verified=False,translation_ledger_preserved=True)
    (ROOT/'work/analysis/strings_extraction_verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()