"""Frozen753 source joins, fresh004 metrics and whole-unit diagnostics. File-only.

No font, prose, canonical, prior-report, ISO, UI, process or live-doc changes.
Only --write creates the two new reports, exclusively. All inputs are rehashed.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import math
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_015.py'
TEST = 'tests/test_ui_font_requirements_015.py'
PINFILE = 'workspace/scripts/ui_font_requirements_015_pins.json'
OUT = 'work/analysis/ui_font_requirements_015.json'
DOC = 'docs/ui_font_requirements_015.md'
OLD = 'work/analysis/ui_font_requirements_014.json'
CAT = 'workspace/text/reports/draft_worklist_014.json'
HELPER = 'workspace/scripts/draft_checkpoint_006.py'
EPI = 'work/epilogue_rewards_package_001/context.json'
TRAIN = 'work/training_menu_package_001/context.json'
TRACE = 'work/epilogue_reward_context_001/consumer_trace/'
ACCEPT = 'work/font_candidates_004_independent_verify/acceptance.json'
CAPACITY = 'work/font_candidates_004_independent_verify/future_capacity_addendum.json'
sys.path.insert(0, str(ROOT / 'workspace/scripts'))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n').encode()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT/path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rep(chars):
    chars = ''.join(sorted(set(chars)))
    return dict(characters=chars, codepoints=[f'U+{ord(c):04X}' for c in chars],
                count=len(chars), hangul_count=sum('\uac00' <= c <= '\ud7a3' for c in chars))


def f32(v):
    return struct.unpack('<f', struct.pack('<f', v))[0]


def controlled(text):
    prefix = re.match(r'^<0\.[789]>', text)
    multiplier = float(prefix.group()[1:-1]) if prefix else 1.0
    body = text[prefix.end():] if prefix else text
    assert not re.search(r'[<>{}\r\n]', body), 'Unproved control grammar'
    controls = re.findall(r'\\.', body)
    assert all(t in ['\\n']+['\\'+c for c in 'hfarsjtgbx'] for t in controls)
    assert body.count('\\') == len(controls)
    return body, multiplier, ([prefix.group()] if prefix else [])+controls


def abc(raw):
    h = struct.unpack_from('<7I', raw)
    assert len(raw) == 28+24*h[6]
    g = {}
    all_records = []
    for i in range(h[6]):
        u,v,u1,v1,a,b,c,cp = struct.unpack_from('<4f3hH', raw, 28+24*i)
        item = dict(codepoint=cp, record_index=i, left=a, bitmap_width=b,
                    advance=c, measured_advance=a+c, uv=[u,v,u1,v1])
        all_records.append(item)
        if cp in g:
            assert cp == 127 and [a,b,c] == [g[cp][k] for k in ['left','bitmap_width','advance']]
        else:
            g[cp] = item
    return h,g,all_records


def metrics(text, style, glyphs, icon_configs):
    body, mult, controls = controlled(text)
    h,g,_ = glyphs[style['font']]
    scale = f32(f32(style['scale'])*f32(mult))
    spacing = f32(style['line_spacing'])
    rows = []
    for n,row in enumerate(body.split('\\n')):
        ordinary = re.sub(r'\\.', '', row)
        missing = {c for c in ordinary if ord(c) not in g}
        tokens = re.findall(r'\\.|[^\\]', row)
        icons = [t for t in tokens if t.startswith('\\')]
        assert not icons or style['font'] == 'FONT_SIMPLE'
        ordinary_advance = sum(g[ord(t)]['measured_advance'] for t in tokens if not t.startswith('\\') and ord(t) in g)
        coherent = []
        if icons:
            for (table,selector),mapping in sorted(icon_configs.items()):
                coherent.append(dict(table=table,configuration_selector=selector,
                    width=None if missing else f32((ordinary_advance+sum(mapping[t] for t in icons))*scale)))
        width = None if missing else ([min(x['width'] for x in coherent),max(x['width'] for x in coherent)]
            if coherent else [f32(ordinary_advance*scale)]*2)
        rows.append(dict(row_1based=n+1,text=row,protected_blank_row=not row,missing=rep(missing),
            action_icons=icons,coherent_controller_configuration_widths=coherent,measured_width_range=width))
    complete = all(not r['missing']['count'] for r in rows)
    height = float(h[1])
    for _ in rows[1:]:
        height = f32(height+h[1]*spacing)
    return dict(style_index=style['index'],family=style['font'],source_style_scale=style['scale'],
        prefix_multiplier=mult,effective_scale=scale,line_spacing=spacing,protected_controls=controls,
        source_font_header_height=h[1],rows=rows,authored_row_count=len(rows),
        all_glyph_metrics_supplied=complete,
        max_width_range=[max(r['measured_width_range'][j] for r in rows) for j in [0,1]] if complete else None,
        nominal_height_if_all_required_glyphs_exist=f32(height*scale),
        actual_height=f32(height*scale) if complete else None,
        no_missing_glyph_substitution=True,actual_layout_or_runtime_pass=False,
        numeric_model='Actual ABC left+advance; float32 scale/spacing. Exact x87 intermediates and GPU rasterization not simulated.')


def recheck(result):
    for p,h in result['source_hashes'].items():
        assert sha((ROOT/p).read_bytes()) == h, ('Input changed',p)
    for s in result['source_disc_slices']:
        with (ROOT/s['path']).open('rb') as f:
            f.seek(s['offset'])
            assert sha(f.read(s['size_bytes'])) == s['sha256'], s


def build():
    hashes = {}
    def read(path,expected=None):
        path = str(path).replace('\\','/')
        raw = (ROOT/path).read_bytes(); digest = sha(raw)
        assert expected is None or digest == expected, (path,digest,expected)
        assert path not in hashes or hashes[path] == digest
        hashes[path] = digest
        return raw
    def load(path,expected=None):
        return json.loads(read(path,expected))
    pins = load(PINFILE)
    assert pins['publication_gate'] == 'catalog014_frozen' and pins['frozen_catalog_records'] == 753
    for p,h in pins['pins'].items(): read(p,h)
    for p,h in pins['code_freeze'].items(): read(p,h)
    read(SCRIPT); read(TEST)
    prior = module('audit014_for015','workspace/scripts/analyze_ui_font_requirements_014.py')
    old = load(OLD)
    assert prior.encode(prior.build()) == read(OLD), 'Inherited audit no longer reproduces'
    for p,h in old['source_hashes'].items(): read(p,h)
    cat = load(CAT)
    helper = module('checkpoint006_for015',HELPER)
    inputs = helper.PackageInputs(ROOT)
    source = load('workspace/text/source/global_en_strings.json',cat['source_baseline_sha256'])
    current = helper.load_current_006(inputs,cat,{},source['records'],cat['source_baseline_sha256'])
    for p,h in inputs.hashes.items(): read(p,h)
    for p,h in inputs.external_hashes.items(): read(p,h)
    assert list(current.values()) == cat['records']
    assert len(current) == cat['authored_unique_primary_records'] == cat['independent_reviewed_primary_records'] == 753
    assert cat['human_approved_records'] == 0
    assert {r['id']:current[r['id']] for r in old['catalog_bindings']} == {r['id']:r for r in old['catalog_bindings']}
    epi,train = load(EPI),load(TRAIN)
    for ctx in [epi,train]:
        for p,h in ctx.get('inputs',ctx.get('input_sha256',{})).items(): read(p,h)
        b=ctx['source_context_binding']; read(b['path'],b['sha256'])
        assert ctx['draft_sha256'] == sha(read(ctx['draft_path']))
    ec = epi['exact_source_context']
    ev = load(TRACE+'consumer_evidence.json')
    ev2 = load(TRACE+'consumer_evidence_v002.json')
    nc = load(TRACE+'nc_success_unlock_registration_adjunct.json')
    producer = module('epilogue_v002_for015',TRACE+'generate_v002.py')
    assert producer.encoded(producer.build()) == read(TRACE+'consumer_evidence_v002.json')
    assert nc['list_model_pass'] and 'screen+0x74 branch is not used' in nc['actual_branch']
    assert train['required_context_erratum']['applied']
    for report in ec['consumer_reports']:
        assert load(report['path'],report['sha256']) == report['report']

    xbe = read('extracted/disc/default.xbe',ev['source_xbe_sha256'])
    u32 = lambda p: struct.unpack_from('<I',xbe,p)[0]
    sections = [struct.unpack_from('<9I',xbe,u32(0x120)-u32(0x104)+i*56) for i in range(u32(0x11c))]
    def off(va,n=1):
        matches = [s for s in sections if s[1] <= va and va+n <= s[1]+s[4]]
        assert len(matches)==1,(hex(va),n)
        return matches[0][3]+va-matches[0][1]
    def cs(va):
        p=off(va); return xbe[p:xbe.index(b'\0',p)].decode('ascii')
    ranges=[]
    def checkraw(va,raw,label,file_offset=None):
        p=off(va,len(raw)); assert xbe[p:p+len(raw)]==raw,label
        assert file_offset is None or p==file_offset,label
        ranges.append(dict(label=label,va=hex(va),file_offset=p,size_bytes=len(raw),sha256=sha(raw),raw_hex=raw.hex()))
    import capstone
    decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    def tree(obj,label):
        if isinstance(obj,list):
            for i,v in enumerate(obj):tree(v,f'{label}/{i}')
        elif isinstance(obj,dict):
            rawhex=obj.get('raw_hex',obj.get('bytes_hex'))
            va=obj.get('va_start',obj.get('va',obj.get('start')))
            if va is not None and rawhex is not None:
                va=int(va,0) if isinstance(va,str) else va
                raw=bytes.fromhex(rawhex)
                checkraw(va,raw,label,obj.get('file_offset'))
                if 'sha256'in obj:assert sha(raw)==obj['sha256']
                # v001 explicitly marks some partial instruction windows. Only
                # byte verification is claimed for them; full v002/menu spans
                # must independently disassemble without a trailing gap.
                if 'instructions'in obj and not obj.get('warning'):
                    ds=list(decoder.disasm(raw,va))
                    assert b''.join(i.bytes for i in ds)==raw,label
            for k,v in obj.items():
                if k!='instructions':tree(v,label+'/'+k)
    tree(ev['evidence'],'epilogue/v001');tree(ev2,'epilogue/v002')
    tree(train['consumer_evidence'],'training_menu');tree(nc,'unlock_registration')
    for va,h in ev2['byte_anchors'].items():checkraw(int(va,0),bytes.fromhex(h),'epilogue/anchor')
    # Additional decisive anchors, not disassembly-window boundary guesses.
    for va,h in {0x1405b7:'c783d000000026000000',0x1405c1:'8b4830',0x1405c4:'8b148dbc003600',
                 0x145fc6:'8b048538e23500',0x14f773:'8b4610',0x14f77b:'ff5224'}.items():
        checkraw(va,bytes.fromhex(h),'route/decisive_anchor')
    assert u32(off(0x2ec428+0x24,4))==0x145fc0

    # Parse exact EN FES source tags. Declarations remain conditional on loading,
    # accepted objects/state, allocation success and no later replacement.
    refs={}; fes_files={}
    for p in sorted((ROOT/'extracted/jam').glob('*_en/*.fes')):
        if p.parent.name not in ['global_en','front_end_en']:continue
        path=p.relative_to(ROOT).as_posix();raw=read(path);blocks=[]
        for match in re.finditer(rb'<([A-Z]+)\b([^>]*)>',raw):
            attrs={k.decode():v.decode() for k,v in re.findall(rb'(\w+)="([^"]*)"',match.group(2))}
            block=dict(source_path=path,source_sha256=hashes[path],byte_offset=match.start(),
                raw_hex=match.group().hex(),tag=match.group(1).decode(),attributes=attrs)
            blocks.append(block)
            for attr,value in attrs.items():
                refs.setdefault(value,[]).append(dict(**block,attribute=attr))
        fes_files[path]=blocks
    for s in train['complete_menu_screens']:
        assert read(s['path'],s['sha256']).hex()==s['raw_hex']
    for s in ec['frontend_source_evidence']:
        assert read(s['path'],s['sha256']).hex()==s['raw_hex']

    # Style manager identity remains explicit. Do not use declaration order.
    names={int(i):s['name'] for i,s in old['style_evidence'].items()}
    names.update({38:'STYLE_PAYOFF_INTRO_OUTRO',39:'STYLE_UNLOCK_LARGE',40:'STYLE_UNLOCK_SMALL'})
    styles={};styleraw=read('extracted/jam/global_en/fontstyle.txt')
    for i,name in sorted(names.items()):
        m=re.search(rb'CFontStyleTemplate\s+'+name.encode()+rb'\s*\{[^}]*\}',styleraw);assert m
        raw=m.group()
        def scalar(k):return float(re.search(k.encode()+rb'\s*\(\s*([\d.]+)',raw).group(1))
        def token(k):return re.search(k.encode()+rb'\s*\(\s*\w+\s+(\w+)',raw).group(1).decode()
        styles[i]=dict(index=i,name=name,font=token('Font'),scale=scalar('FontScale'),line_spacing=scalar('LineSpacing'),
            horizontal=token('HorizontalJustification'),vertical=token('VerticalJustification'),
            source_path='extracted/jam/global_en/fontstyle.txt',byte_offset=m.start(),raw_hex=raw.hex(),sha256=sha(raw))
    for name,s in train['consumer_evidence']['styles'].items():
        assert styles[s['index']]['name']==name and styles[s['index']]['font']==s['font']
        assert styles[s['index']]['scale']==s['scale']
    assert [(styles[i]['font'],styles[i]['scale'])for i in [38,39,40]]==[('FONT_SIMPLE',1.5),('FONT_ORNATE',.9),('FONT_SIMPLE',.9)]

    routes={};extra_existing={}
    def route(key,role,styleids,joins,**kw):
        id='global_en:'+key
        assert id not in routes and joins,id
        fs={styles[i]['font'] for i in styleids};assert len(fs)==1
        routes[id]=dict(role=role,styles=styleids,family=fs.pop(),exact_source_joins=joins,
            conditional=True,later_writers_exhausted=False,runtime_verified=False,**kw)
    outro={r['key']:r for r in ev['outro_table']}
    success={r['subtitle_key']:r for r in ev['reward_success_records']}
    for key,r in outro.items():
        va=int(r['table_field'],0);raw=bytes.fromhex(r['raw_hex']);checkraw(va,raw,'outro/'+key)
        assert va==0x3600bc+4*r['index'] and cs(u32(off(va,4)))==key
        mapping=ev2['actor_mapping'][r['index']];assert mapping['outro']==key and mapping['actor']==r['actor']
    for key,r in success.items():
        va=0x35e228+20*r['index'];checkraw(va,bytes.fromhex(r['raw_hex']),'reward/'+key,r['file_offset'])
        assert va==int(r['va'],0) and cs(u32(off(va+16,4)))==key
        assert cs(u32(off(va+8,4)))==r['title_key']
        assert u32(off(va,4))==r['kind']
        extra_existing.setdefault('global_en:'+r['title_key'],[]).append(r)
    lock_registrations={}
    for evidence in ev['evidence']:
        if not evidence['name'].endswith('_registration'):continue
        key=evidence['name'][:-len('_registration')]
        pushes=[]
        for instruction in evidence['instructions']:
            raw=bytes.fromhex(instruction['raw_hex'])
            if len(raw)==5 and raw[0]==0x68:
                target=struct.unpack_from('<I',raw,1)[0]
                if cs(target)==key:pushes.append(instruction)
        assert len(pushes)==1,key
        p=pushes[0];checkraw(int(p['va'],0),bytes.fromhex(p['raw_hex']),'lock_key/'+key,p['file_offset'])
        lock_registrations[key]=dict(key=key,key_push=p,registration_window=evidence['name'],
            copy_scope='31-byte ASCII key identifier bound, not localized prose capacity')
    for key,target,pushva,field,anchors in [
        ('LOCK_GAME_BIO',0x2f6288,0xff65b,0x90,{0xff655:'8d8d90000000',0xff65b:'6888622f00',0xff66c:'894804',0x16034d:'83fd08',0x160351:'889890000000'}),
        ('LOCK_GAME_PAYOFF',0x2f6274,0xff6ec,0x91,{0xff6e6:'8d8d91000000',0xff6ec:'6874622f00',0xff6fd:'894804',0x1601b8:'c6809100000000',0x160159:'83fd05',0x16015c:'0f85c7000000'})]:
        assert cs(target)==key
        for va,h in anchors.items():checkraw(va,bytes.fromhex(h),'category_lock/'+key)
        lock_registrations[key]=dict(key=key,key_va=hex(target),push_va=hex(pushva),
            lock_manager_status_offset=hex(field),byte_anchors={hex(v):h for v,h in anchors.items()},
            copy_scope='Key registration and status pointer; localized prose is resolved later.')
    categories={}
    for kind in sorted({r['kind'] for r in success.values()}):
        va=0x35e200+kind*4;key=cs(u32(off(va,4)))
        checkraw(va,xbe[off(va,4):off(va,4)+4],'category/'+key)
        categories[key]=dict(kind=kind,pointer_va=hex(va),pointer_hex=xbe[off(va,4):off(va,4)+4].hex(),
            reward_indices=[r['index'] for r in success.values()if r['kind']==kind])
    for entry in epi['entries']:
        key=entry['source_record']['key'];rr=refs.get(key,[])
        if key in outro:
            route(key,'actor_epilogue',[38],[outro[key]],instruction_type='INSTRUCTION_TYPE_PAYOFF',
                exact_actor_mapping=ev2['actor_mapping'][outro[key]['index']])
        elif key in success:
            route(key,'reward_success_subtitle',[3],[success[key]],operative_registration=nc['actual_branch'],
                registration_reference=TRACE+'nc_success_unlock_registration_adjunct.json')
        elif key in categories:
            route(key,'reward_category_heading',[40],[categories[key]])
        else:
            relevant=[r for r in rr if (r['tag'],r['attribute'])in [('OPTION','lock'),('OPTION','altlock'),
                ('OPTION','subtitle'),('SCREEN','title'),('OPTION','text'),('STATIC','text')]]
            assert relevant,key
            kinds={(r['tag'],r['attribute'])for r in relevant}
            if kinds <= {('OPTION','lock'),('OPTION','altlock'),('OPTION','subtitle')}:
                if any(r['attribute']in['lock','altlock']for r in relevant):assert key in lock_registrations
                route(key,'locked_or_option_subtitle',[3],relevant,
                    exact_lock_registration=lock_registrations.get(key),
                    conditions='altlock/primary flags select lock record+0x0C; normal state selects subtitle+0x13C. Hidden-state substitution and later writers remain.')
            elif kinds=={('SCREEN','title')}:
                route(key,'menu_heading',[0],relevant)
            elif kinds=={('OPTION','text')}:
                route(key,'menu_option',[6,7],relevant)
            else:
                assert kinds=={('STATIC','text')} and all(r['attributes']['textstyle']=='STYLE_PAYOFF_INTRO_OUTRO'for r in relevant)
                route(key,'epilogue_static',[38],relevant)
    for entry in train['entries']:
        key=entry['source_record']['key'];decl=entry['font_route']
        rr=[r for r in refs.get(key,[])if r['source_path']=='extracted/jam/front_end_en/traininggame.fes'
            and r['tag']==decl['tag'].split(' -> ')[0]and r['attribute']==decl['attribute']]
        styleids=[0]if decl['tag']=='SCREEN'else [6,7]if decl['attribute']=='text'else[3]
        assert [styles[i]['name']for i in styleids]==decl['styles']
        route(key,'training_menu_'+decl['unit'],styleids,rr)
    assert len(routes)==85 and set(routes)==set(current)-{r['id']for r in old['catalog_bindings']}

    source_by={r['id']:r for r in source['records']};inf=read(source['source_path'],source['source_sha256'])
    prior_by={e['id']:e for e in old['entries']};entries=[]
    ctxby={e['id']:(ctx,e) for ctx in [epi,train]for e in ctx['entries']}
    for id,r in current.items():
        s=source_by[id];raw=inf[s['line_offset']:s['line_offset']+s['line_size']]
        assert raw.hex()==s['raw_line_hex']and sha(raw)==r['source_line_sha256']
        assert sha(r['draft_text'].encode())==r['draft_text_utf8_sha256']
        if id in prior_by:
            e=copy.deepcopy(prior_by[id]);assert e['draft_text']==r['draft_text']
        else:
            ctx,ce=ctxby[id];c=routes[id]
            assert ce['source_record']==s and ce['exact_authored_text']==r['draft_text']
            assert r['draft_path']==ctx['draft_path']and r['context_path']in[EPI,TRAIN]
            e=dict(id=id,wording_id=r['wording_id'],draft_text=r['draft_text'],draft_path=r['draft_path'],
                draft_sha256=r['draft_sha256'],text_sha256=r['draft_text_utf8_sha256'],source_record=s,
                source_line_sha256=r['source_line_sha256'],required_font_families=[c['family']],
                font_demand_scope='exact_conditional_source_route',references=[dict(font=c['family'],style_indices=c['styles'],
                    source_context=r['context_path'],source_context_sha256=r['context_sha256'],exact_source_join=c)],
                raw_repertoire=rep(r['draft_text']),independent_review_report=r['independent_review_report'],
                independent_review_sha256=r['independent_review_sha256'],human_approved=False,runtime_verified=False)
            body,mult,controls=controlled(r['draft_text']);e.update(controls=controls,initial_control_disable_flag=0,
                rendered_glyph_repertoire=rep(re.sub(r'\\.','',body)))
        entries.append(e)
    assert [e for e in entries if e['id']in prior_by]==old['entries']
    known=[e for e in entries if e['required_font_families']];unknown=[e for e in entries if not e['required_font_families']]
    assert len(known)==752 and [e['id']for e in unknown]==['global_en:IDS_BUTTON_PLAY']
    for e in known:
        assert set(re.sub(r'\\.','',controlled(e['draft_text'])[0]))==set(e['rendered_glyph_repertoire']['characters'])

    # Complete biographies are from this SAME epilogue context, not suffix joins.
    bios=copy.deepcopy(old['biography_units']);bioby={b['wording_id']:b for b in bios};bio_joins=[]
    assert len(ec['whole_current_biographies'])==9 and len(bios)==119
    for whole in ec['whole_current_biographies']:
        b=whole['biography_catalog_reference'];draft=load(b['draft_path'],b['draft_sha256'])
        assert draft==whole['current_complete_biography_draft']
        read(b['independent_review'],b['review_sha256'])
        for unit in draft['entries']:
            oldunit=bioby[unit['wording_id']]
            assert oldunit['draft_prose']==unit['draft_prose']and oldunit['draft_path']==b['draft_path']
            assert oldunit['source_row_ids']==unit['original_row_ids']
        mapping=next(m for m in ev2['actor_mapping']if m['actor']==whole['actor'])
        assert mapping['outro']==whole['outro_key']
        bio_joins.append(dict(actor=whole['actor'],outro_id='global_en:'+whole['outro_key'],
            draft_path=b['draft_path'],draft_sha256=b['draft_sha256'],wording_ids=b['wording_ids']))
    assert set(w for b in bio_joins for w in b['wording_ids'])==set(bioby)

    accept=load(ACCEPT);capacity=load(CAPACITY)
    assert accept['status']=='PASS_STATIC_ARTIFACT_ONLY' and capacity['frozen004_acceptance_sha256']==hashes[ACCEPT]
    for key in ['artifact_report','contracts_report']:read(accept[key],accept[key+'_sha256'])
    manifests={};glyphs={};assets={};future={}
    for family,short in [('FONT_SIMPLE','simple'),('FONT_ORNATE','ornate')]:
        base=f'work/{short}_expanded_candidate_004/assets'
        m=load(base+'/manifest.json',accept['candidate_manifests'][short]);manifests[family]=m
        for name,h in m['payload_hashes'].items():assert len(read(base+'/'+name,h))==m['payload_sizes'][name]
        path=base+f'/fe_font_{short}.abc';glyphs[family]=abc(read(path))
        h,g,records=glyphs[family];c=capacity['families'][short]
        assert c['ABC_sha256']==hashes[path]and c['candidate_manifest_sha256']==hashes[base+'/manifest.json']
        gm=load(base+'/glyph_map.json');occupied={r['slot']for r in gm};assert len(occupied)==c['occupied_cells']
        cw,ch=m['profile']['allocation_cell'];starty=gm[0]['allocation'][1];cols=h[2]//cw
        support=[]
        for r in records:
            u,v,u1,v1=r['uv']
            support.append((r['codepoint'],[math.floor(h[2]*u-.5),math.floor(h[3]*v-.5),
                math.floor(h[2]*u1-.5)+2,math.floor(h[3]*v1-.5)+2]))
        blocked=[];safe=[]
        for slot in range(c['total_geometric_cells']):
            if slot in occupied:continue
            x=(slot%cols)*cw;y=starty+(slot//cols)*ch;box=[x,y,x+cw,y+ch]
            overlaps=[dict(codepoint=cp,linear_support=s)for cp,s in support
                if max(box[0],s[0])<min(box[2],s[2])and max(box[1],s[1])<min(box[3],s[3])]
            if overlaps:blocked.append(dict(slot=slot,box=box,sampled_by=overlaps))
            else:safe.append(slot)
        assert blocked==c['blocked_unoccupied_cells']and safe==c['safe_future_slots']
        future[family]=dict(total_geometric_cells=c['total_geometric_cells'],occupied_cells=len(occupied),
            unoccupied_cells=c['unoccupied_cells'],blocked_unoccupied_cells=blocked,
            safe_future_cell_count=len(safe),safe_future_slots=safe,
            scope='Current004 full-record sampling support only; every future placement must rederive guards after additions.')
        assets[family]=dict(path=path,sha256=hashes[path],record_count=h[6],mapped_codepoints=len(g),
            header_height=h[1],actual_supply=rep(map(chr,g)),integrated_by_this_audit=False,runtime_verified=False)
    for family in ['FONT_SYSTEM','FONT_NUMBER']:
        path=old['per_font_requirements'][family]['current_candidate']['path'];glyphs[family]=abc(read(path))
        h,g,_=glyphs[family];assets[family]=dict(path=path,sha256=hashes[path],record_count=h[6],mapped_codepoints=len(g),
            header_height=h[1],actual_supply=rep(map(chr,g)),runtime_verified=False)
    systemreview=load('work/font_candidates_004_independent_verify/system002/report.json')
    perfont={}
    for family,a in assets.items():
        selected=[e for e in known if family in e['required_font_families']]
        demand=set(''.join(e['rendered_glyph_repertoire']['characters']for e in selected));supply=set(a['actual_supply']['characters'])
        before=set(old['per_font_requirements'][family]['demand']['characters']);missing=demand-supply
        cap=copy.deepcopy(future.get(family,old['per_font_requirements'][family]['capacity']))
        if family in future:cap.update(additions_needed=len(missing),safe_remaining_before_new_guard_analysis=cap['safe_future_cell_count']-len(missing),
            known_geometric_shortfall=max(0,len(missing)-cap['safe_future_cell_count']),future_placement_verified=False)
        perfont[family]=dict(primary_record_count=len(selected),wording_ids=[e['wording_id']for e in selected],
            demand=rep(demand),missing=rep(missing),current_candidate=a,added_since_audit014=rep(demand-before),
            removed_since_audit014=rep(before-demand),capacity=cap)
    assert {f:p['primary_record_count']for f,p in perfont.items()}==dict(FONT_SIMPLE=479,FONT_ORNATE=267,FONT_SYSTEM=6,FONT_NUMBER=0)
    bio=set(''.join(b['draft_prose']for b in bios));simple=set(perfont['FONT_SIMPLE']['demand']['characters'])
    union=simple|bio;combined_missing=union-set(assets['FONT_SIMPLE']['actual_supply']['characters'])
    combined=dict(primary_record_count=479,biography_profiles=9,biography_logical_units=119,
        primary_demand=rep(simple),biography_demand=rep(bio),overlap=rep(simple&bio),deduplicated_union=rep(union),
        actual_SIMPLE004_missing=rep(combined_missing),biography_missing=rep(bio-set(assets['FONT_SIMPLE']['actual_supply']['characters'])),
        current_candidate=assets['FONT_SIMPLE'],capacity=copy.deepcopy(future['FONT_SIMPLE']),
        additions_needed=len(combined_missing),required_occupied_cells_if_all_added=712+len(combined_missing),
        safe_remaining_before_new_guard_analysis=886-len(combined_missing),known_geometric_shortfall=max(0,len(combined_missing)-886),
        new_placement_verified=False,runtime_capacity_verified=False)
    missing_sets=[combined_missing]+[set(p['missing']['characters'])for p in perfont.values()]
    numeric=rep('-0123456789');assert not set(numeric['characters'])-simple

    icon_report=load('work/analysis/instruction_text_consumer_001.json');icons={}
    for action in icon_report['action_icon_evidence']['actions']:
        for a in action['alternatives']:
            icons.setdefault((a['table'],a['configuration_selector']),{})[action['token']]=a['measured_advance_at_SIMPLE_height23']
    metric_records=[];metric_by={}
    for e in known:
        ids=set(prior.styles_for(e))
        if e['id']in extra_existing:ids.add(39)
        profiles=[metrics(e['draft_text'],styles[i],glyphs,icons)for i in sorted(ids)]
        assert profiles and all(p['family']in e['required_font_families']for p in profiles)
        record=dict(id=e['id'],wording_id=e['wording_id'],profiles=profiles,
            conditional=True,actual_layout_or_runtime_pass=False)
        metric_records.append(record);metric_by[e['id']]=record
    # The legacy name-only title style0 did not model these21 reward routes.
    # Add style39 metrics for the nine existing actor keys without changing any
    # prior audit entry, catalog wording, family demand or denominator.
    actor_title_routes=[dict(id=id,style_index=39,reward_records=rows)for id,rows in sorted(extra_existing.items())]
    assert len(actor_title_routes)==9
    def getmetric(id,i):return next(p for p in metric_by[id]['profiles']if p['style_index']==i)
    # Re-measure the existing, unadopted biography proposal without choosing
    # new breaks.119 authored logical units and physical proposal rows differ.
    bioplan=load('work/analysis/biography_font_layout_plan_005.json')
    biomeasure=module('bio_metric004_for015','workspace/scripts/plan_biography_font_layout_004.py')
    read('workspace/scripts/plan_biography_font_layout_004.py')
    bg={cp:dict(bearing=g['left'],quad_width=g['bitmap_width'],advance=g['advance'])
        for cp,g in glyphs['FONT_SIMPLE'][1].items()}
    bio_metrics=[]
    for profile in bioplan['biographies']:
        rows=[]
        for row in profile['proposed_rows']:
            assert row['style']['font']==2
            text=row['text'];missing={c for c in text if ord(c)not in bg}
            measured=biomeasure.measure(text,row['style']['scale'],bg)if not missing else None
            rows.append(dict(proposal_row_id=row['proposal_row_id'],wording_id=row.get('wording_id'),
                text=text,style=row['style'],blank_spacer=row['blank_spacer'],
                display_slot=row['display_slot'],y_before=row['y_before'],y_after=row['y_after'],
                missing=rep(missing),fresh_actual004_metrics=measured,selected_for_build=False))
        logical=[]
        for unit in profile['entries']:
            assert unit['draft_prose']==bioby[unit['wording_id']]['draft_prose']
            rr=[r for r in rows if r['wording_id']==unit['wording_id']]
            assert ''.join(r['text']for r in rr)==unit['draft_prose']
            logical.append(dict(wording_id=unit['wording_id'],exact_reversible_join=True,
                proposal_row_ids=[r['proposal_row_id']for r in rr]))
        bio_metrics.append(dict(profile=profile['name'],logical_units=logical,unchanged_proposal_rows=rows,
            proposal_not_adopted=True,all_rows_within512=len(rows)<=512,
            nonblank_rows_within79_UTF16=all(not r['text']or len(r['text'].encode('utf-16le'))//2<=79 for r in rows),
            supplied_rows_horizontal_failures=[r['proposal_row_id']for r in rows if r['text']and r['fresh_actual004_metrics']and not r['fresh_actual004_metrics']['horizontal_fit']],
            runtime_verified=False,whole_screen_fit_verified=False))
    assert sum(len(b['logical_units'])for b in bio_metrics)==119

    # Bind the separately completed full dictionary without implying its old
    # frozen668 coverage now supplies this enlarged753 demand.
    dictpath='work/expanded_font_dictionary_004_three_font/'
    dictionary=load(dictpath+'completion_summary.json')
    stream=load(dictpath+'stream_verification.json')
    dictionary_raw=read(dictpath+'assets/global_en.txd',dictionary['primary_dictionary_sha256'])
    assert len(dictionary_raw)==dictionary['primary_dictionary_bytes']
    assert stream['textures']==73 and stream['unchanged_native_chunks']==70
    assert stream['candidate_sha256']==hashes[dictpath+'assets/global_en.txd']and not stream['runtime_verified']
    dictionary_binding=dict(path=dictpath+'assets/global_en.txd',sha256=sha(dictionary_raw),
        bytes=len(dictionary_raw),texture_members=73,unchanged_native_chunks=70,
        completion_summary_sha256=hashes[dictpath+'completion_summary.json'],stream_sha256=hashes[dictpath+'stream_verification.json'],
        static_coverage_baseline=668,current753_coverage=False,runtime_verified=False)
    def nominal_bounds(metric,center,style):
        if not metric['all_glyph_metrics_supplied']:return None
        w=metric['max_width_range'][1];h=metric['actual_height'];x,y=center
        left=x-320 if style['horizontal']=='JUSTIFY_LEFT'else x+320-w if style['horizontal']=='JUSTIFY_RIGHT'else x-w/2
        return [left,y-h/2,left+w,y+h/2]
    panel=load('work/character_panel_package_001/context.json');panels=[]
    for unit in panel['complete_actor_units']:
        objects=[]
        for i,key in enumerate(unit['consumption_order']):
            sid=34 if i%2==0 else 35 if i==1 else 36
            metric=metrics(current['global_en:'+key]['draft_text'],styles[sid],glyphs,icons)
            anchor=[[597,390,558,558,558,558][i],[222.8,240.8,264.8,282.8,306.8,324.8][i]]
            objects.append(dict(id='global_en:'+key,style_index=sid,metric=metric,anchor=anchor,
                horizontal_justification=styles[sid]['horizontal'],nominal_metric_bounds=nominal_bounds(metric,anchor,styles[sid])))
        overlaps=[]
        for i,a in enumerate(objects):
            for j,b in enumerate(objects[i+1:],i+1):
                x,y=a['nominal_metric_bounds'],b['nominal_metric_bounds']
                if x and y and max(x[0],y[0])<min(x[2],y[2])and max(x[1],y[1])<min(x[3],y[3]):
                    overlaps.append(dict(object_indices=[i,j],intersection=[max(x[0],y[0]),max(x[1],y[1]),min(x[2],y[2]),min(x[3],y[3])]))
        panels.append(dict(unit_id=unit['unit_id'],objects=objects,nominal_metric_box_overlaps=overlaps,
            whole_screen_fit_verified=False,limit='At stored cursor(.5,.61), nominal metric boxes only. Texture512x256 is not text capacity; ink, portrait, gate, later state and transitions unverified.'))
    epilogue_units=[]
    for id,routeinfo in routes.items():
        if routeinfo['styles']!=[38]:continue
        m=getmetric(id,38);isout=routeinfo['role']=='actor_epilogue'
        epilogue_units.append(dict(id=id,role=routeinfo['role'],metric=m,
            nominal_instruction_rectangle=[0,-48,640,432]if isout else None,
            nominal_glyph_bounds=nominal_bounds(m,[320,192],styles[38])if isout else None,
            complete_object_width_over640=None if m['max_width_range']is None else m['max_width_range'][1]>640,
            nominal_height_over480=m['nominal_height_if_all_required_glyphs_exist']>480,
            configured_seconds=12 if isout else [3.5,4.5]if id=='global_en:IDS_ISLAND_INTRO'else 8,
            whole_screen_fit_verified=False,limit='Protected authored rows; no wrapping or shrinking. Missing metrics stay null. STATIC intro final rectangle not reduced; countdown is configuration, not observed readability.'))
    assert len(epilogue_units)==11
    reward_units=[]
    for r in success.values():
        heading=next(k for k,v in categories.items()if v['kind']==r['kind'])
        reward_units.append(dict(reward_index=r['index'],category=dict(id='global_en:'+heading,metric=getmetric('global_en:'+heading,40)),
            actor_title=dict(id='global_en:'+r['title_key'],metric=getmetric('global_en:'+r['title_key'],39)),
            success_subtitle=dict(id='global_en:'+r['subtitle_key'],metric=getmetric('global_en:'+r['subtitle_key'],3)),
            screen='extracted/jam/front_end_en/unlockgeneric.fes',operative_registration=nc['actual_branch'],
            whole_screen_fit_verified=False,limit='Category, actor title and success are distinct simultaneous objects; portrait, subtitle bottom edge, progress controls and state/queue conditions remain.'))

    composition=copy.deepcopy(old['composed_screen_limits'])
    composition['character_units']=panels
    composition['epilogue_units']=epilogue_units
    composition['reward_units']=reward_units
    composition['training_menu_units']=[dict(menu_source_order=u['menu_source_order'],
        numeric_training_index=u['numeric_training_index'],gamevalue=u['gamevalue'],
        pairs=[metric_by[id]for id in u['menu_pair_ids']],
        source_option=u['exact_option_block'],whole_screen_fit_verified=False)for u in train['complete_ten_menu_lesson_units']]
    composition['training_menu_screen_heading']=metric_by['global_en:IDS_COMBAT_TITLE']
    composition['fresh_instruction_models']=[r for r in metric_records if any(p['style_index']in[23,24,25,26]for p in r['profiles'])]
    inst=load('work/analysis/instruction_text_consumer_002.json')
    ordinary=[];closing=[]
    for join in inst['exact_pointer_joins']:
        if join['table']!='ordinary_instruction':continue
        p=getmetric(join['id'],23)
        ordinary.append(dict(id=join['id'],numeric_coordinates=join['numeric_coordinates'],metric=p))
        if join['numeric_coordinates'][1]==1:
            h0=getmetric('global_en:IDS_ROUND_CHAMP_CLOSING',25)['actual_height'];h3=p['actual_height']
            closing.append(dict(id=join['id'],numeric_coordinates=join['numeric_coordinates'],
                present_slots=[0,3],combat_or_counter_included=False,
                assembled_height=None if h0 is None or h3 is None else f32(h0+h3+15),
                runtime_reachability_verified=False))
    combatids=sorted({j['id']for j in inst['combat_table']if j.get('id')in metric_by})
    combatmetrics=[dict(id=id,metric=metrics(current[id]['draft_text'],styles[24],glyphs,icons),
        has_previously_joined_style24=any(p['style_index']==24 for p in metric_by[id]['profiles']),
        source_table_rows=[j for j in inst['combat_table']if j.get('id')==id],
        gameplay_state_compatibility_proved=False)for id in combatids]
    # Envelopes compare possible constituents only, never claim accepted pairs.
    h0=getmetric('global_en:IDS_ROUND_BATTLE',25)['actual_height']
    h2=max(x['metric']['actual_height']for x in combatmetrics if x['metric']['actual_height']is not None)
    h3=max(x['metric']['actual_height']for x in ordinary if x['metric']['actual_height']is not None)
    composition['fresh_multiblock_diagnostics']=dict(ordinary_source_joins=ordinary,combat_records=combatmetrics,
        mode3_closing=closing,synthetic_constituent_envelope=dict(height=f32(h0+h2+h3+30),
            exceeds480=f32(h0+h2+h3+30)>480,exceeds_rest_top_threshold441_6=f32(h0+h2+h3+30)>441.6,
            accepted_cross_product=False,runtime_observed=False),
        limit='Each source coordinate and constituent is real. The maximal level/combat combination is not proved reachable. Mode3 closing forbids both slots1/2.')
    composition['instruction_reachable_state_limit']='No all-level/combat Cartesian product accepted. Mode3 scene1 has slots0/3 only and cannot inherit a combat block. Conditional 568.2-unit synthetic example is not an observed reachable state.'
    composition['biography_layout_limit']='119 complete logical prose units are not119 adopted physical rows; no new reflow or safe scroll-line claim. Same nine complete biography drafts rejoined to epilogue actor context.'
    profiles=[p for r in metric_records for p in r['profiles']]
    summary=dict(primary_records_modeled=len(metric_records),primary_style_profiles=len(profiles),
        complete_style_profiles=sum(p['all_glyph_metrics_supplied']for p in profiles),
        incomplete_style_profiles=sum(not p['all_glyph_metrics_supplied']for p in profiles),
        complete_primary_records=sum(all(p['all_glyph_metrics_supplied']for p in r['profiles'])for r in metric_records),
        incomplete_primary_records=sum(not all(p['all_glyph_metrics_supplied']for p in r['profiles'])for r in metric_records),
        unresolved_records_with_null_metrics=1,
        complete_profile_width_over640=[dict(id=r['id'],style=p['style_index'],width=p['max_width_range'][1])for r in metric_records for p in r['profiles']if p['max_width_range']and p['max_width_range'][1]>640],
        supplied_row_width_over640=[dict(id=r['id'],style=p['style_index'],row=q['row_1based'],width=q['measured_width_range'][1])for r in metric_records for p in r['profiles']for q in p['rows']if q['measured_width_range']and q['measured_width_range'][1]>640],
        epilogue_complete_objects=sum(u['metric']['all_glyph_metrics_supplied']for u in epilogue_units),
        panel_units_with_nominal_metric_box_overlap=[u['unit_id']for u in panels if u['nominal_metric_box_overlaps']],
        whole_screen_fit_verified=False,no_missing_glyph_substitution=True)
    result=dict(schema_version=1,audit_id='ui_font_requirements_015',unique_draft_count=753,known_consumer_draft_count=752,
        unresolved_consumer_draft_count=1,biography_profile_count=9,biography_logical_unit_count=119,
        biographies_outside_primary_denominator=True,human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,
        catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_helper=HELPER,catalog_helper_sha256=hashes[HELPER],
        helper_rebuilt_all753_exactly=True,previous_audit=OLD,previous_audit_sha256=hashes[OLD],
        catalog_bindings=cat['records'],current_selection_accounting=cat['selection_accounting'],
        entries=entries,new85_route_evidence=routes,additional_existing_actor_title_routes=actor_title_routes,
        source_range_rechecks=ranges,style_evidence=styles,NC_success_registration_evidence=nc,
        per_font_requirements=perfont,combined_SIMPLE=combined,
        primary_raw_union=rep(''.join(e['draft_text']for e in entries)),
        primary_rendered_union=rep(''.join(e['rendered_glyph_repertoire']['characters']for e in known)),
        missing_union_across_families=rep(set().union(*missing_sets)),missing_font_glyph_pairs=sum(p['missing']['count']for p in perfont.values()),
        runtime_insertion_repertoire=dict(family='FONT_SIMPLE',glyph_demand=numeric,incremental_over_primary_demand=rep(set(numeric['characters'])-simple),valid_runtime_numeric_domain_proven=False),
        biography_catalog=old['biography_catalog'],biography_catalog_sha256=old['biography_catalog_sha256'],
        biography_profiles=old['biography_profiles'],biography_units=bios,same_context_biography_joins=bio_joins,
        biography_existing_proposal_fresh_metrics=bio_metrics,separate_dictionary_binding=dictionary_binding,
        actual_metric_models=metric_records,metric_summary=summary,composed_screen_limits=composition,
        unresolved=copy.deepcopy(old['unresolved']),unresolved_entries=unknown,
        supply_acceptance=dict(path=ACCEPT,sha256=hashes[ACCEPT],status=accept['status'],
            scope='Frozen668/audit014 accepted static supply, not enlarged753 coverage.',system_review_sha256=hashes['work/font_candidates_004_independent_verify/system002/report.json']),
        candidate_sampling=dict(convention='W*U,H*V, never(W-1)*U or(H-1)*V',
            historical_endpoint_profiles={f:m['profile']for f,m in manifests.items()},
            future_capacity_addendum=CAPACITY,future_capacity_addendum_sha256=hashes[CAPACITY],
            current004_full_record_guards_rederived=True,deep_atlas_gpu_acceptance_verified=False,
            whole_runtime_memory_and_residency_verified=False),
        preservation=dict(old668_catalog_records_unchanged=True,old668_audit_entries_unchanged=True,
            biography119_unchanged=True,new_fonts_built=False,previous_reports_replaced=False,no_UI_or_process_operations=True),
        source_hashes=dict(sorted(hashes.items())),source_disc_slices=old['source_disc_slices'],
        limits=[
            '753 reviewed working drafts are not human approval or a release.752 have exact static/conditional joins; PLAY remains unknown and unallocated.9 biographies/119 logical units remain separate.',
            'All85 new records join exact source tables/calls/FES attributes. Success field+16 is SIMPLE3 at0.8; category field0 is SIMPLE40 at0.9; actor title field+8 is ORNATE39 at0.9. No suffix inference.',
            'No fallback widths, prose edits, shrink, reflow or control removal. Any object with missing glyphs retains null width and actual height. Nominal row-count height is explicitly conditional.',
            'Current004 sampling support is independently recomputed against every ABC record. SIMPLE unoccupied888 includes guards692 and713: only886 are future-safe. ORNATE428 includes guard287: only427 are future-safe. New placements can create new guards.',
            'Fresh metric models are not whole-screen fit. Complete epilogues, reward triples, six-object panels, training menu pairs and multiblock instructions retain source geometry and state constraints. Unreachable or unproved Cartesian products are not accepted states.',
            'Full73-member three-font dictionary exists separately. This audit neither rebuilds it nor proves its runtime texture acceptance, memory, residency, rendering or full-game coverage.',
            'If a current glyph set is insufficient, add the exact missing sets under newly rederived placement guards and independently verify. If representation or layout cannot preserve meaning, compare storage/runtime redesign, explicit human-approved layout/prose changes, or a narrower product claim; never silently shorten.',
            'No source, prose, canonical, previous report, font, game asset, ISO, README, STATUS, UI, emulator, process, window, focus or input operation was performed by this audit.'])
    recheck(result)
    return result


def markdown(r):
    s=r['combined_SIMPLE'];o=r['per_font_requirements']['FONT_ORNATE'];m=r['metric_summary']
    lines=['# Font requirements015: frozen753 plus separate biographies','',
        '753 independently reviewed working drafts;752 static/conditional joins;PLAY unresolved. Nine complete biographies/119 logical prose units are outside the primary denominator. No human approval or runtime claim.','',
        '## Demand against actual004 supply','',
        f"- SIMPLE:479 primary records plus119 biography units require{s['deduplicated_union']['count']} codepoints/{s['deduplicated_union']['hangul_count']} Hangul. Missing{s['actual_SIMPLE004_missing']['count']}: {s['actual_SIMPLE004_missing']['characters']}",
        f"- ORNATE:267 primary records require{o['demand']['count']} codepoints/{o['demand']['hangul_count']} Hangul. Missing{o['missing']['count']}: {o['missing']['characters']}",
        f"- SYSTEM:6 records. NUMBER:0. Missing family/glyph pairs:{r['missing_font_glyph_pairs']}; distinct missing codepoints:{r['missing_union_across_families']['count']}.",
        '- Signed decimal insertion requires -0123456789, already in SIMPLE demand/supply. Valid gameplay numeric ranges are not established.',
        f"- SIMPLE current occupied712/1600, future-safe886. Adding the complete missing set would occupy{s['required_occupied_cells_if_all_added']}; remaining at most{s['safe_remaining_before_new_guard_analysis']} before new guards are rederived.",
        f"- ORNATE current occupied328/756, future-safe427. Adding{o['missing']['count']} leaves at most{o['capacity']['safe_remaining_before_new_guard_analysis']} before new guards are rederived.",
        '- SIMPLE guards692 and713; ORNATE guard287. Raw unoccupied888/428 is not safe capacity. The complete004 ABC sampling supports reproduce the mandatory addendum.','',
        '## Exact source routes','',
        '- New64 epilogue/reward drafts:60 SIMPLE and4 ORNATE. New21 training-menu drafts:10 SIMPLE and11 ORNATE.',
        '- Nine actor epilogues join the indexed table0x3600BC and numeric actor mapping. Intro/explanation STATIC tags and outro body use style38 SIMPLE1.5.',
        '- Twenty-one reward successes join field+16 of20-byte reward records:style3 SIMPLE0.8. Category field0 selects style40 SIMPLE0.9. The distinct actor title at+8 uses style39 ORNATE0.9; fresh metrics add that route to nine existing actor keys without changing wording or demand.',
        '- UNLOCK uses screen+0x1BC and the first+0x10 list item. Its virtual+0x24 getter0x145FC0 feeds subtitle factory0x140B50. The generic+0x74 branch is not used.',
        '- Training title is SCREEN title/style0 ORNATE, not STATIC. Ten option pairs use6/7 ORNATE and3 SIMPLE0.8. Exact FES gamevalues join indexed lessons; stages are alternatives, not one stack.',
        '- Every old668 catalog and audit entry is preserved exactly. Same-context complete biographies rejoin all119 wording IDs and exact draft hashes. PLAY receives no guessed font or control grammar.','',
        '## Fresh actual metrics and whole units','',
        f"{m['primary_records_modeled']} primary records across{m['primary_style_profiles']} style profiles. Complete:{m['complete_primary_records']} records/{m['complete_style_profiles']} profiles. Incomplete:{m['incomplete_primary_records']} records/{m['incomplete_style_profiles']} profiles. Missing glyphs produce null widths and actual heights.",
        f"{len(m['complete_profile_width_over640'])} complete profiles exceed nominal640 width. {m['epilogue_complete_objects']}/11 complete epilogue objects have all metrics. {len(m['panel_units_with_nominal_metric_box_overlap'])}/9 character panels have nominal metric-box intersections; these are not verified ink collisions.",
        '- Complete epilogues retain all authored rows, terminal blanks and timings. Outro rectangle at(.5,.4) is[0,-48,640,432], not a safe-area guarantee. No automatic wrapping or shrink is proved.',
        '- Reward triples model category, actor name and success separately. Their metrics do not clear portrait/progress controls, subtitle bottom edge or queue/state behavior.',
        '- Six-object character panels use source34/35/36 styles,0.9 detail prefixes and six anchors. LEFT justification uses the translated rectangle left edge, not the anchor as an invented text origin.512x256 texture size is not a text capacity.',
        '- Instruction full height is H0+H2+H3+30 and horizontal round pair W0+15+W1. Mode3 closing is H0+H3+15 with no counter/combat. The synthetic568.2 cross-product is not a reachable-state finding. All constituent metrics are refreshed against004.',
        '- Biographies remain logical units with no adopted physical reflow. Existing conditional scroll-layout evidence is preserved.','',
        'The existing unadopted biography proposal is also remeasured against actual004:331 physical proposal rows across nine profiles, all119 prose joins exact, no new breaks or prose changes. Supplied rows satisfy the bounded425-unit/79-UTF16 horizontal checks; original512-row limit and persistent-style behavior remain explicit. This is not a new layout adoption, ink review or runtime pass.','',
        '## Capacity and next action','',
        'No known current append-cell shortfall is inferred from raw atlas totals. The exact missing sets still block complete glyph coverage. A future builder must derive all placements and guards from current demand and every retained glyph, then verify bytes/pixels independently. Do not silently shorten approved meaning or transfer a glyph across font families.',
        'If a representation or composed-layout limit fails, compare a supply/runtime redesign, an explicitly approved layout/prose change, or a narrower declared claim. Static supply and metric diagnostics do not establish2048 texture acceptance, memory residency, readability or release fitness.','',
        '## Reproduce','',
        'python -B '+SCRIPT+' --check',
        'python -B -m unittest discover -s tests -p test_ui_font_requirements_015.py','',
        '--write exclusively creates these two new reports. Pins, helper reconstruction, all source hashes, exact source bytes, same-context biography joins and guard geometry fail closed.','',
        '## Limits','']+['- '+x for x in r['limits']]
    return ('\n'.join(lines)+'\n').encode()


def main():
    if not __debug__:raise RuntimeError('Assertions are required')
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    if a.write and any((ROOT/x).exists()for x in [OUT,DOC]):raise FileExistsError('Immutable audit outputs already exist')
    r=build();outputs=[encode(r),markdown(r)]
    if a.write:
        for path,raw in zip([OUT,DOC],outputs):
            with (ROOT/path).open('xb')as f:f.write(raw)
    if a.write or a.check:
        for path,raw in zip([OUT,DOC],outputs):assert (ROOT/path).read_bytes()==raw,path
    recheck(r)
    print(json.dumps(dict(records=753,known=752,unknown=1,
        SIMPLE_union=r['combined_SIMPLE']['deduplicated_union'],SIMPLE_missing=r['combined_SIMPLE']['actual_SIMPLE004_missing'],
        ORNATE_missing=r['per_font_requirements']['FONT_ORNATE']['missing'],metric_summary=r['metric_summary'],
        source_hashes=len(r['source_hashes']),output_sha256={p:sha(raw)for p,raw in zip([OUT,DOC],outputs)}),ensure_ascii=False,indent=2))


if __name__=='__main__':main()
