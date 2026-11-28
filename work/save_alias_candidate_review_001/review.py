"""Independent, create-only review. --check recomputes without writing.
Host string arithmetic only, not execution of the game or proposed x86.
"""
from pathlib import Path
import json, hashlib, struct, re, sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
CHECK='--check' in sys.argv
PINS={}
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p):
    b=(ROOT/p).read_bytes(); PINS[p]=sha(b); return b
def js(p): return json.loads(read(p))
def enc(x): return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def units(s):
    b=s.encode('utf-16le','surrogatepass'); return struct.unpack('<'+'H'*(len(b)//2),b)
def f32(x): return struct.unpack('<f',struct.pack('<f',x))[0]
def keyhash(s):
    h=0
    for b in s.encode('ascii'): h=(129*h+b)&0xffffffff
    return h
def namehash(s):
    h=0
    for u in units(s): h=(h*65536+u)%((1<<48)-59)
    return '%012X'%h
def match(name,registry):
    # Independent full-string oracle, not a copy of the assembly algorithm.
    u=units(name)
    if len(u)>127 or any(x in u for x in (0,10,13)): return None
    m=re.fullmatch(r'([1-9][0-9]?)([^0-9].*)',name,flags=re.S)
    if not m: return None
    pairs={tuple(r['pair']) for r in registry if r['suffix']==m[2]}
    return next(iter(pairs)) if len(pairs)==1 else None
def validate(rows):
    seen={}
    for r in rows:
        s,p=r['suffix'],tuple(r['pair'])
        if not 1<=len(units(s))<=125 or any(x in units(s) for x in (0,10,13)): raise ValueError('suffix')
        if p[0] not in range(7) or p[1] not in (0,2): raise ValueError('pair')
        if s in seen and seen[s]!=p: raise ValueError('ambiguity')
        seen[s]=p
    return seen
def packed(rows):
    seen=validate(rows); out=[]
    for s,(stage,mode) in seen.items(): out.extend([256+len(units(s)),257+2*stage+mode//2,*units(s)])
    return out+[256]
def unpack(w):
    out=[]; i=0
    while i<len(w):
        n=w[i]-256
        if n==0:
            if i!=len(w)-1: raise ValueError('tail')
            validate(out); return out
        if not 1<=n<=125 or i+2+n>len(w): raise ValueError('length')
        code=w[i+1]-257
        if code not in range(14): raise ValueError('code')
        b=struct.pack('<'+'H'*n,*w[i+2:i+2+n]); out.append(dict(suffix=b.decode('utf-16le','surrogatepass'),pair=[code//2,2*(code%2)])); i+=n+2
    raise ValueError('terminator')
def reject(fn):
    try: fn()
    except ValueError: return True
    raise AssertionError('required rejection')

def run():
    if CHECK:
        for p,h in json.loads((OUT/'pins.json').read_bytes()).items(): assert sha((ROOT/p).read_bytes())==h,('pin drift',p)
    a=js('workspace/text/translation/save_alias_authored_001.json')
    assert PINS['workspace/text/translation/save_alias_authored_001.json']=='05ff0976b99d94ee467212cfde56cfc916596630e0a363cff50aee10df1e1b97'
    c=js(a['context']); assert PINS[a['context']]==a['context_sha256']
    for p in a['additional_source_context']: read(p)
    for folder in ('work/save_alias_compatibility_design_002','work/save_alias_machinecode_verify_001'):
        for p in sorted((ROOT/folder).iterdir()):
            if p.is_file(): read(p.relative_to(ROOT).as_posix())
    ctx=js('work/analysis/level_save_alias_context_002.json')
    comp=js('work/analysis/level_save_alias_compatibility_001.json')
    cat=js('workspace/text/reports/draft_worklist_015.json'); current={e['id']:e for e in cat['records']}
    read('workspace/text/translation/level_titles_draft_001.json')
    source=js('workspace/text/source/global_en_strings.json')
    xbe=read('extracted/disc/default.xbe'); assert sha(xbe)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
    for x in ctx['evidence']+comp['evidence']:
        b=bytes.fromhex(x['bytes_hex']); assert xbe[x['file_offset']:x['file_offset']+len(b)]==b
    for r in ctx['pointer_table']: assert xbe[r['file_offset']:r['file_offset']+4]==bytes.fromhex(r['bytes_hex'])
    byid={e['id']:e for e in ctx['entries']}; front={e['id']:e for e in c['entries']}
    assert len(a['entries'])==len(byid)==14 and len({e['id'] for e in a['entries']})==14
    registry=[]; hashes={}; source_checks=0
    for locale in ('en','fr','de'):
        raw=read(f'extracted/jam/global_{locale}/strings.inf'); sep=ctx['separator_records'][locale]; assert sep['text']=='.'
        b=bytes.fromhex(sep['raw_line_hex']); assert raw[sep['line_offset']:sep['line_offset']+len(b)]==b
        keys=re.findall(r'^([A-Za-z0-9_]+)\s*=',raw.decode('utf-16'),re.M)
        groups={}
        for k in keys: groups.setdefault(keyhash(k),[]).append(k)
        hashes[locale]=dict(key_count=len(keys),proposed_key='KRSC1',proposed_hash=f'{keyhash("KRSC1"):08X}',proposed_collisions=groups.get(keyhash('KRSC1'),[]),existing_hash_collisions=[v for v in groups.values() if len(set(v))>1])
        assert not hashes[locale]['proposed_collisions']
        for e in ctx['entries']:
            v=e['languages'][locale]; b=bytes.fromhex(v['raw_line_hex']); assert raw[v['line_offset']:v['line_offset']+v['line_size']]==b and sha(b)==v['raw_line_sha256']
            assert front[e['id']]['languages'][locale]['raw_value']==v['text']
            registry.append(dict(origin=locale,id=e['id'],pair=[e['table_row']['level_index'],e['table_row']['mode_index']],suffix=sep['text']+' '+v['text'],source_sha256=sha(b))); source_checks+=1
    abc=read('work/simple_expanded_candidate_005/assets/fe_font_simple.abc')
    manifest=js('work/simple_expanded_candidate_005/assets/manifest.json')
    assert sha(abc)==manifest['payload_hashes']['fe_font_simple.abc']
    h=struct.unpack_from('<7I',abc); assert len(abc)==28+24*h[6]; glyph={}
    for i in range(h[6]):
        *uv,left,width,advance,cp=struct.unpack_from('<4f3hH',abc,28+24*i)
        rec=dict(left=left,width=width,advance=advance,uv=uv)
        if cp in glyph: assert cp==127 and all(glyph[cp][k]==rec[k] for k in ('left','width','advance'))
        else: glyph[cp]=rec
    styles=read('extracted/jam/global_en/fontstyle.txt'); block=re.search(rb'CFontStyleTemplate\s+STYLE_FINAL_CUT_TITLE\s*\{[^}]*\}',styles).group()
    assert b'FONT_SIMPLE' in block and re.search(rb'FontScale\s*\(\s*0\.9\s*\)',block)
    scale=f32(.9); metrics=[]; control=[]; titles=[]
    for e in a['entries']:
        original=byid[e['id']]; text=e['draft_text']; pair=[e['stage'],e['mode']]
        assert pair==[original['table_row']['level_index'],original['table_row']['mode_index']]
        assert not any(ch in text for ch in '\\"<>\r\n\x00') and text==text.strip()
        assert original['languages']['en']['text']==original['languages']['en']['text'].strip()
        assert not front[e['id']]['languages']['en']['controls']
        assert text.endswith(' 촬영') and e['id'] not in current
        control.append(dict(id=e['id'],english_source_controls=[],candidate_controls=[],stage_mode=pair,pass_check=True))
        registry.append(dict(origin='candidate_current_not_shipped',id=e['id'],pair=pair,suffix='. '+text))
        title=original['related_full_title_candidate']; assert current[title['id']]['draft_text']==title['text']
        titles.append(dict(id=e['id'],current_title_id=title['id'],current_title=title['text'],candidate=text,exact_title_plus_shoot=text==title['text']+' 촬영'))
        cases=[]
        for slot in range(1,100):
            name=str(slot)+'. '+text; missing=sorted(set(ch for ch in name if ord(ch) not in glyph)); pen=0.0
            if not missing:
                for ch in name:
                    g=glyph[ord(ch)]; pen=f32(pen+f32(g['left']*scale)); pen=f32(pen+f32(g['advance']*scale))
            cases.append(dict(slot=slot,utf16_units=len(units(name)),missing=missing,width=pen if not missing else None,height=f32(h[1]*scale) if not missing else None))
        metrics.append(dict(id=e['id'],text=text,slots=cases,max_units=max(r['utf16_units'] for r in cases),max_width=max((r['width'] for r in cases if r['width'] is not None),default=None),missing=sorted({ch for r in cases for ch in r['missing']})))
    assert len(registry)==56 and source_checks==42
    seen=validate(registry); w=packed(registry); assert validate(unpack(w))==seen
    assert all(u not in (0,10,13) for u in w)
    positives=[]; hashgroups={}
    for r in registry:
        for slot in range(1,100):
            name=str(slot)+r['suffix']; before=name.encode('utf-16le'); got=match(name,registry); assert got==tuple(r['pair']) and name.encode('utf-16le')==before
            hv=namehash(name); hashgroups.setdefault(hv,set()).add(name)
            positives.append(dict(origin=r['origin'],id=r['id'],slot=slot,pair=list(got),name_hash=hv,full_units=len(units(name))))
    collisions=[dict(hash=k,names=sorted(v)) for k,v in hashgroups.items() if len(v)>1]
    negative=[]
    sample=registry[0]['suffix']
    for label,name in [('zero','0'+sample),('leading_zero','01'+sample),('signed','+1'+sample),('slot100','100'+sample),('prefix','X1'+sample),('substring','1. foreign '+sample),('suffix','1'+sample+' X'),('case','1'+sample.lower()),('empty',''),('raw_lf','1.\nX'),('nul','1'+sample+'\0'),('surrogate','1.\ud800'),('unknown','1. UNKNOWN')]:
        assert match(name,registry) is None; negative.append(label)
    for r in registry:
        if r['origin']=='fr':
            assert '\\n' in r['suffix'] and '"' in r['suffix']; assert match('1'+r['suffix'].replace('\\n','\n'),registry) is None; negative.append('literal_escape_'+r['id'])
        if r['suffix'].endswith(' '): assert match('1'+r['suffix'].rstrip(),registry) is None; negative.append('trim_'+r['id'])
    ambiguous=[dict(suffix='. SAME',pair=[0,0]),dict(suffix='. SAME',pair=[6,2])]
    assert match('99. SAME',ambiguous) is None; reject(lambda:validate(ambiguous))
    same=[dict(suffix='. SAME',pair=[0,0])]*2; assert match('99. SAME',same)==(0,0) and len(validate(same))==1
    nested=[dict(suffix='. A',pair=[0,0]),dict(suffix='. A B',pair=[6,2])]; assert match('9. A B',nested)==(6,2)
    boundary=[dict(suffix='. '+'가'*123,pair=[6,2])]; assert len(units('99'+boundary[0]['suffix']))==127 and match('99'+boundary[0]['suffix'],boundary)==(6,2)
    assert match('999'+boundary[0]['suffix'],boundary) is None
    reject(lambda:validate([dict(suffix='. '+'가'*124,pair=[6,2])]))
    for bad in ('\0','\r','\n'): reject(lambda:validate([dict(suffix='. '+bad,pair=[0,0])]))
    for bad in ([],[257],[256,1],[382,257,65],[257,271,65,256]): reject(lambda:unpack(bad))
    assert not a['human_approval'] and not a['selected_for_build'] and not a['shipped_alias_generation']
    result=dict(status='INDEPENDENT_REVIEW_ONLY',approvals=dict(terms=False,human=False,runtime=False,release=False,build_selection=False),source_line_checks=source_checks,source_windows_rechecked=len(ctx['evidence'])+len(comp['evidence']),table_cells_rechecked=len(ctx['pointer_table']),controls=control,title_links=titles,registry=registry,metrics=dict(font='SIMPLE005 actual ABC',style=20,scale=scale,header=list(h),single_row_height=f32(h[1]*scale),numeric_model='Float32 sequential left/advance model; not exact x87/GPU execution',rows=metrics),tests=dict(positive_count=len(positives),original_cases=42*99,candidate_cases=14*99,positive_cases_sha256=sha(enc(positives)),positive_cases=positives,negative_cases=negative,ambiguity_rejected=True,same_pair_duplicates_deduplicated=True,nested_exact_matching=True,boundary127_accepted=True,boundary128_rejected=True,malformed_table_cases=5,preserved_literal_escapes_quotes_spaces=True,hash_key_checks=hashes,name_hash_collisions=collisions,hash_collision_domain='Exactly 56 registered names x slots1..99 only',packed_units=len(w),packed_bytes=2*len(w),packed_roundtrip=True,actual_saves_accessed=False,machinecode_executed=False),limits=['No actual save access, UI, emulator, parser execution, machine-code execution or product integration.','Original Name/path/sort unchanged is an oracle property, not observation of the proposed hook.','No renderer fitting width is established; metrics are not clipping/row/interaction approval.','Finite hash noncollision does not prove absence of foreign-name or arbitrary-generation collisions.'])
    read(Path(__file__).relative_to(ROOT).as_posix())
    read('work/save_alias_candidate_review_001/REVIEW.md')
    for p,hsh in PINS.items(): assert sha((ROOT/p).read_bytes())==hsh,('changed input',p)
    outputs={'report.json':enc(result),'pins.json':enc(dict(sorted(PINS.items())))}
    for name,b in outputs.items():
        if CHECK: assert (OUT/name).read_bytes()==b,('output drift',name)
        else:
            with (OUT/name).open('xb') as f:f.write(b)
            assert (OUT/name).read_bytes()==b
    print(json.dumps(dict(positives=len(positives),negative_cases=len(negative),max_units=max(r['max_units'] for r in metrics),missing=[(r['id'],r['missing']) for r in metrics if r['missing']],max_width=max(r['max_width'] or 0 for r in metrics),hash_collisions=collisions,packed_units=len(w),check=CHECK)))
if __name__=='__main__': run()
