"""Frozen1017 source-route and unchanged004/SYSTEM002 glyph audit. File-only."""
from pathlib import Path
import argparse, copy, hashlib, importlib.util, json, math, re, struct, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import analyze_ui_font_requirements_015 as prior
SCRIPT='workspace/scripts/analyze_ui_font_requirements_016.py'
TEST='tests/test_ui_font_requirements_016.py'
PINS='workspace/scripts/ui_font_requirements_016_pins.json'
OUT='work/analysis/ui_font_requirements_016.json'
DOC='docs/ui_font_requirements_016.md'
CAT='workspace/text/reports/draft_worklist_015.json'
HELPER='workspace/scripts/draft_checkpoint_007.py'
OLD='work/analysis/ui_font_requirements_015.json'
CONTEXTS={n:'work/'+n+'_context_001/context.json' for n in ['settings_control','remaining_reward','results_statistics','remaining_frontend']}
EXTRAS=['work/results_statistics_context_001/value_trace/report.json','work/results_statistics_context_001/value_trace/adjunct_001.json','work/remaining_frontend_context_001/warning_trace/evidence.json','work/remaining_frontend_context_001/warning_trace/adjunct_001_evidence.json']
sha=prior.sha
encode=prior.encode
rep=prior.rep

def build():
    hashes={}
    def read(p,h=None):
        raw=(ROOT/p).read_bytes();digest=sha(raw)
        assert h is None or digest==h,(p,'hash mismatch')
        assert p not in hashes or hashes[p]==digest
        hashes[p]=digest;return raw
    def load(p,h=None):return json.loads(read(p,h))
    pins=load(PINS);assert pins['publication_gate']=='catalog015_frozen1017'
    for p,h in pins['pins'].items():read(p,h)
    for p in [SCRIPT,TEST]:read(p)
    old=load(OLD)
    assert prior.encode(prior.build())==read(OLD),'Prior audit reproduction failed'
    for p,h in old['source_hashes'].items():read(p,h)
    cat=load(CAT);assert cat['authored_unique_primary_records']==1017
    assert cat['human_approved_records']==0 and cat['independent_reviewed_primary_records']==1017
    current={r['id']:r for r in cat['records']};assert len(current)==1017
    publisher=prior.module('checkpoint015_for016','workspace/scripts/publish_draft_checkpoint_015.py')
    replay=publisher.assemble_current(ROOT)
    assert replay[3]==cat['records'],'Frozen1017 helper replay differs'
    for p,h in replay[0].hashes.items():read(p,h)
    for p,h in replay[0].external_hashes.items():read(p,h)
    contexts={n:load(p)for n,p in CONTEXTS.items()}
    extras={p:load(p)for p in EXTRAS}
    # Verify each context source file before adopting its byte-anchored joins.
    for ctx in list(contexts.values())+list(extras.values()):
        for key in ['inputs','input_files','source_guards']:
            v=ctx.get(key,{})
            if isinstance(v,dict):
                for p,h in v.items():
                    if isinstance(h,str)and re.fullmatch('[0-9a-f]{64}',h):read(p,h)
                    elif isinstance(h,dict)and 'sha256'in h:read(p,h['sha256'])
            elif isinstance(v,list):
                for v0 in v:
                    if isinstance(v0,dict)and 'path'in v0 and 'sha256'in v0:read(v0['path'],v0['sha256'])
    xbe=read('extracted/disc/default.xbe');u32=lambda p:struct.unpack_from('<I',xbe,p)[0]
    sections=[struct.unpack_from('<9I',xbe,u32(0x120)-u32(0x104)+i*56)for i in range(u32(0x11c))]
    def off(va,n):
        ss=[s for s in sections if s[1]<=va and va+n<=s[1]+s[4]];assert len(ss)==1
        return ss[0][3]+va-ss[0][1]
    checks=[]
    def tree(v,label):
        if isinstance(v,list):
            for i,x in enumerate(v):tree(x,label+'/'+str(i))
        elif isinstance(v,dict):
            raw=v.get('raw_hex',v.get('bytes_hex',v.get('bytes')))
            va=v.get('va_start',v.get('start_va',v.get('va',v.get('start'))))
            if isinstance(raw,str)and re.fullmatch('(?:[0-9a-fA-F]{2})+',raw)and isinstance(va,(str,int)):
                try:va=int(va,0)if isinstance(va,str)else va
                except ValueError:va=None
                if va is not None:
                    b=bytes.fromhex(raw);p=off(va,len(b));assert xbe[p:p+len(b)]==b,label
                    if 'file_offset'in v:assert p==v['file_offset'],label
                    checks.append(dict(evidence=label,va=hex(va),file_offset=p,size=len(b),sha256=sha(b)))
            for k,x in v.items():
                if k!='instructions':tree(x,label+'/'+k)
    for n,c in contexts.items():tree(c,CONTEXTS[n])
    for p,c in extras.items():tree(c,p)
    names={int(i):s['name']for i,s in old['style_evidence'].items()}
    names.update({37:'STYLE_CONTROL_ACTION',41:'STYLE_UNLOCK_PROGRESS',42:'STYLE_UNLOCK_PROGRESS_BAR'})
    styleraw=read('extracted/jam/global_en/fontstyle.txt');styles={}
    for i,name in sorted(names.items()):
        m=re.search(rb'CFontStyleTemplate\s+'+name.encode()+rb'\s*\{[^}]*\}',styleraw);assert m
        raw=m.group()
        def scalar(k):return float(re.search(k.encode()+rb'\s*\(\s*([\d.]+)',raw).group(1))
        def token(k):return re.search(k.encode()+rb'\s*\(\s*\w+\s+(\w+)',raw).group(1).decode()
        styles[i]=dict(index=i,name=name,font=token('Font'),scale=scalar('FontScale'),line_spacing=scalar('LineSpacing'),horizontal=token('HorizontalJustification'),vertical=token('VerticalJustification'),source_path='extracted/jam/global_en/fontstyle.txt',byte_offset=m.start(),raw_hex=raw.hex(),sha256=sha(raw))
    routes={id:[]for id in current}
    def add(key,indices,evidence):
        id=key if key.startswith('global_en:')else 'global_en:'+key
        if id not in routes:return
        assert indices and evidence
        routes[id].append(dict(styles=indices,evidence=evidence,conditional=True,runtime_verified=False))
    oldmetrics={r['id']:r for r in old['actual_metric_models']}
    for e in old['entries']:
        id=e['id']
        if id in oldmetrics:add(id,[p['style_index']for p in oldmetrics[id]['profiles']],dict(audit=OLD,id=id))
    # EN FES attributes are literal key joins, never inferred from key spelling.
    byname={s['name']:i for i,s in styles.items()}
    for p0 in sorted((ROOT/'extracted/jam').glob('*_en/*.fes')):
        if p0.parent.name not in ['global_en','front_end_en']:continue
        p=p0.relative_to(ROOT).as_posix();raw=read(p)
        comments=[(m.start(),m.end())for m in re.finditer(rb'<!--.*?-->',raw,re.S)]
        for m in re.finditer(rb'<([A-Z]+)\b([^>]*)>',raw):
            if any(a<=m.start()<b for a,b in comments):continue
            tag=m.group(1).decode();a={k.decode():v.decode()for k,v in re.findall(rb'(\w+)="([^"]*)"',m.group(2))}
            for attr,key in a.items():
                si=[]
                if tag=='SCREEN'and attr=='title':si=[0]
                elif tag=='SCREEN'and attr in ['positivebuttontext','negativebuttontext']:si=[1 if attr=='positivebuttontext'else 2]
                elif tag in ['OPTION','TOGGLE','SOUNDTRACK','SOUNDTRACKSONG']and attr in ['subtitle','lock','altlock']:si=[3]
                elif tag=='OPTION'and attr=='text':si=[6,7]
                elif tag in ['TOGGLE','SOUNDTRACK','SOUNDTRACKSONG']and attr=='text':si=[10,12]
                elif tag=='STATIC'and attr=='text'and a.get('textstyle')in byname:si=[byname[a['textstyle']]]
                if si:add(key,si,dict(path=p,sha256=hashes[p],byte_offset=m.start(),raw_hex=m.group().hex(),tag=tag,attribute=attr,attributes=a))
    sc=contexts['settings_control']
    saving_key=b'IDS_OPTIONS_SUBTITLE_SAVING\0';assert xbe[off(0x2eb5e0,len(saving_key)):off(0x2eb5e0,len(saving_key))+len(saving_key)]==saving_key
    add('IDS_OPTIONS_SUBTITLE_SAVING',[3],dict(context=CONTEXTS['settings_control'],literal_key_va='0x2eb5e0',bounded_evidence=[r for r in sc['bounded_instruction_evidence']if r['id'].startswith('saving_subtitle') or r['id']=='subtitle_factory']))
    for row in sc['dynamic_logical_units']['action_panel']['pairs']:add(row['label_key'],[37],dict(context=CONTEXTS['settings_control'],action_pair=row))
    for key in sc['dynamic_logical_units']['controller_headers']['keys']:add(key,[0],dict(context=CONTEXTS['settings_control'],controller_headers=sc['dynamic_logical_units']['controller_headers']))
    for prop,rows in sc['subtitle_producer']['mappings'].items():
        for row in rows:
            if row['key']:add(row['key'],[3],dict(context=CONTEXTS['settings_control'],property=prop,mapping=row,producer=sc['subtitle_producer']['chain']))
    for u in sc['logical_option_units']:
        if u.get('descriptor'):
            for v in u['values']:add(v['key'],[11,13],dict(context=CONTEXTS['settings_control'],logical_option=u))
    rw=contexts['remaining_reward']
    for row in rw['all_reward_records']:
        for field,si in [('title',39),('subtitle',3)]:add(row['fields'][field]['target']['text'],[si],dict(context=CONTEXTS['remaining_reward'],reward=row,selected_field=field))
    for row in rw['category_pointer_table']:
        if row['index']!=0:add(row['target']['text'],[40],dict(context=CONTEXTS['remaining_reward'],category=row))
    for key,r in rw['consumer']['generic_text'].items():add(key,[r['style_index']],dict(context=CONTEXTS['remaining_reward'],generic=r))
    for e in contexts['results_statistics']['entries']:
        for r in e['routes']:
            if isinstance(r.get('style'),int):add(e['key'],[r['style']],dict(context=CONTEXTS['results_statistics'],route=r))
            elif r.get('kind')=='dynamic_stat_key_table':add(e['key'],[28,29],dict(context=CONTEXTS['results_statistics'],route=r,multistat_evidence=EXTRAS[1]))
            elif r.get('kind')=='unlock_completion_suffix':add(e['key'],[41,42],dict(context=CONTEXTS['results_statistics'],route=r))
            elif r.get('kind')=='star_numeric_suffix':add(e['key'],[30,27],dict(context=CONTEXTS['results_statistics'],route=r,format_evidence=EXTRAS[:2]))
    for e in contexts['remaining_frontend']['entries']:
        for r in e['routes']:
            kind=r.get('kind')
            si={'cursor_dead_complete':[9],'character_subtitle_state_dispatch':[3],'two_unlock_progress_formatters':[41,42],'level_selector':[15],'HUD_producer':[4]}.get(kind)
            if si:add(e['key'],si,dict(context=CONTEXTS['remaining_frontend'],route=r))
    glyphs={};assets={}
    for f,p in old['per_font_requirements'].items():
        a=p['current_candidate'];raw=read(a['path'],a['sha256']);glyphs[f]=prior.abc(raw);assets[f]=copy.deepcopy(a)
    # SYSTEM002 had147 geometric unused cells, but no prior safe-capacity claim.
    gm=load('work/font_expanded_candidates_002/system/glyph_map.json')
    h,g,rs=glyphs['FONT_SYSTEM'];assert h[2:4]==(512,512)
    occupied={(r['allocation'][1]-256)//28*25+r['allocation'][0]//20 for r in gm};assert len(occupied)==78
    blocked=[];safe=[]
    for slot in range(225):
        if slot in occupied:continue
        box=[slot%25*20,256+slot//25*28,slot%25*20+20,256+slot//25*28+28];over=[]
        for r in rs:
            u,v,u1,v1=r['uv'];support=[math.floor(h[2]*u-.5),math.floor(h[3]*v-.5),math.floor(h[2]*u1-.5)+2,math.floor(h[3]*v1-.5)+2]
            if max(box[0],support[0])<min(box[2],support[2])and max(box[1],support[1])<min(box[3],support[3]):over.append(dict(codepoint=r['codepoint'],linear_support=support))
        if over:blocked.append(dict(slot=slot,box=box,sampled_by=over))
        else:safe.append(slot)
    assert [b['slot']for b in blocked]==list(range(78,103))and len(safe)==122
    systemcapacity=dict(total_geometric_cells=225,occupied_cells=78,unoccupied_cells=147,blocked_unoccupied_cells=blocked,safe_future_slots=safe,safe_future_cell_count=122,sampling='W*U,H*V all303 records; half-texel linear support',future_placement_verified=False,runtime_capacity_verified=False)
    entries=[];metrics=[]
    oldentries={r['id']:r for r in old['entries']}
    for id,c in current.items():
        si=sorted({i for r in routes[id]for i in r['styles']});families=sorted({styles[i]['font']for i in si})
        text=c['draft_text'];rawrep=rep(text);rendered=None;profiles=[]
        if si:
            body,mult,controls=prior.controlled(text);rendered=rep(re.sub(r'\\.','',body))
            for i in si:
                # Existing exact metrics include coherent controller icon configurations.
                cached=next((p for p in oldmetrics.get(id,{}).get('profiles',[])if p['style_index']==i),None)
                if cached is not None and oldentries[id]['draft_text']==text:profile=copy.deepcopy(cached)
                else:profile=prior.metrics(text,styles[i],glyphs,{})
                profiles.append(profile)
        entries.append(dict(id=id,wording_id=c['wording_id'],draft_text=text,text_sha256=sha(text.encode()),styles=si,required_font_families=families,raw_repertoire=rawrep,rendered_glyph_repertoire=rendered,source_routes=routes[id],unknown_route=not si,actual_width_if_unknown=None,human_approved=False,runtime_verified=False))
        if profiles:metrics.append(dict(id=id,profiles=profiles))
    perfont={}
    for f,a in assets.items():
        selected=[e for e in entries if f in e['required_font_families']];demand=set(''.join(e['rendered_glyph_repertoire']['characters']for e in selected));missing=demand-set(map(chr,glyphs[f][1]));cap=copy.deepcopy(old['per_font_requirements'][f]['capacity'])
        if f=='FONT_SYSTEM':cap=copy.deepcopy(systemcapacity)
        if 'safe_future_cell_count'in cap:cap.update(additions_needed=len(missing),safe_remaining_before_new_guard_analysis=cap['safe_future_cell_count']-len(missing),future_placement_verified=False)
        perfont[f]=dict(primary_record_count=len(selected),ids=[e['id']for e in selected],demand=rep(demand),missing=rep(missing),current_candidate=a,capacity=cap)
    bio=old['combined_SIMPLE']['biography_demand'];simple=set(perfont['FONT_SIMPLE']['demand']['characters']);union=simple|set(bio['characters']);missing=union-set(map(chr,glyphs['FONT_SIMPLE'][1]));cap=copy.deepcopy(old['combined_SIMPLE']['capacity'])
    combined=dict(primary_demand=rep(simple),biography_demand=bio,biography_profiles=9,biography_logical_units=119,biographies_outside_primary_denominator=True,deduplicated_union=rep(union),missing=rep(missing),biography_missing=rep(set(bio['characters'])-set(map(chr,glyphs['FONT_SIMPLE'][1]))),capacity=cap,required_occupied_cells_if_all_added=712+len(missing),safe_remaining_before_new_guard_analysis=886-len(missing))
    credits_draft=load('work/credits_package_001/draft.json','c813bcbf1f15fa7146d9be3fb228b45e80425bf5c32e02a4288da56d36593134')
    credits_context=load('work/credits_package_001/context.json')
    for p,h in credits_context['protected_inputs'].items():read(p,h)
    credit_source_context=load(credits_draft['context'],credits_draft['context_sha256']);tree(credit_source_context,'credits/source_context')
    credit_metrics={r['line']:r for r in credits_context['metrics']}
    credit_source=read('extracted/jam/front_end_en/credits.inf',credits_draft['source_sha256'])
    credits_families={f:[]for f in ['FONT_SIMPLE','FONT_ORNATE']}
    for e in credits_draft['entries']:
        source=bytes.fromhex(e['source_raw_hex']);assert credit_source[e['source_offset']:e['source_offset']+len(source)]==source
        assert credit_metrics[e['line']]['font']in ['ORNATE004','SIMPLE004']
        f='FONT_ORNATE'if credit_metrics[e['line']]['font']=='ORNATE004'else 'FONT_SIMPLE'
        body=re.sub(r'^\{t\d+\}','',e['draft_text']);assert not re.search('[{}]',body)
        credits_families[f].append(dict(id=e['id'],line=e['line'],draft_text=e['draft_text'],required_font_families=[f],rendered_body=body))
    assert len(credits_families['FONT_ORNATE'])==1 and len(credits_families['FONT_SIMPLE'])==79
    credit_demand={}
    for f,rows in credits_families.items():
        demand=set(''.join(r['rendered_body']for r in rows));missing=demand-set(map(chr,glyphs[f][1]));primary_missing=set(perfont[f]['missing']['characters'])
        credit_demand[f]=dict(rows=len(rows),demand=rep(demand),missing=rep(missing),overlap_with_primary_missing=rep(missing&primary_missing),incremental_missing_beyond_primary=rep(missing-primary_missing),proposed_combined_missing=rep(missing|primary_missing),row_bindings=rows)
    unknown=[e for e in entries if e['unknown_route']]
    metric_summary=dict(primary_records_modeled=len(metrics),style_profiles=sum(len(r['profiles'])for r in metrics),complete_profiles=sum(p['all_glyph_metrics_supplied']for r in metrics for p in r['profiles']),incomplete_profiles=sum(not p['all_glyph_metrics_supplied']for r in metrics for p in r['profiles']),whole_screen_fit_verified=False)
    pairs=[dict(font=f,character=c,codepoint=f'U+{ord(c):04X}')for f,p in perfont.items()for c in p['missing']['characters']]
    result=dict(schema_version=1,audit_id='ui_font_requirements_016',unique_draft_count=1017,known_consumer_draft_count=1017-len(unknown),unresolved_consumer_draft_count=len(unknown),catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_bindings=cat['records'],previous_audit=OLD,previous_audit_sha256=hashes[OLD],entries=entries,per_font_requirements=perfont,combined_SIMPLE=combined,missing_font_codepoint_pairs=pairs,missing_font_glyph_pair_count=len(pairs),unknown_route_entries=unknown,unknown_route_raw_union=rep(''.join(e['draft_text']for e in unknown)),unknown_route_allocation_made=False,style_evidence=styles,actual_metric_models=metrics,metric_summary=metric_summary,source_byte_rechecks=checks,biography_units=old['biography_units'],inherited_biography_metrics=old['biography_existing_proposal_fresh_metrics'],inherited_composed_screen_limits=old['composed_screen_limits'],candidate_sampling=old['candidate_sampling'],runtime_insertion_repertoire=dict(statistic_value_families=['FONT_ORNATE','FONT_SIMPLE'],numeric_characters='-0123456789.:/ ',value_styles=[30,27],localized_suffix_id='global_en:IDS_STARS_OUT_OF',full_value_domain_or_runtime_width_proven=False),credits=dict(included=False,comparison_only=True,review_state=credits_draft['review_state'],draft_path='work/credits_package_001/draft.json',authored_rows=80,per_font_requirements=credit_demand,reason='Separate preliminary credits demands; not1017 membership, not build selection or human approval.'),human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,source_hashes=dict(sorted(hashes.items())),source_disc_slices=old['source_disc_slices'],limits=[
        '1017 working drafts are not human approval, completed localization, runtime fit or release eligibility.',
        'Unknown routes are not allocated to any family. Generic PLAYER_TEAM toggle paths do not prove exact enum descriptor joins. Fullnames, PLAY and other unjoined keys remain explicit.',
        'FES routes are conditional on exact loaded screen, object acceptance, retained style, visibility and state. Demo/online/retire consumer gaps and warning-disc thisscreen mismatch remain.',
        'SINGLESTAT label28/value30 are ORNATE. MULTISTAT label29/value27 are SIMPLE. ADD_PLAYER/ADD_CPU cursor text is ORNATE9 at0.65, not SIMPLE subtitle.',
        'Missing glyphs have no substituted width or height. Original text and controls are unchanged. No automatic shortening, reflow or shrink.',
        'W*U and H*V sampling convention. Current004 safe future cells SIMPLE886 and ORNATE427 already exclude guards. Each new placement needs rederived guards; no new fonts built.',
        'Inherited whole-screen diagnostics remain limited to their old unchanged objects; they do not prove new screen compositions or runtime. No texture acceptance, memory, residency or full-game coverage is claimed.',
        'Nine biographies/119 logical units are separate from1017. Existing proposal is not adopted. Separate80-row credits proposal comparison is preliminary and not added to1017 or adopted.',
        'No originals, canonical translations, prior catalogs/audits/fonts, ISO, live docs, UI, emulator, windows, input or process operations.'
    ])
    prior.recheck(result);return result

def markdown(r):
    lines=['# Font requirements016: frozen1017','',f"Known conditional routes: {r['known_consumer_draft_count']}; unknown: {r['unresolved_consumer_draft_count']}. Nine biographies/119 units are separate. No human approval or runtime claim.",'','## Exact missing font/codepoint sets','']
    for f,p in r['per_font_requirements'].items():lines.append(f"- {f}: {p['primary_record_count']} records; {p['demand']['count']} codepoints; missing {p['missing']['count']}: {p['missing']['characters']}")
    s=r['combined_SIMPLE'];lines += ['',f"SIMPLE plus biographies: {s['deduplicated_union']['count']} codepoints; missing {s['missing']['count']}. Biographies alone missing {s['biography_missing']['count']}.",f"Missing primary font/codepoint pairs: {r['missing_font_glyph_pair_count']}. Full exact U+ pairs and per-record profiles are in the JSON.",'','## Unknown routes','',', '.join(e['id']for e in r['unknown_route_entries']),'','## Capacity','',f"SIMPLE safe future cells886; after all known combined additions at most{s['safe_remaining_before_new_guard_analysis']}. ORNATE safe future cells427; after additions at most{r['per_font_requirements']['FONT_ORNATE']['capacity']['safe_remaining_before_new_guard_analysis']}. New placements still need guard analysis. SYSTEM safe future122 of147 unoccupied cells;25 guards excluded. After25 additions at most97, before new guards. Coverage is measured against accepted002, not inferred from SIMPLE.",'','## Reproduction','',f'python -B {SCRIPT} --check',f'python -B -m unittest discover -s tests -p {Path(TEST).name}','','## Limits','']+['- '+s for s in r['limits']]
    lines+=['','## Separate credits proposal comparison','']
    for f,p in r['credits']['per_font_requirements'].items():lines.append(f"- {f}: {p['rows']} proposed rows; missing{p['missing']['count']}; overlaps primary missing{p['overlap_with_primary_missing']['count']}; incremental{p['incremental_missing_beyond_primary']['count']}: {p['incremental_missing_beyond_primary']['characters']}. Proposed combined missing{p['proposed_combined_missing']['count']}.")
    lines+=['','These80 proposed rows are separate from1017 and119 biography units. This comparison is not approval, build selection or whole-credits completion.']
    return ('\n'.join(lines)+'\n').encode()

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    if a.write and any((ROOT/p).exists()for p in [OUT,DOC]):raise FileExistsError('Immutable outputs exist')
    r=build();raws=[encode(r),markdown(r)]
    if a.write:
        for p,b in zip([OUT,DOC],raws):
            with (ROOT/p).open('xb')as f:f.write(b)
    if a.write or a.check:
        for p,b in zip([OUT,DOC],raws):assert (ROOT/p).read_bytes()==b,p
    print(json.dumps(dict(known=r['known_consumer_draft_count'],unknown=r['unresolved_consumer_draft_count'],missing={f:p['missing']for f,p in r['per_font_requirements'].items()},outputs={p:sha(b)for p,b in zip([OUT,DOC],raws)}),ensure_ascii=False))
if __name__=='__main__':main()
