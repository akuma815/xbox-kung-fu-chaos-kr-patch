"""Read-only fixed-revision long-text extraction. No UI, translation, or repacking."""
import base64
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
NAMES = ['credits.inf'] + ['specialcasttext' + s + '.inf' for s in ('ang','cap','chi','cho','lam','luc','nin','spa','xui')]
SOURCE_SHA = '3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'

def sha(b): return hashlib.sha256(b).hexdigest()
def enc(s): return s.encode('utf-16le', errors='surrogatepass')
def readj(p): return json.loads(p.read_text(encoding='utf-8'))

def parse(name, raw):
    if not raw.startswith(b'\xff\xfe') or len(raw) % 2:
        raise ValueError('Expected even-sized UTF-16LE BOM member')
    text = raw[2:].decode('utf-16le', errors='surrogatepass')
    # Only CRLF is adopted as a physical delimiter; never infer logical entries.
    if '\r' in text.replace('\r\n','') or '\n' in text.replace('\r\n',''):
        raise ValueError('Unsupported line delimiter')
    rows=[]; offset=2
    parts=text.split('\r\n')
    for index, body in enumerate(parts):
        ending='\r\n' if index < len(parts)-1 else ''
        if index==len(parts)-1 and not body: break
        data=enc(body+ending); segments=[]; cursor=0
        for match in re.finditer(r'\{[^{}]*\}',body):
            if match.start()>cursor: segments.append(('text_candidate',body[cursor:match.start()]))
            segments.append(('brace_control_candidate',match.group()))
            cursor=match.end()
        if cursor<len(body):segments.append(('text_candidate',body[cursor:]))
        if ending:segments.append(('line_delimiter',ending))
        pos=offset; parsed=[]
        for kind,value in segments:
            bs=enc(value)
            parsed.append(dict(kind=kind,offset=pos,size=len(bs),raw_hex=bs.hex(),decoded=value,
                               token_policy=None if kind!='text_candidate' else None,
                               consumer_semantics='unresolved'))
            pos+=len(bs)
        if pos!=offset+len(data):raise ValueError('Segment boundary mismatch')
        rows.append(dict(id=f'front_end_en/{name}@{offset:08x}',order=index,offset=offset,size=len(data),
                         raw_hex=data.hex(),source_text=body,line_ending=ending,segments=parsed,
                         translation_state='untranslated',translation_eligible=False,distribution_eligible=False,
                         blocker='Consumer token semantics, logical translation boundaries, and layout unverified'))
        offset+=len(data)
    if offset!=len(raw):raise ValueError('Uncovered bytes')
    artifact=dict(name=name,sha256=sha(raw),size=len(raw),encoding_representation='UTF-16LE with surrogatepass; runtime semantics not asserted',
                  bom_hex='fffe',rows=rows)
    if rebuild(artifact)!=raw:raise ValueError('Roundtrip mismatch')
    return artifact

def rebuild(a):
    out=bytes.fromhex(a['bom_hex']); ids=set()
    for index,r in enumerate(a['rows']):
        if r['order']!=index or r['offset']!=len(out) or r['id'] in ids:raise ValueError('Order/offset/ID mismatch')
        ids.add(r['id']); raw=bytes.fromhex(r['raw_hex'])
        if len(raw)!=r['size'] or enc(r['source_text']+r['line_ending'])!=raw:raise ValueError('Protected text mismatch')
        pos=r['offset']; chunks=[]
        for segment in r['segments']:
            b=bytes.fromhex(segment['raw_hex'])
            if segment['offset']!=pos or segment['size']!=len(b) or enc(segment['decoded'])!=b:raise ValueError('Protected segment mismatch')
            chunks.append(b);pos+=len(b)
        if b''.join(chunks)!=raw:raise ValueError('Segment roundtrip mismatch')
        out+=raw
    if len(out)!=a['size'] or sha(out)!=a['sha256']:raise ValueError('Identity mismatch')
    return out

