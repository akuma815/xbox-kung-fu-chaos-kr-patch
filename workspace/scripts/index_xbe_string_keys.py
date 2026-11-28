"""Index exact terminated key strings and pointer candidates, not executed paths."""
import collections
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def exact_key_hits(blob, key):
    hits=[]
    for encoding,unit in [('ascii',1),('utf-16le',2)]:
        needle=key.encode(encoding)+b'\0'*unit
        start=0
        while (pos:=blob.find(needle,start))!=-1:
            if pos==0 or (pos>=unit and blob[pos-unit:pos]==b'\0'*unit):
                hits.append(dict(encoding=encoding,file_offset=pos,byte_length=len(needle)))
            start=pos+1
    return hits


def parse_sections(blob):
    if blob[:4]!=b'XBEH':raise ValueError('Expected XBE')
    base=struct.unpack_from('<I',blob,0x104)[0]
    count,table_va=struct.unpack_from('<II',blob,0x11c)
    table=table_va-base
    if not 0<count<128 or table<0 or table+count*56>len(blob):raise ValueError('Section table bounds')
    sections=[]
    for index in range(count):
        fields=struct.unpack_from('<9I',blob,table+index*56)
        flags,va,vsize,offset,size=fields[:5]
        if offset+size>len(blob) or size>vsize:raise ValueError('Section raw bounds')
        sections.append(dict(index=index,flags=flags,virtual_address=va,virtual_size=vsize,file_offset=offset,raw_size=size,executable=bool(flags&4)))
    return sections


def mapped_address(sections,offset,length=1):
    matches=[s for s in sections if s['file_offset']<=offset and offset+length<=s['file_offset']+s['raw_size']]
    if len(matches)!=1:return None
    s=matches[0]
    return dict(section_index=s['index'],virtual_address=s['virtual_address']+offset-s['file_offset'],executable=s['executable'])


def main():
    out=ROOT/'workspace/text/reports/xbe_string_keys_001.json'
    if out.exists():raise FileExistsError(out)
    source=ROOT/'workspace/text/source/global_en_strings.json'
    ledger=ROOT/'workspace/text/translation/ko_strings.json'
    source_raw,ledger_raw=source.read_bytes(),ledger.read_bytes()
    baseline=json.loads(source_raw)
    context_path=ROOT/'workspace/text/reports/translation_context_001/context_index.json'
    context_raw=context_path.read_bytes();context=json.loads(context_raw)
    if context['source_baseline_sha256']!=sha(source_raw):raise ValueError('Context baseline mismatch')
    context_by_id={r['id']:r for r in context['records']}
    xbe_path=ROOT/'extracted/disc/default.xbe';xbe=xbe_path.read_bytes()
    manifest=json.loads((ROOT/'work/analysis/extraction_manifest.json').read_bytes())
    expected=next(r['sha256'] for r in manifest['files'] if r['member']=='default.xbe')
    if sha(xbe)!=expected:raise ValueError('XBE source identity mismatch')
    sections=parse_sections(xbe);records=[]
    for row in baseline['records']:
        occurrences=exact_key_hits(xbe,row['key'])
        for occurrence in occurrences:
            mapping=mapped_address(sections,occurrence['file_offset'],occurrence['byte_length'])
            occurrence['mapping']=mapping;occurrence['absolute_pointer_byte_candidates']=[]
            if mapping:
                needle=struct.pack('<I',mapping['virtual_address']);start=0
                while (pos:=xbe.find(needle,start))!=-1:
                    location=mapped_address(sections,pos,4)
                    occurrence['absolute_pointer_byte_candidates'].append(dict(file_offset=pos,mapping=location,
                        file_aligned_4=(pos%4==0), evidence='matching_32bit_bytes_only_not_instruction_or_consumption_proof'))
                    start=pos+1
        records.append(dict(id=row['id'],key=row['key'],fes_linked=bool(context_by_id[row['id']]['fes_references']),
            xbe_occurrences=occurrences,executed_consumer_verified=False))
    unresolved=[r['id'] for r in records if not r['fes_linked'] and not r['xbe_occurrences']]
    summary=dict(source_records=len(records),xbe_key_records=sum(bool(r['xbe_occurrences']) for r in records),
        previously_fes_unlinked_with_xbe_key=sum(bool(r['xbe_occurrences']) and not r['fes_linked'] for r in records),
        fes_or_xbe_static_evidence_records=sum(bool(r['xbe_occurrences']) or r['fes_linked'] for r in records),
        no_fes_or_exact_xbe_key_records=len(unresolved),
        keys_with_pointer_byte_candidates=sum(any(o['absolute_pointer_byte_candidates'] for o in r['xbe_occurrences']) for r in records))
    result=dict(schema_version=1,purpose='static_context_supplement_not_runtime_coverage',
        source_baseline_sha256=sha(source_raw),context_index_sha256=sha(context_raw),xbe_sha256=sha(xbe),
        sections=sections,summary=summary,records=records,unresolved_ids=unresolved,
        limitations=['A key stored in XBE does not prove execution, consumer identity, or text rendering.',
            'Pointer matches are raw byte candidates and may be data or coincidences, not verified xrefs.',
            'Unresolved IDs may be selected by hashes, computed names or unscanned assets; do not exclude as unused.',
            'No translation, runtime execution, or build input eligibility is generated.'])
    if source.read_bytes()!=source_raw or ledger.read_bytes()!=ledger_raw:raise RuntimeError('Protected input changed')
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if json.loads(out.read_bytes())!=result:raise ValueError('Readback mismatch')
    print(json.dumps(dict(summary=summary,output_sha256=sha(out.read_bytes()),source_and_ledger_preserved=True),indent=2))


if __name__=='__main__':main()
