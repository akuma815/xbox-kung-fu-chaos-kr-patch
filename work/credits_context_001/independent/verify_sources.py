"""Independent fixed-source checks; only this directory receives new reports."""
from pathlib import Path
import hashlib, json, re, struct, difflib

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
EXPECTED = {'en':'565fea8e7810ac67858a4de82a8e28bf341ea38786b1240caf6d6f1b0f1e931a',
            'fr':'6d9a0550c03c5baee391440c4690d79c0b86b0bb33639ac5d0ed06a8491945dc',
            'de':'bcb9d5c47c712e889d3671a35b89bae171bf523845d282df2cf11325dde10784'}
sha=lambda b:hashlib.sha256(b).hexdigest()
f32=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]

def parse(b, expected):
    assert sha(b)==expected, 'Source identity changed'
    assert b[:2]==b'\xff\xfe' and len(b)%2==0
    text=b[2:].decode('utf-16le')
    assert '\0' not in text and text.endswith('\r\n')
    assert '\n' not in text.replace('\r\n','') and '\r' not in text.replace('\r\n','')
    rows=text.split('\r\n')[:-1]
    assert b'\xff\xfe'+''.join(r+'\r\n' for r in rows).encode('utf-16le')==b
    slots={};style={};display=[];controls=[];y=0
    for n,row in enumerate(rows,1):
        body=row; token=None
        if row.startswith('{'):
            token,body=row.split('}',1);token+='}'
            if token.startswith('{t'):
                assert re.fullmatch(r'\{t[0-7]\}',token)
                style=slots[int(token[2])].copy()
            else:
                m=re.fullmatch(r'\{hc f([0-3]) s([0-9.]+) r([0-9.]+) +g([0-9.]+) +b([0-9.]+) +T([0-7])\}',token)
                assert m, token
                font,scale,r,g,blue,slot=m.groups()
                style=dict(font=int(font),scale=f32(float(scale)),rgb=[int(float(c)*255) for c in (r,g,blue)])
                slots[int(slot)]=style.copy()
            controls.append(dict(row=n,token=token))
        if token and not body:continue
        assert len(body.encode('utf-16le'))//2<=79
        assert not any(c in body for c in '\\<>\0{}')
        display.append(dict(row=n,text=body,font=style['font'],scale=style['scale'],y=y,units=len(body.encode('utf-16le'))//2))
        y=f32(y+20*style['scale'])
    assert len(display)<=512
    return dict(sha256=sha(b),bytes=len(b),physical_rows=len(rows),display_rows=len(display),
                max_units=max(r['units'] for r in display),extent=y,max_scroll=f32(y-480),
                rows=rows,display=display,controls=controls)

def main():
    inputs={};result={}
    for lang,digest in EXPECTED.items():
        rel=f'extracted/jam/front_end_{lang}/credits.inf';b=(ROOT/rel).read_bytes();inputs[rel]=sha(b)
        result[lang]=parse(b,digest)
    en=result['en']; assert len(en['rows'])==373
    manifest_rel='workspace/text/source/frontend_en_longtext_001.json'
    b=(ROOT/manifest_rel).read_bytes();inputs[manifest_rel]=sha(b)
    a=next(a for a in json.loads(b)['assets'] if a['name']=='credits.inf')
    rebuilt=bytes.fromhex(a['bom_hex'])+b''.join(bytes.fromhex(r['raw_hex']) for r in a['rows'])
    assert sha(rebuilt)==EXPECTED['en']
    assert [r['source_text'] for r in a['rows']]==en['rows']
    mutations=[]
    for label,change in [('BOM',lambda b:b'\x00\x00'+b[2:]),('name',lambda b:b.replace('Peter G. Kim'.encode('utf-16le'),'Peter X. Kim'.encode('utf-16le'))),('legal',lambda b:b.replace('2003'.encode('utf-16le'),'2004'.encode('utf-16le'),1)),('style',lambda b:b.replace('{t6}'.encode('utf-16le'),'{t2}'.encode('utf-16le'),1)),('trailing_space',lambda b:b.replace('T5} \r\n'.encode('utf-16le'),'T5}\r\n'.encode('utf-16le'))),('truncate',lambda b:b[:-2])]:
        mutated=change(rebuilt);assert mutated!=rebuilt
        try:parse(mutated,EXPECTED['en'])
        except AssertionError:mutations.append(label)
        else:raise AssertionError('Mutation accepted: '+label)
    assert any(r['row']==6 and r['text']==' ' for r in en['display'])
    final_control_row=next(i+1 for i,r in reversed(list(enumerate(en['rows']))) if r=='{t1}')
    assert not any(r['row']==final_control_row for r in en['display'])
    diffs={}
    for lang in ['fr','de']:
        diffs[lang]=[dict(kind=t,en_rows=[i+1,j],other_rows=[k+1,m],en=en['rows'][i:j],other=result[lang]['rows'][k:m])
                     for t,i,j,k,m in difflib.SequenceMatcher(a=en['rows'],b=result[lang]['rows'],autojunk=False).get_opcodes() if t!='equal']
        assert '{t2}Peter G. Kim (Volt)' not in result[lang]['rows']
        assert result[lang]['rows'][71]=='{t2}Jason Evans'
    for rel,digest in inputs.items():assert sha((ROOT/rel).read_bytes())==digest
    report=dict(status='PASS',scope='Independent original-source bytes and source-only SCROLLY model; not runtime or Korean layout proof',
                protected_inputs=inputs,sources=result,full_language_differences=diffs,
                rejected_mutations=mutations,mutation_limit='Fixed-revision identity checks reject changes, not a general target authoring validator.')
    raw=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    out=HERE/'independent_sources.json'
    if out.exists():assert out.read_bytes()==raw,'Reproduction mismatch'
    else:
        with out.open('xb') as f:f.write(raw)
        assert out.read_bytes()==raw
    print(json.dumps(dict(status='PASS',reproduction_sha256=sha(raw),sources={k:{s:v[s] for s in ['bytes','physical_rows','display_rows','max_units','extent','max_scroll']} for k,v in result.items()},rejected_mutations=mutations),indent=2))

if __name__=='__main__':main()