def main():
    profile=readj(ROOT/'workspace/config/source_profile.json')
    manifest=readj(ROOT/'work/analysis/extraction_manifest.json')
    inventory=readj(ROOT/'work/analysis/disc_inventory.json')
    if profile['source']['sha256']!=SOURCE_SHA or inventory['source_sha256']!=SOURCE_SHA:raise ValueError('Unsupported revision')
    jam=next(c for c in readj(ROOT/'work/analysis/jam_containers.json')['containers'] if c['container']=='front_end_en.group')
    container=(ROOT/'extracted/disc/front_end_en.group').read_bytes()
    expected=next(x['sha256'] for x in manifest['files'] if x['member']=='front_end_en.group')
    if sha(container)!=expected or sha(container)!=jam['sha256']:raise ValueError('Container baseline mismatch')
    members={m['name']:m for m in jam['members']};directory=ROOT/'extracted/jam/front_end_en'
    found=sorted(f.name for f in directory.glob('specialcasttext*.inf'))
    if found!=NAMES[1:]:raise ValueError('Unexpected cast file population')
    refs={n:[] for n in NAMES}
    for m in jam['members']:
        if not m['name'].endswith('.fes'):continue
        b=container[m['offset']:m['offset']+m['size']]
        if sha(b)!=m['sha256']:raise ValueError('FES baseline mismatch')
        for match in re.finditer(rb'textfile="([^"\r\n]+)"',b):
            n=match[1].decode('ascii')
            if n in refs:refs[n].append(dict(member=m['name'],member_sha256=sha(b),byte_offset=match.start(),raw_hex=match[0].hex(),evidence='FES textfile attribute; runtime reachability unverified'))
    assets=[]; summaries=[]
    for name in NAMES:
        m=members[name];raw=(directory/name).read_bytes()
        if sha(raw)!=m['sha256'] or container[m['offset']:m['offset']+m['size']]!=raw:raise ValueError('Member baseline mismatch')
        if not refs[name]:raise ValueError('Missing independent textfile reference')
        a=parse(name,raw);a['container_offset']=m['offset'];a['jam_record_offset']=m['record_offset'];a['references']=refs[name]
        a['scope_decision']=dict(status='needs_human_review',excluded=False,candidate='Review credits, names, copyright notices and song attributions separately; no translation/exclusion selected' if name=='credits.inf' else 'Character biography localization candidate; no wording selected')
        assets.append(a)
        kinds=Counter(s['kind'] for r in a['rows'] for s in r['segments'])
        payload=[s['decoded'] for r in a['rows'] for s in r['segments'] if s['kind']=='text_candidate']
        summaries.append(dict(name=name,bytes=len(raw),utf16_units_excluding_bom=(len(raw)-2)//2,physical_rows=len(a['rows']),blank_rows=sum(not r['source_text'].strip() for r in a['rows']),text_bearing_rows=sum(any(s['kind']=='text_candidate' and s['decoded'].strip() for s in r['segments']) for r in a['rows']),text_candidate_units=sum(len(enc(s))//2 for s in payload),brace_candidates=kinds['brace_control_candidate'],references=len(refs[name]),roundtrip=True))
    artifact=dict(schema_version=1,baseline_id='frontend-en-longtext-001',source_sha256=SOURCE_SHA,container='front_end_en.group',container_sha256=sha(container),protected_fields='Entire artifact is extractor-owned. No translated wording.',boundary_scope='BOM and physical CRLF rows, not confirmed logical translation units',runtime_verified=False,assets=assets)
    # JSON serialization is part of the tested transformation boundary.
    serialized=(json.dumps(artifact,ensure_ascii=True,indent=2)+'\n').encode('utf-8')
    decoded=json.loads(serialized)
    for a in decoded['assets']:
        if rebuild(a)!=(directory/a['name']).read_bytes():raise ValueError('JSON roundtrip mismatch')
    report=dict(status='SOURCE_PRESERVATION_PASS_CONSUMER_SEMANTICS_UNRESOLVED',source_sha256=SOURCE_SHA,container_sha256=sha(container),scope='Exactly credits.inf plus nine specialcasttext*.inf in front_end_en.group; not whole game',file_count=len(assets),confirmed_textfile_reference_count=sum(x['references'] for x in summaries),source_bytes=sum(x['bytes'] for x in summaries),physical_rows=sum(x['physical_rows'] for x in summaries),text_bearing_rows=sum(x['text_bearing_rows'] for x in summaries),text_candidate_units=sum(x['text_candidate_units'] for x in summaries),brace_candidates=sum(x['brace_candidates'] for x in summaries),physical_extraction_resolved_files=10,consumer_semantics_unresolved_files=10,excluded_files=0,logical_translation_unit_count=None,all_byte_roundtrip=True,json_roundtrip=True,source_artifact_sha256=sha(serialized),runtime_verified=False,files=summaries,limits=['Physical rows are not semantic translation units or exact translation workload.','Brace/control argument consumption and line layout remain unresolved; no token policy assigned.','No copyright/credit exclusion adopted.','Other containers, literals and screens are outside this survey, not excluded from localization.'])
    outputs={ROOT/'workspace/text/source/frontend_en_longtext_001.json':serialized,ROOT/'work/analysis/frontend_longtext_extraction_001.json':(json.dumps(report,ensure_ascii=True,indent=2)+'\n').encode()}
    for path,data in outputs.items():
        if path.exists():raise FileExistsError('Refuse existing output: '+str(path))
    for path,data in outputs.items():
        with path.open('xb') as stream:stream.write(data)
        if path.read_bytes()!=data:raise ValueError('Output readback mismatch')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
