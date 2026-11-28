"""Immutable 1025-draft conditional route / actual006 font audit; no product writes."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,math,re,struct,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import analyze_ui_font_requirements_015 as metric
SCRIPT='workspace/scripts/analyze_ui_font_requirements_017.py'
PINS='workspace/scripts/ui_font_requirements_017_pins.json'
TEST='tests/test_ui_font_requirements_017.py'
OUT='work/analysis/ui_font_requirements_017.json'
DOC='docs/ui_font_requirements_017.md'
CAT='workspace/text/reports/draft_worklist_016.json'
OLD='work/analysis/ui_font_requirements_016.json'
TEAM='work/unknown_font_routes_017/evidence.json'
REVIEW='work/sound_title_proposals_review_001/review.json'
ACCEPT='work/font_delta_independent_verify_006/acceptance.json'
FROZEN_METRICS='work/font_delta_independent_verify_006/demand/metrics.json'
sha=metric.sha
encode=metric.encode
rep=metric.rep

def require(x,label):
    if not x:raise ValueError(label)

def capacity(font,gmap,profile):
    h,g,records=font;cw,ch,cols,base,total=profile
    occupied=set()
    for row in gmap:
        x,y,w,hh=row['allocation'];require((w,hh)==(cw,ch),'allocation geometry')
        require(x%cw==0 and (y-base)%ch==0,'allocation alignment')
        slot=(y-base)//ch*cols+x//cw
        require(0<=slot<total and slot not in occupied,'allocation overlap');occupied.add(slot)
    support=[(r['codepoint'],[math.floor(h[2]*r['uv'][0]-.5),math.floor(h[3]*r['uv'][1]-.5),math.floor(h[2]*r['uv'][2]-.5)+2,math.floor(h[3]*r['uv'][3]-.5)+2])for r in records]
    safe=[];blocked=[]
    for slot in range(total):
        if slot in occupied:continue
        x=slot%cols*cw;y=base+slot//cols*ch;box=[x,y,x+cw,y+ch]
        overlap=[dict(codepoint=cp,support=s)for cp,s in support if max(x,s[0])<min(x+cw,s[2])and max(y,s[1])<min(y+ch,s[3])]
        if overlap:blocked.append(dict(slot=slot,box=box,sampled_by=overlap))
        else:safe.append(slot)
    return dict(total_geometric_cells=total,occupied_cells=len(occupied),unoccupied_cells=total-len(occupied),blocked_unoccupied_cells=blocked,safe_future_slots=safe,safe_future_cell_count=len(safe),sampling='actual all-record W*U,H*V half-texel linear support',future_placement_verified=False,runtime_capacity_verified=False)

def build():
    hashes={}
    def read(p,h=None):
        p=str(p).replace('\\','/');b=(ROOT/p).read_bytes();v=sha(b)
        require(h is None or h==v,'input pin '+p);require(p not in hashes or hashes[p]==v,'changed input '+p);hashes[p]=v;return b
    def load(p,h=None):return json.loads(read(p,h))
    pins=load(PINS);require(pins['publication_gate']=='catalog016_frozen1025','gate')
    for p,h in pins['pins'].items():read(p,h)
    read(SCRIPT);read(TEST)
    old=load(OLD);require((old['known_consumer_draft_count'],old['unresolved_consumer_draft_count'])==(995,22),'old routes')
    # Frozen explicit evidence dependencies, never broad mutable globs or live administrative docs.
    for p,h in old['source_hashes'].items():read(p,h)
    cat=load(CAT);require(cat['authored_unique_primary_records']==1025,'catalog count')
    import publish_draft_checkpoint_016 as publisher
    replay=publisher.assemble_current(ROOT)
    require(replay[3]==cat['records'],'catalog source replay')
    for p,h in replay[0].hashes.items():read(p,h)
    for p,h in replay[0].external_hashes.items():read(p,h)
    current={r['id']:r for r in cat['records']};require(len(current)==1025,'unique IDs')
    for r in old['catalog_bindings']:require(current[r['id']]==r,'old wording changed')
    team=load(TEAM);review=load(REVIEW);accept=load(ACCEPT)
    for p,h in team['inputs'].items():read(p,h)
    xbe=read('extracted/disc/default.xbe',team['source_xbe_sha256'])
    for row in team['ranges']+team['vtables']+team['literals']:
        b=bytes.fromhex(row['bytes_hex']);require(xbe[row['file_offset']:row['file_offset']+len(b)]==b,'team source range')
    joined={e['id']:e for e in team['entries']if e['styles']}
    expected={'global_en:PLAYER_TEAM_'+s for s in ['ONE','TWO','THREE','FOUR']}
    require(set(joined)==expected and all(e['styles']==[11,13]for e in joined.values()),'short teams only')
    require(all(current[i]['wording_id']==e['wording_id']for i,e in joined.items()),'team wording binding')
    reviewed={e['id']:e for e in review['entries']};require(len(reviewed)==8 and set(current)-{r['id']for r in old['entries']}==set(reviewed),'8 exact additions')
    for i,e in reviewed.items():
        require(current[i]['draft_text']==e['draft_text'] and sha(e['draft_text'].encode())==e['wording_sha256'],'new wording binding')
        read(e['authored_path'],e['authored_sha256'])
    styles={int(i):s for i,s in old['style_evidence'].items()}
    stylebytes=read('extracted/jam/global_en/fontstyle.txt')
    for s in styles.values():
        b=bytes.fromhex(s['raw_hex']);require(stylebytes[s['byte_offset']:s['byte_offset']+len(b)]==b,'style source')
    accepted=load('work/font_delta_independent_verify_006/accepted_pins.json')
    for p,h in accepted.items():read(p,h)
    oldaccepted=load('work/font_candidates_005_independent_verify/accepted_pins.json')
    for p,h in oldaccepted.items():read(p,h)
    assets={};glyphs={};capacities={}
    for family,folder,profile in [('SIMPLE','work/font_delta_candidates_006/assets/simple',(20,28,25,256,1600)),('ORNATE','work/font_delta_candidates_006/assets/ornate',(28,36,18,512,756)),('SYSTEM','work/system_expanded_candidate_003/assets',(20,28,25,256,225))]:
        path=folder+'/fe_font_'+family.lower()+'.abc';raw=read(path);font=metric.abc(raw);glyphs['FONT_'+family]=font
        assets['FONT_'+family]=dict(path=path,sha256=sha(raw),records=font[0][6],atlas=[font[0][2],font[0][3]],selected_for_build=False)
        capacities['FONT_'+family]=capacity(font,load(folder+'/glyph_map.json'),profile)
    a=old['per_font_requirements']['FONT_NUMBER']['current_candidate'];glyphs['FONT_NUMBER']=metric.abc(read(a['path'],a['sha256']));assets['FONT_NUMBER']=a
    require(glyphs['FONT_SIMPLE'][0][6]==997 and glyphs['FONT_ORNATE'][0][6]==609,'006 records')
    iconreport=load('work/analysis/instruction_text_consumer_001.json');icons={}
    for action in iconreport['action_icon_evidence']['actions']:
        for a in action['alternatives']:icons.setdefault((a['table'],a['configuration_selector']),{})[action['token']]=a['measured_advance_at_SIMPLE_height23']
    entries=[];metrics=[];oldentries={e['id']:e for e in old['entries']}
    for i,c in current.items():
        if i in oldentries:si=oldentries[i]['styles'];routes=copy.deepcopy(oldentries[i]['source_routes'])
        else:si=[p['style_index']for p in reviewed[i]['profiles']];routes=[dict(review_path=REVIEW,review_entry_sha256=sha(encode(reviewed[i])),styles=si,conditional=True,runtime_verified=False)]
        if i in joined:si=joined[i]['styles'];routes.append(dict(evidence=TEAM,entry=joined[i],styles=si,conditional=True,runtime_verified=False))
        families=sorted({styles[s]['font']for s in si});body,mult,controls=metric.controlled(c['draft_text'])
        rendered=rep(re.sub(r'\\.','',body))if si else None
        profiles=[metric.metrics(c['draft_text'],styles[s],glyphs,icons)for s in si]
        for p in profiles:
            for row in p['rows']:require(not row['action_icons'] or row['coherent_controller_configuration_widths'],'missing icon widths')
        entries.append(dict(id=i,wording_id=c['wording_id'],draft_text=c['draft_text'],text_sha256=sha(c['draft_text'].encode()),styles=si,required_font_families=families,raw_repertoire=rep(c['draft_text']),rendered_glyph_repertoire=rendered,source_routes=routes,unknown_route=not si,actual_width_if_unknown=None,human_approved=False,runtime_verified=False))
        if profiles:metrics.append(dict(id=i,wording_id=c['wording_id'],profiles=profiles,conditional=True,actual_layout_or_runtime_pass=False))
    unknown=[e for e in entries if e['unknown_route']]
    require(len(metrics)==1007 and len(unknown)==18,'route counts');require(all(not e['styles']for e in unknown),'unknown allocated')
    perfont={}
    for f,a in assets.items():
        rows=[e for e in entries if f in e['required_font_families']];d=set(''.join(e['rendered_glyph_repertoire']['characters']for e in rows));missing=d-set(map(chr,glyphs[f][1]))
        perfont[f]=dict(primary_record_count=len(rows),ids=[e['id']for e in rows],demand=rep(d),missing=rep(missing),current_candidate=a,capacity=capacities.get(f))
    # Independent006 alpha-support bounds: recompute every12 string/profile from pinned actual006 assets.
    mod=metric.module('independent006metric017','work/font_delta_independent_verify_006/demand/verify_metrics.py')
    fonts={}
    for f in ('simple','ornate'):
        prefix='work/font_delta_candidates_006/assets/'+f+'/';h,g=mod.parse(read(prefix+'fe_font_'+f+'.abc'));fonts[f]=(h,g,mod.alpha(read(prefix+'atlas.bc3')))
    acceptedmetrics=load(FROZEN_METRICS);exact=[]
    metricmap={m['id']:m for m in metrics}
    for e in acceptedmetrics['entries']:
        require(current[e['id']]['draft_text']==e['draft_text'],'metric exact wording')
        fresh=[mod.measure(e['draft_text'],p['style'],fonts)for p in e['profiles']]
        require(fresh==e['profiles'],'independent006 metric replay')
        for a,b in zip(metricmap[e['id']]['profiles'],fresh):require(a['max_width_range']==[b['max_width']]*2 and a['actual_height']==b['height'],'metric engines disagree')
        exact.append(dict(e,profiles=fresh))
    require(len(exact)==12 and sum(len(e['profiles'])for e in exact)==19,'demand scope')
    bio=copy.deepcopy(old['biography_units']);require(len(bio)==119,'bio count')
    bd=set(''.join(e['rendered_glyph_repertoire']['characters']for e in bio));bsupply=set(map(chr,glyphs['FONT_SIMPLE'][1]));combined=set(perfont['FONT_SIMPLE']['demand']['characters'])|bd
    bioresult=dict(logical_units=119,profiles=9,separate_from_primary=True,units=bio,demand=rep(bd),missing=rep(bd-bsupply),combined_primary_union=rep(combined),combined_missing=rep(combined-bsupply),layout_or_reflow_adopted=False)
    credits=copy.deepcopy(old['credits']);credits['reason']='Separate80-row proposal; not1025 membership, build selection, human approval or runtime.'
    for f,p in credits['per_font_requirements'].items():
        d=set(''.join(e['rendered_body']for e in p['row_bindings']));missing=d-set(map(chr,glyphs[f][1]));pm=set(perfont[f]['missing']['characters'])
        p.update(demand=rep(d),missing=rep(missing),overlap_with_primary_missing=rep(missing&pm),incremental_missing_beyond_primary=rep(missing-pm),proposed_combined_missing=rep(missing|pm))
    require(sum(p['rows']for p in credits['per_font_requirements'].values())==80,'credit count')
    pairs=[dict(font=f,character=c,codepoint=f'U+{ord(c):04X}')for f,p in perfont.items()for c in p['missing']['characters']]
    require(not pairs,'known current draft missing glyphs')
    require(not {'README.md','docs/STATUS.md'}&set(hashes),'live docs pinned')
    for p,h in hashes.items():require(sha((ROOT/p).read_bytes())==h,'final input drift '+p)
    for s in old['source_disc_slices']:
        with (ROOT/s['path']).open('rb')as f:f.seek(s['offset']);require(sha(f.read(s['size_bytes']))==s['sha256'],'disc slice')
    return dict(schema_version=1,audit_id='ui_font_requirements_017',catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_bindings=cat['records'],previous_audit=OLD,previous_audit_sha256=hashes[OLD],unique_draft_count=1025,known_consumer_draft_count=len(metrics),unresolved_consumer_draft_count=len(unknown),entries=entries,per_font_requirements=perfont,missing_font_codepoint_pairs=pairs,missing_font_glyph_pair_count=len(pairs),unknown_route_entries=unknown,unknown_route_allocation_made=False,style_evidence=styles,actual_metric_models=metrics,metric_summary=dict(primary_records_modeled=len(metrics),style_profiles=sum(len(m['profiles'])for m in metrics),complete_profiles=sum(p['all_glyph_metrics_supplied']for m in metrics for p in m['profiles']),incomplete_profiles=sum(not p['all_glyph_metrics_supplied']for m in metrics for p in m['profiles']),whole_screen_fit_verified=False),exact_new_and_team_alpha_bounds=exact,biographies=bioresult,credits=credits,supply_acceptance=dict(path=ACCEPT,sha256=hashes[ACCEPT],inherited_RGBA_preserved=accept['inherited_full_rgba_samples'],independent_mutation_rejections=accept['independent_mutation_rejections']),source_hashes=dict(sorted(hashes.items())),source_disc_slices=old['source_disc_slices'],human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,limits=['1025 working drafts; no human approval, release eligibility or game build.','1007 conditional routes do not prove screen fit, runtime residency or font loading.18 unknown routes remain unallocated; full team names are not short enum keys.','All known primary profiles recomputed from actual006/SYSTEM003 ABC; no missing substitution, shortening, rewriting or inherited004 width cache.','Exact12 strings/19 profiles include independently recomputed float32 widths and decoded alpha bounds; no GPU, shadow, Wonk or clipping claim.','Sampling-safe future capacity is rederived from all current ABC supports. New placements require their own guard analysis.','119 biography units and80 credits rows remain separate proposal comparisons, not primary membership.','Built-in raw soundtrack copy bound is31 UTF16 units plus NUL, not a general editor, user-media, persistence or layout limit.','Frozen995 candidate resources and historical ISOs are unchanged; the8 additions are not built.','Frozen inherited route evidence is rechecked, not mutable-glob historical procedure replay. No live administrative dependencies.'])

def markdown(r):
    lines=['# Font requirements017: current1025 drafts','',f"Conditional known routes: {r['known_consumer_draft_count']}; unresolved: {r['unresolved_consumer_draft_count']}. Known primary missing glyph pairs: {r['missing_font_glyph_pair_count']}.",'','## Actual fonts and bounds','']
    for f,p in r['per_font_requirements'].items():
        c=p['capacity'];lines.append(f"- {f}: {p['primary_record_count']} primary records, {p['demand']['count']} codepoints, {p['missing']['count']} missing."+(f" {c['occupied_cells']} occupied cells; {len(c['blocked_unoccupied_cells'])} unoccupied guard cells; {c['safe_future_cell_count']} sampling-safe future cells."if c else ''))
    lines+=['','## New and short-team profiles','']
    for e in r['exact_new_and_team_alpha_bounds']:lines.append(f"- {e['id']}: widths {[p['max_width']for p in e['profiles']]}; height {e['profiles'][0]['height']}. Exact text unchanged.")
    lines+=['','## Unknown routes','',', '.join(e['id']for e in r['unknown_route_entries']),'','## Separate populations','',f"119 biography units: {r['biographies']['missing']['count']} missing SIMPLE glyphs.80 credits rows: "+', '.join(f"{f} missing {p['missing']['count']}"for f,p in r['credits']['per_font_requirements'].items()),'','## Reproduction','',f'python -B {SCRIPT} --check',f'python -B -m unittest discover -s tests -p {Path(TEST).name}','','## Limits','']+['- '+x for x in r['limits']]
    return ('\n'.join(lines)+'\n').encode('utf8')

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    require(not a.write or not any((ROOT/p).exists()for p in [OUT,DOC]),'immutable output exists')
    r=build();out={OUT:encode(r),DOC:markdown(r)}
    if a.write:
        for p,b in out.items():
            with (ROOT/p).open('xb')as f:f.write(b)
    if a.write or a.check:
        for p,b in out.items():require((ROOT/p).read_bytes()==b,'output replay '+p)
    print(json.dumps(dict(known=r['known_consumer_draft_count'],unknown=r['unresolved_consumer_draft_count'],missing=r['missing_font_glyph_pair_count'],outputs={p:sha(b)for p,b in out.items()})))
if __name__=='__main__':main()
