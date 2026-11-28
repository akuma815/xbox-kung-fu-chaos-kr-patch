"""Current573 exact source consumers and font demand, file-only first publication.

No changes to fonts, prose, sources, products or prior reports. All39 missing
SIMPLE glyphs remain a single deduplicated requirement, never a partial build.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import struct
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
SCRIPT='workspace/scripts/analyze_ui_font_requirements_013.py'
TEST='tests/test_ui_font_requirements_013.py'
OUT='work/analysis/ui_font_requirements_013.json'
DOC='docs/ui_font_requirements_013.md'
OLD='work/analysis/ui_font_requirements_012.json'
CAT='workspace/text/reports/draft_worklist_012.json'
HELPER='workspace/scripts/draft_checkpoint_004.py'
CONSUMER_HELPER='workspace/scripts/level_description_consumer_evidence_001.py'
PINS={
    OLD:'fd18f9694b8ebc02366d1d1b19cd44d7346666dfd937312ed21402ac256abbe7',
    CAT:'b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab',
    HELPER:'38a426c560a7c4a586c25b9ab01a039badd1e69c2d8d8cfaaa33d34b13736845',
    CONSUMER_HELPER:'3f6414d108e0ad86fd2858a76997e3d614251670000044a2c2c7ed63b6569d39',
    'workspace/scripts/analyze_ui_font_requirements_012.py':'e6b6aafaf75ed786fe3912e5b5907cd54403bb46162b14c0a77b9bcc71390992',
}


def module(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


PREV=module('audit012_source','workspace/scripts/analyze_ui_font_requirements_012.py')
DESC=module('description_source',CONSUMER_HELPER)
BASE=PREV.BASE
rep=BASE.repertoire


def sha(raw):return hashlib.sha256(raw).hexdigest()


def build():
    hashes={}
    def read(p,expected=None):
        raw=(ROOT/p).read_bytes();h=sha(raw)
        assert expected is None or h==expected,(p,h,expected)
        assert p not in hashes or hashes[p]==h
        hashes[p]=h;return raw
    def load(p,expected=None):return json.loads(read(p,expected))
    for p,h in PINS.items():read(p,h)
    read(SCRIPT);read(TEST)
    old=load(OLD);cat=load(CAT)
    rebuilt=PREV.build();assert PREV.encoded(rebuilt)[0]==read(OLD)
    for p,h in old['source_hashes'].items():read(p,h)
    consumer=DESC.build(read,load)
    from draft_checkpoint import Inputs
    from draft_checkpoint_004 import load_current_004
    inputs=Inputs(ROOT)
    src=load('workspace/text/source/global_en_strings.json',cat['source_baseline_sha256'])
    current=load_current_004(inputs,cat,{},src['records'],cat['source_baseline_sha256'])
    for p,h in inputs.hashes.items():read(p,h)
    assert len(current)==cat['authored_unique_primary_records']==cat['independent_reviewed_primary_records']==573
    assert cat['human_approved_records']==0 and cat['previous_catalog_sha256']==old['catalog_sha256']
    assert list(current.values())==cat['records']
    old_by={e['id']:e for e in old['entries']};new_by={e['id']:e for e in consumer['entries']}
    assert set(current)-set(old_by)==set(new_by) and len(new_by)==110
    source_by={e['id']:e for e in src['records']};inf=read(src['source_path'],src['source_sha256'])
    entries=[]
    for id,r in current.items():
        s=source_by[id];raw=inf[s['line_offset']:s['line_offset']+s['line_size']]
        assert raw.hex()==s['raw_line_hex'] and sha(raw)==r['source_line_sha256']
        assert sha(r['draft_text'].encode())==r['draft_text_utf8_sha256']
        if id in old_by:
            e=copy.deepcopy(old_by[id])
            assert (e['draft_text'],e['wording_id'],e['draft_sha256'])==(r['draft_text'],r['wording_id'],r['draft_sha256'])
        else:
            c=new_by[id]
            assert (c['draft_text'],c['wording_id'],c['draft_sha256'],c['context_sha256'],c['independent_review_sha256'])==(
                r['draft_text'],r['wording_id'],r['draft_sha256'],r['context_sha256'],r['independent_review_sha256'])
            assert c['source_record']==s and not c['controls']
            e=dict(id=id,wording_id=r['wording_id'],draft_path=r['draft_path'],draft_sha256=r['draft_sha256'],
                draft_text=r['draft_text'],text_sha256=r['draft_text_utf8_sha256'],source_line_sha256=r['source_line_sha256'],
                source_record=copy.deepcopy(s),required_font_families=['FONT_SIMPLE'],
                font_demand_scope='exact_conditional_selected_description_subtitle',
                references=[dict(consumer_evidence='embedded description_consumer_evidence',source_context=DESC.CTX,
                    source_context_sha256=DESC.CTX_SHA,source_pointer_joins=copy.deepcopy(c['exact_pointer_joins']),
                    font='FONT_SIMPLE',style_index=3,scale=.8,line_spacing=1,conditional=True,later_writers_exhausted=False)],
                controls=[],initial_control_disable_flag=0,later_writers_exhausted=False,
                rendered_glyph_repertoire=rep(r['draft_text']),raw_repertoire=rep(r['draft_text']),
                independent_review_report=r['independent_review_report'],independent_review_sha256=r['independent_review_sha256'],
                human_approved=False,runtime_verified=False,selected_for_iso_by_this_audit=False)
        entries.append(e)
    assert len(entries)==573
    assert [e for e in entries if e['id'] in old_by]==old['entries']
    unknown=[e for e in entries if not e['required_font_families']]
    assert unknown==old['unresolved_entries'] and len(unknown)==13
    known=[e for e in entries if e['required_font_families']];assert len(known)==560

    per_font={};supplies={}
    for family,p in old['per_font_requirements'].items():
        chars=PREV.demand(entries,family);selected=[e for e in entries if family in e['required_font_families']]
        asset=p['current_candidate'];raw=read(asset['path'],asset['sha256']);supply=PREV.PREV.font_codes(raw);supplies[family]=supply
        missing=chars-supply;cap=p['capacity']['append_capacity'];used=p['capacity']['retained_used_append_cells']
        expanded=p['unchanged_expanded002'];expanded_supply=PREV.PREV.font_codes(read(expanded['path'],expanded['sha256']))
        per_font[family]=dict(primary_record_count=len(selected),wording_ids=[e['wording_id'] for e in selected],
            demand=rep(chars),current_candidate=copy.deepcopy(asset),missing=rep(missing),
            added_since_current463=rep(chars-set(p['demand']['characters'])),
            removed_since_current463=rep(set(p['demand']['characters'])-chars),
            unchanged_expanded002=dict(path=expanded['path'],sha256=expanded['sha256'],missing=rep(chars-expanded_supply)),
            capacity=dict(append_capacity=cap,retained_used_append_cells=used,current_free_cells=None if cap is None else cap-used,
                additions_needed=len(missing),used_after_all_missing_added=None if cap is None else used+len(missing),
                free_after_all_missing_added=None if cap is None else cap-used-len(missing),
                geometric_shortfall=None if cap is None else max(0,used+len(missing)-cap),runtime_capacity_verified=False,fonts_changed=False))
    assert {k:p['primary_record_count'] for k,p in per_font.items()}==dict(FONT_ORNATE=219,FONT_SIMPLE=335,FONT_SYSTEM=6,FONT_NUMBER=0)
    for family in ['FONT_ORNATE','FONT_SYSTEM','FONT_NUMBER']:
        assert per_font[family]['demand']==old['per_font_requirements'][family]['demand']
    biography=copy.deepcopy(old['biography_units']);assert len(biography)==119
    bio=set(''.join(e['draft_prose'] for e in biography));simple=PREV.demand(entries,'FONT_SIMPLE')
    new=PREV.demand([e for e in entries if e['id'] in new_by],'FONT_SIMPLE')
    combined=simple|bio;supply=supplies['FONT_SIMPLE'];missing=combined-supply
    old_missing=set(old['combined_SIMPLE']['actual_unified_SIMPLE002']['combined_missing']['characters'])
    new_missing=new-supply;overlap=old_missing&new_missing;marginal=new_missing-old_missing
    assert len(combined)==723 and len(missing)==39 and len(new_missing)==9 and len(overlap)==3
    assert missing==old_missing|new_missing and marginal==set('곁둑둣벨싼탕')
    assert not bio-supply
    combined_result=dict(scope='335 proven/conditional primary SIMPLE records plus119 separate biography units across9 profiles',
        primary_record_count=335,biography_profile_count=9,biography_logical_units=119,
        primary_demand=rep(simple),new110_demand=rep(new),biography_demand=rep(bio),
        primary_biography_overlap=rep(simple&bio),deduplicated_union=rep(combined),
        added_since_audit012_union=rep(combined-set(old['combined_SIMPLE']['deduplicated_union']['characters'])),
        removed_since_audit012_union=rep(set(old['combined_SIMPLE']['deduplicated_union']['characters'])-combined),
        actual_unified_SIMPLE002=dict(path=PREV.SIMPLE,sha256=hashes[PREV.SIMPLE],manifest=PREV.SIMPLEMAN,manifest_sha256=hashes[PREV.SIMPLEMAN],
            prior463_plus_biographies_missing=rep(old_missing),new110_missing=rep(new_missing),missing_overlap=rep(overlap),
            marginal_new_missing=rep(marginal),biography_missing=rep(bio-supply),combined_missing=rep(missing),
            dedup_equation='33 + 9 - 3 = 39',retained_used_append_cells=653,current_free_cells=22,capacity=675,
            additions_needed=39,used_after_all_missing_added=692,free_after_all_missing_added=-17,geometric_shortfall=17,
            current_records=878,records_if_all_added=917,all_demand_supplied=False,partial_supply_accepted=False,fonts_changed=False),
        retained_supply_not_pruned=True,layout_or_runtime_pass=False,
        excluded_tentative_combat_round16=True,
        limit='17-cell shortfall assumes all current supply retained. No pruning, packing change, atlas expansion, prose shortening or partial supply is selected.')
    assert per_font['FONT_ORNATE']['missing']['characters']=='롱'
    # No literal controls occur in this110. Each is a single authored row;
    # geometry is measured only when actual ABC membership is complete.
    fh,glyphs=BASE.abc_metrics(read(PREV.SIMPLE));models=[]
    for c in consumer['entries']:
        metric=BASE.measure(c['draft_text'],glyphs,{},scale=.8,spacing=1,height=fh[1])
        absent=set(c['draft_text'])-supply
        assert metric['authored_row_count']==1 and not metric['rows'][0]['action_icons']
        assert metric['all_glyph_metrics_supplied']==(not absent)
        models.append(dict(id=c['id'],wording_id=c['wording_id'],role=c['role'],actual_candidate_metric_model=metric,
            missing=rep(absent),nominal_width_overflow=None if absent else metric['max_width_range'][1]>640,
            nominal_height_overflow=None if absent else metric['nominal_height_if_all_required_glyphs_exist']>200,
            actual_layout_or_runtime_pass=False))
    complete=[e for e in models if not e['missing']['count']]
    metric_summary=dict(new110_records=110,complete_individual_metric_records=len(complete),incomplete_individual_metric_records=110-len(complete),
        complete_max_width=max(e['actual_candidate_metric_model']['max_width_range'][1] for e in complete),
        actual_missing_rows_have_null_width=True,hypothetical_glyph_substitution=False,
        complete_records_nominal_width_overflow=[e['id'] for e in complete if e['nominal_width_overflow']],
        whole_screen_fit_verified=False)
    unresolved_membership={}
    for family in ['FONT_SIMPLE','FONT_ORNATE']:
        unresolved_membership[family]=dict(raw_absent=rep(set(old['unresolved']['raw_repertoire']['characters'])-supplies[family]),
            hypothetical_prose_absent=rep(set(old['unresolved']['hypothetical_command_excluded_prose_repertoire']['characters'])-supplies[family]),
            font_assigned=False,control_state_resolved=False,allocated_in_capacity=False)
    result=dict(schema_version=1,audit_id='ui_font_requirements_013',unique_draft_count=573,known_consumer_draft_count=560,
        unresolved_consumer_draft_count=13,biography_profile_count=9,biography_logical_unit_count=119,
        biographies_outside_primary_denominator=True,excluded_tentative_combat_round16=True,
        human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,
        catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_bindings=cat['records'],previous_audit=OLD,previous_audit_sha256=hashes[OLD],
        catalog_helper=HELPER,catalog_helper_sha256=hashes[HELPER],helper_rebuilt_all573_exactly=True,
        current_selection_accounting=copy.deepcopy(cat['selection_accounting']),
        supersession=copy.deepcopy(old['supersession']),miniseries_supersession=copy.deepcopy(old['miniseries_supersession']),
        instruction_supersession=copy.deepcopy(old['instruction_supersession']),current_five_supersessions=copy.deepcopy(old['current_five_supersessions']),
        entries=entries,per_font_requirements=per_font,primary_rendered_union=rep(''.join(e['rendered_glyph_repertoire']['characters'] for e in known)),
        primary_raw_union=rep(''.join(e['draft_text'] for e in entries)),
        description_consumer_evidence=consumer,new110_actual_metric_models=models,metric_summary=metric_summary,
        biography_catalog=old['biography_catalog'],biography_catalog_sha256=old['biography_catalog_sha256'],
        biography_plan=old['biography_plan'],biography_plan_sha256=old['biography_plan_sha256'],
        biography_profiles=copy.deepcopy(old['biography_profiles']),biography_units=biography,
        combined_SIMPLE=combined_result,standalone_ORNATE003=copy.deepcopy(old['standalone_ORNATE003']),
        unresolved=copy.deepcopy(old['unresolved']),unresolved_entries=copy.deepcopy(unknown),unresolved_membership_only=unresolved_membership,
        source_hashes=dict(sorted(hashes.items())),source_disc_slices=copy.deepcopy(old['source_disc_slices']),
        preservation=dict(prior463_entries_unchanged=True,all_input_files_rehashed=True,unresolved13_unchanged=True,
            full_iso_rehash=False,new_fonts_built=False,prior_reports_replaced=False),
        limits=[
            '573 is the frozen current draft catalog, not an integrated or human-approved build.560 records have static/conditional family evidence;13 remain unresolved.119 biography units are separate. Tentative16 combat/round records are excluded.',
            'All463 previous audit entries remain verbatim. Exactly110 reviewed description/lock records are appended. Prior names002 and five current supersessions remain intact; historical alternatives are not added to demand.',
            'Description consumers are derived from exact tables and selection/getter/factory chains, not enum spelling. Runtime accepted state, resource residency, last qualifying node, later writers and visibility remain conditional.',
            '335 primary SIMPLE records plus biographies need723 codepoints/690 Hangul. Actual SIMPLE002 misses39, the union of prior33 and new9 with3 overlap. Retaining653 cells needs692/675,17 too many. No partial glyph supply is accepted or built.',
            'Current ORNATE demand is unchanged from audit012 and still misses 롱. The512x2048 capacity is provisional: sourceV/4 static preservation is proven, original textures topped out at1024, runtime GPU/peak budget is unknown.',
            'All110 descriptions/locks use style3/SIMPLE conditionally, scale0.8, line spacing1 and one authored row. Shared layout has no automatic wrapping/shrink.640x200 is a rectangle, not a verified display safe area.',
            'Rows lacking actual font records retain null widths. Complete metrics do not verify raster/blend, time-dependent jitter, neighboring controls, overscan, dynamic state or runtime fit. No hypothetical missing-glyph metrics are used.',
            'The13 unresolved short labels keep unknown family/control interpretation. Font membership diagnostics are not an allocation decision or evidence that source keys are unused.',
            'No fonts, translations, source files, game resources, ISO, prior reports, UI, emulator or process state changed. Only new source-evidence helper, audit generator, tests and reports are created.',
        ])
    PREV.recheck(result)
    return result


def encoded(r):
    c=r['combined_SIMPLE'];a=c['actual_unified_SIMPLE002'];m=r['metric_summary']
    lines=['# Font requirements013: current573 plus separate biographies','',
        'Frozen catalog012:573 current drafts,560 proven/conditional font records and13 unresolved. Separate biography scope remains9 profiles/119 logical units. The16 tentative combat/round texts are excluded. No font build, product approval, integration or runtime verification.','',
        '## Exact supply result','',
        '**SIMPLE needs723 codepoints/690 Hangul** across335 primary records plus119 biography units. Final SIMPLE002 misses **39**. Retaining653 append cells requires **692/675**, a **17-cell shortfall**. Current22 free cells cannot cover the complete scope.','',
        '- Deduplicated deficit: prior33 + new110 deficit9 − overlap3 =39.',
        '- Six additional missing characters beyond audit012: '+a['marginal_new_missing']['characters'],
        '- Exact missing39: '+a['combined_missing']['characters'],
        '- The font-planning input is combined_SIMPLE.deduplicated_union; actual missing supply is combined_SIMPLE.actual_unified_SIMPLE002.combined_missing. Both include characters and U+ codepoints.',
        '- No partial glyph supply, fallback, prose shortening, pruning, repack or atlas growth has been chosen.',
        '- ORNATE demand is unchanged and still misses 롱. Its provisional geometry could hold one more cell, but the current candidate does not already contain it.','',
        '## Current family demand','']
    for f,p in r['per_font_requirements'].items():
        lines.append(f"- {f}: {p['primary_record_count']} primary records; {p['demand']['count']} codepoints/{p['demand']['hangul_count']} Hangul; actual candidate missing{p['missing']['count']}.")
    lines+=['','## Exact110 consumer proof','',
        'The110 joins comprise23 ordinary descriptions,13 battle descriptions,6 championship descriptions,23 DESC_3 variants,23 DESC_4 variants and22 locks. Every source key/pointer and source line is bound in JSON.','',
        'Ordinary/BAT getters use3*first+second. The championship getter0x1647F0 uses only its first argument; its second argument is ignored. The source state-vtable writes and virtual+0x40 pointers are verified. The copied mode0 list contains23 normal nodes and4 specialized training nodes; the latter are outside this110.','',
        'For normal copied nodes,0x160BF0 return3/4 selects DESC_3/DESC_4 into record+0x2C; other values call the virtual description getter. Other list modes use the independently bounded builder0x156470. Locks enter record+0x30. Getter0x15A950 returns the last node with+0x1C==0: flag+0x0C==0 selects description; a nonzero flag selects the ordinary lock when owner mode0, or a separate general-lock fallback for modes>=2. Miniseries owner mode1 is outside this new110.','',
        'The screen virtual+0x24 result reaches0x140B50, which creates keyed style3/context4 text. This connects source pointer selection to FONT_SIMPLE, not just to an enum or an unused key occurrence. Selection, live state and all later writers remain conditional.','',
        '## Subtitle geometry and actual metric limits','',
        'Style3 is SIMPLE, scale0.8, line spacing1, center/middle, textRGBA(200,200,200,255), shadow(34,34,34,170), with Wonk. Its rectangle is x0..640 and y480*restY ±100. The four selection FES files use restY0.82, giving center(320,393.6) and rectangle[0,293.6,640,493.6]. Its lower edge extends below the canvas; the rectangle is not a visibility guarantee.','',
        'All110 current strings have one authored row and no action/newline/prefix controls. There is no automatic wrapping or shrinking. The shared keyed constructor retains resident prose; no fixed copied prose buffer or static row cap is established. One supplied row has nominal height18.4. The separate dark background uses measured width+20 and height+10 padding, not a larger wrap width. Its time-dependent offset and CPU/GPU blending are not simulated.','',
        f"Actual SIMPLE002 supplies all ordinary glyphs for{m['complete_individual_metric_records']} of110 records;{m['incomplete_individual_metric_records']} remain incomplete. Missing rows have null actual widths. The widest complete row measures{m['complete_max_width']:.3f} nominal units. Complete rows over640: {len(m['complete_records_nominal_width_overflow'])}. These are metric checks, not a screen-fit or runtime pass.",'',
        '## Integrity and pending work','',
        'All463 previous entries are unchanged; source-only descriptions add exactly110 new current IDs. The catalog helper recreates all573 current draft/review bindings. Biography119 remains exact, separate and unchanged. The13 unresolved short labels remain verbatim without family/control assignment.','',
        'ORNATE512×2048 remains provisional: static sourceV/4 preservation does not establish GPU acceptance, deep-atlas visibility or runtime peak memory. Source textures did not exceed1024.','',
        '## Reproduce','',
        '`python -B '+SCRIPT+' --check`','',
        '`python -B -m unittest discover -s tests -p test_ui_font_requirements_013.py`','',
        f"Audit012 is recomputed first. The new consumer helper checks13 additional bounded ranges, inherited source ranges, exact pointer tables and110 draft/review bindings. All{len(r['source_hashes'])} input files and prior bounded disc slices are rechecked. No fullISO hash is claimed. --write refuses existing reports.",'',
        '## Limits','']
    lines+=['- '+x for x in r['limits']]
    return (json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode(),('\n'.join(lines)+'\n').encode()


def main():
    if not __debug__:raise RuntimeError('Assertions required')
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');args=p.parse_args()
    if args.write and any((ROOT/p).exists() for p in [OUT,DOC]):raise FileExistsError('Existing reports are immutable')
    r=build();raws=encoded(r)
    if args.write:
        for p,b in zip([OUT,DOC],raws):
            with (ROOT/p).open('xb') as f:f.write(b)
    if args.check or args.write:
        for p,b in zip([OUT,DOC],raws):assert (ROOT/p).read_bytes()==b,p
    PREV.recheck(r)
    print(json.dumps(dict(records=573,known=560,unresolved=13,SIMPLE_union=723,SIMPLE_missing=39,
        required_append_cells=692,capacity=675,shortfall=17,ORNATE_missing=1,metric_summary=r['metric_summary'],
        source_hashes=len(r['source_hashes']),output_sha256=[sha(b) for b in raws]),indent=2))


if __name__=='__main__':main()
