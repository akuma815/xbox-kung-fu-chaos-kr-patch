"""Current426 primary and separate119 biography-unit font demand, file-only.

No font/prose/product changes. --write is exclusive; default/check are read-only.
The combined SIMPLE capacity is an exact set union, not summed deficits.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import struct

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_011.py'
TEST = 'tests/test_ui_font_requirements_011.py'
OUT = 'work/analysis/ui_font_requirements_011.json'
DOC = 'docs/ui_font_requirements_011.md'
OLD = 'work/analysis/ui_font_requirements_010.json'
CONSUMER = 'work/analysis/instruction_text_consumer_001.json'
CAT = 'workspace/text/reports/draft_worklist_010.json'
BIOCAT = 'workspace/text/reports/biography_worklist_001.json'
PLAN = 'work/analysis/biography_font_layout_plan_005.json'
BIO = 'work/biography_simple_candidate_001/assets/fe_font_simple.abc'
ORNATE = 'work/ornate_expanded_candidate_003/assets/fe_font_ornate.abc'
ORNMAN = 'work/ornate_expanded_candidate_003/assets/manifest.json'
ORNVERIFY = 'work/ornate_expanded_candidate_003/independent_verification.json'
PINS = {
    OLD:'75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900',
    CONSUMER:'f429ecbfd967ec3e2a0f23bbeebcc7dedbdcd856190bde4f1659dfd57503622b',
    CAT:'abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b',
    BIOCAT:'520c9175899341bd0d2601ed1c03d754b77e46beff075e4c60e9c38747c1f4ae',
    PLAN:'e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592',
    BIO:'19199725d124713b2f3db3c59b4ea169c1b6430fa473e35ebd7c7b72ccc4e994',
    ORNATE:'49a99afaf4250de03315055a8f0f25b365284d10c824a3fe33b5dbadbc0b5e82',
    ORNMAN:'26755845fd093fbfb5d959c23a7becf74e7a9f2f798d238c726b6e878a627c14',
    ORNVERIFY:'ae9cba6383ca4122e012e2685942ae77a58cc4197a5dac704ed77ed8c6e23e31',
}


def module(name, path):
    spec = importlib.util.spec_from_file_location(name,ROOT/path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


PREV = module('audit010_dependency','workspace/scripts/analyze_ui_font_requirements_010.py')
INST = module('instruction001_dependency','workspace/scripts/analyze_instruction_text_consumer_001.py')
rep = INST.repertoire


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def font_codes(raw):
    n = struct.unpack_from('<I',raw,24)[0]
    assert len(raw) == 28+24*n
    return {chr(struct.unpack_from('<H',raw,28+24*i+22)[0]) for i in range(n)}


def demand(entries, family):
    return set(''.join(e['rendered_glyph_repertoire']['characters'] for e in entries if family in e['required_font_families']))


def build():
    hashes = {}
    def read(p, expected=None):
        raw = (ROOT/p).read_bytes()
        h = sha(raw)
        assert expected is None or h == expected,(p,h,expected)
        hashes[p] = h
        return raw
    def load(p,expected=None):
        return json.loads(read(p,expected))
    for p,h in PINS.items():
        read(p,h)
    read(SCRIPT)
    read(TEST)
    old, consumer, cat, biocat, plan, ornman, ornverify = map(load,[OLD,CONSUMER,CAT,BIOCAT,PLAN,ORNMAN,ORNVERIFY])
    # Recompute source-backed prior evidence, including its exact bounded disc
    #member read. No fullISO rehash is implied by this task.
    rebuilt_old = PREV.audit()
    assert PREV.encoded(rebuilt_old)[0] == read(OLD)
    rebuilt_instruction = INST.build()
    assert INST.encoded(rebuilt_instruction)[0] == read(CONSUMER)
    for report in [old,consumer]:
        for p,h in report['source_hashes'].items():
            read(p,h)
    assert cat['authored_unique_primary_records'] == 426
    assert cat['independent_reviewed_primary_records'] == 426 and cat['human_approved_records'] == 0
    assert cat['selected_by_ISO_build_records'] == 63
    assert cat['previous_catalog_sha256'] == old['catalog_sha256']
    assert cat['separate_biography_catalog']['path'] == BIOCAT and cat['separate_biography_catalog']['sha256'] == hashes[BIOCAT]
    entries = copy.deepcopy(old['entries'])
    for e in consumer['entries']:
        source = e['source_record']
        entries.append(dict(id=e['id'],wording_id=e['wording_id'],draft_path=e['draft_path'],
            draft_sha256=e['draft_sha256'],draft_text=e['draft_text'],text_sha256=sha(e['draft_text'].encode()),
            source_line_sha256=sha(bytes.fromhex(source['raw_line_hex'])),source_record=copy.deepcopy(source),
            references=[dict(consumer_report=CONSUMER,consumer_sha256=hashes[CONSUMER],
                role=e['role'],style_indices=e['style_indices'],font='FONT_SIMPLE',conditional=True,
                source_identity=copy.deepcopy(e['exact_pointer_join']),
                prerequisite='Instruction type4 and game mode2 with exact actor/episode; initial/pause retained style23/26 and successful lookup, or selected copied lock flag branch -> subtitle style3. See exact per-role report.',
                later_writers_exhausted=False)],
            required_font_families=['FONT_SIMPLE'],font_demand_scope='proven_conditional_static_consumer',
            controls=copy.deepcopy(e['draft_tokens']),initial_control_disable_flag=0,
            rendered_glyph_repertoire=copy.deepcopy(e['rendered_ordinary_glyph_repertoire']),
            raw_repertoire=rep(e['draft_text']),action_icons_excluded_from_ordinary_font_demand=True,
            human_approved=False,runtime_verified=False,selected_for_iso_by_this_audit=False))
    assert len(entries)==426 and entries[:372]==old['entries']
    by_id = {e['id']:e for e in entries}
    assert len(by_id)==426 and set(by_id)=={e['id'] for e in cat['records']}
    src = load('workspace/text/source/global_en_strings.json',cat['source_baseline_sha256'])
    inf = read(src['source_path'],src['source_sha256'])
    by_source = {e['id']:e for e in src['records']}
    for r in cat['records']:
        e = by_id[r['id']]
        assert (e['wording_id'],e['draft_path'],e['draft_sha256'],e['draft_text'],e['source_line_sha256']) == (
            r['wording_id'],r['draft_path'],r['draft_sha256'],r['draft_text'],r['source_line_sha256'])
        source = by_source[r['id']]
        raw = inf[source['line_offset']:source['line_offset']+source['line_size']]
        assert raw.hex()==source['raw_line_hex'] and sha(raw)==r['source_line_sha256']
        read(r['draft_path'],r['draft_sha256'])
        read(r['independent_review_report'],r['independent_review_sha256'])
    unresolved = [e for e in entries if not e['required_font_families']]
    assert unresolved == consumer['unresolved_prior13'] and len(unresolved)==13
    known = [e for e in entries if e['required_font_families']]
    assert len(known)==413

    per_font = {}
    for family, before in old['per_font_requirements'].items():
        selected = [e for e in entries if family in e['required_font_families']]
        chars = demand(entries,family)
        asset = before['current_asset']
        supply = font_codes(read(asset['path'],asset['sha256']))
        original_path = 'extracted/jam/global_en/'+Path(asset['path']).name
        original = read(original_path)
        original_count = struct.unpack_from('<I',original,24)[0]
        count = struct.unpack_from('<I',read(asset['path']),24)[0]
        c = old['capacity_profiles'][family]
        used = count-original_count
        missing = chars-supply
        capacity = c['append_capacity']
        per_font[family] = dict(primary_record_count=len(selected),wording_ids=[e['wording_id'] for e in selected],
            demand=rep(chars),unchanged_candidate002=asset,missing_from_candidate002=rep(missing),
            new_demand_since372=rep(chars-set(before['demand']['characters'])),
            capacity=dict(append_capacity=capacity,retained_used_append_cells=used,
                free_append_cells=None if capacity is None else capacity-used,
                used_after_missing_addition=None if capacity is None else used+len(missing),
                free_after_missing_addition=None if capacity is None else capacity-used-len(missing),
                geometric_shortfall=None if capacity is None else max(0,used+len(missing)-capacity),
                runtime_capacity_verified=False,fonts_changed=False))
    assert {k:v['primary_record_count'] for k,v in per_font.items()} == dict(FONT_ORNATE=219,FONT_SIMPLE=188,FONT_SYSTEM=6,FONT_NUMBER=0)

    # Biography units remain a separate denominator. Join exact current prose
    #and every proposed line by wording identity, never union superseded drafts.
    assert biocat['profile_count']==9 and biocat['logical_units']==119
    assert biocat['conditional_layout_plan']==PLAN and biocat['conditional_layout_plan_sha256']==hashes[PLAN]
    for p,h in biocat['inputs'].items():
        read(p,h)
    assert plan['profile_count']==9 and plan['logical_prose_unit_count']==119
    profiles = {x['name']:x for x in plan['biographies']}
    biography_units, biography_profiles = [],[]
    for profile in biocat['profiles']:
        draft = load(profile['draft_path'],profile['draft_sha256'])
        read(profile['independent_review'],profile['review_sha256'])
        p = profiles[profile['actor']]
        assert p['draft_path']==profile['draft_path'] and p['draft_id']==draft['draft_id']
        units = {e['wording_id']:e for e in p['entries']}
        assert set(units)==set(profile['wording_ids'])=={e['wording_id'] for e in draft['entries']}
        for row in p['proposed_rows']:
            assert row['style']['font']==2, 'SIMPLE-only biography plan scope changed'
        for e in draft['entries']:
            planned = units[e['wording_id']]
            assert e['draft_prose']==planned['draft_prose']
            assert sha(e['draft_prose'].encode())==planned['prose_sha256']
            rows = [r for r in p['proposed_rows'] if r.get('wording_id')==e['wording_id']]
            assert ''.join(r['text'] for r in rows)==e['draft_prose']
            assert e['original_row_ids']==planned['original_row_ids']
            biography_units.append(dict(wording_id=e['wording_id'],profile=profile['actor'],draft_path=profile['draft_path'],
                draft_sha256=profile['draft_sha256'],review_path=profile['independent_review'],review_sha256=profile['review_sha256'],
                draft_prose=e['draft_prose'],source_row_ids=e['original_row_ids'],required_font_families=['FONT_SIMPLE'],
                rendered_glyph_repertoire=rep(e['draft_prose']),conditional_consumer_plan=PLAN,
                source_control_tokens_not_glyph_demand=True,layout_or_reflow_adopted=False,
                human_approved=False,selected_for_build=False,runtime_verified=False))
        rebuilt = rep(''.join(e['draft_prose'] for e in draft['entries']))
        assert rebuilt == p['repertoire']
        biography_profiles.append(copy.deepcopy(profile) | dict(demand=rebuilt))
    assert len(biography_units)==119
    bio_demand = set(''.join(e['draft_prose'] for e in biography_units))
    assert rep(bio_demand)==plan['demand_union']
    simple_prior = demand(old['entries'],'FONT_SIMPLE')
    simple_new = demand(entries[372:],'FONT_SIMPLE')
    simple_primary = simple_prior|simple_new
    simple_all = simple_primary|bio_demand
    bio_raw=read(BIO)
    bio_supply=font_codes(bio_raw)
    assert not bio_demand-bio_supply
    original_simple=read('extracted/jam/global_en/fe_font_simple.abc')
    bio_used=struct.unpack_from('<I',bio_raw,24)[0]-struct.unpack_from('<I',original_simple,24)[0]
    assert bio_used==528
    a,z = simple_prior-bio_supply,simple_new-bio_supply
    overlap=a&z
    combined_missing=simple_all-bio_supply
    assert len(a)==25 and len(z)==117 and len(overlap)==17 and len(combined_missing)==125
    assert combined_missing == a|z
    expanded_supply=font_codes(read(per_font['FONT_SIMPLE']['unchanged_candidate002']['path']))
    expanded_missing=simple_all-expanded_supply
    assert len(expanded_missing)==392 and expanded_missing==set(plan['missing_union']['characters'])|combined_missing
    simple_combined=dict(scope='188 proven primary SIMPLE records plus119 separate biography units across9 profiles',
        primary_record_count=188,biography_profile_count=9,biography_logical_units=119,
        old134_primary_demand=rep(simple_prior),new54_primary_demand=rep(simple_new),
        primary188_demand=rep(simple_primary),biography_demand=rep(bio_demand),deduplicated_union=rep(simple_all),
        primary_biography_overlap=rep(simple_primary&bio_demand),
        unchanged_expanded002=dict(path=per_font['FONT_SIMPLE']['unchanged_candidate002']['path'],
            missing=rep(expanded_missing),retained_used_append_cells=261,additional_cells=len(expanded_missing),
            used_after_addition=261+len(expanded_missing),capacity=675,free_after_addition=675-261-len(expanded_missing)),
        standalone_biography001=dict(path=BIO,sha256=hashes[BIO],integrated=False,approved=False,
            old134_missing=rep(a),new54_missing=rep(z),missing_overlap=rep(overlap),
            biography_missing=rep(bio_demand-bio_supply),combined_missing=rep(combined_missing),
            dedup_equation=f'{len(a)} + {len(z)} - {len(overlap)} = {len(combined_missing)}',
            retained_used_append_cells=bio_used,current_free_cells=675-bio_used,
            additional_cells=len(combined_missing),used_after_addition=bio_used+len(combined_missing),
            capacity=675,free_after_addition=675-bio_used-len(combined_missing),
            current_records=struct.unpack_from('<I',bio_raw,24)[0],
            records_after_addition=struct.unpack_from('<I',bio_raw,24)[0]+len(combined_missing)),
        retained_supply_not_pruned=True,geometric_only=True,all_glyphs_currently_supplied=False,
        proposed_new_glyphs_built=False,layout_or_runtime_pass=False)

    # Existing ORNATE003 is measured as a separate static candidate. Its family
    #demand remains the exact219 primary rows; new54 and biographies are SIMPLE.
    assert ornman['audit_sha256']==hashes[OLD] and ornverify['audit_sha256']==hashes[OLD]
    assert ornverify['status']=='PASS_STATIC_ONLY'
    assert ornman['profile']['atlas']==[512,2048] and ornman['profile']['capacity']==756
    assert ornman['profile']['used_cells']==287 and ornman['profile']['free_cells']==469
    for name,h in ornman['payload_hashes'].items():
        read('work/ornate_expanded_candidate_003/assets/'+name,h)
    ornate_raw=read(ORNATE)
    ornate_supply=font_codes(ornate_raw)
    ornate_demand=demand(entries,'FONT_ORNATE')
    assert ornate_demand==demand(old['entries'],'FONT_ORNATE')
    assert not ornate_demand-ornate_supply
    ornate_comparison=dict(path=ORNATE,sha256=hashes[ORNATE],primary_record_count=219,
        demand=rep(ornate_demand),missing=rep(ornate_demand-ornate_supply),profile=ornman['profile'],
        manifest=ORNMAN,manifest_sha256=hashes[ORNMAN],independent_verification=ORNVERIFY,
        independent_verification_sha256=hashes[ORNVERIFY],font_already_exists=True,built_by_this_audit=False,
        integrated=False,approved=False,runtime_verified=False,full426_font_coverage_claim=False,
        byte_costs=ornman['byte_costs'],largest_observed_original_dimension=1024,
        gpu_dimension_acceptance=None,runtime_peak_memory_budget=None,
        original_endpoint_preservation='SourceV/4; exact static endpoint/filter-support checks are in the pinned candidate verification.',
        limits=ornman['limits'])
    prior_unresolved=copy.deepcopy(old['unresolved'])
    unknown_membership={}
    for label,supply in [('standalone_biography_SIMPLE',bio_supply),('standalone_ORNATE003',ornate_supply)]:
        unknown_membership[label]=dict(raw_absent=rep(set(prior_unresolved['raw_repertoire']['characters'])-supply),
            hypothetical_prose_absent=rep(set(prior_unresolved['hypothetical_command_excluded_prose_repertoire']['characters'])-supply),
            font_assigned=False,control_state_resolved=False,allocated_in_capacity=False)
    result=dict(schema_version=1,audit_id='ui_font_requirements_011',unique_draft_count=426,
        known_consumer_draft_count=413,unresolved_consumer_draft_count=13,
        biography_profile_count=9,biography_logical_unit_count=119,biographies_outside_primary_denominator=True,
        excluded_new_ordinary_NC_instruction37=True,excluded_combo_alternative=True,
        human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,
        catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_bindings=cat['records'],
        previous_audit=OLD,previous_audit_sha256=hashes[OLD],
        new_consumer_report=CONSUMER,new_consumer_sha256=hashes[CONSUMER],
        supersession=copy.deepcopy(old['supersession']),miniseries_supersession=copy.deepcopy(old['miniseries_supersession']),
        new_instruction_supersession=copy.deepcopy(cat['explicit_instruction_draft_supersessions']),
        entries=entries,per_font_requirements=per_font,
        primary_rendered_union=rep(''.join(e['rendered_glyph_repertoire']['characters'] for e in known)),
        primary_raw_union=rep(''.join(e['draft_text'] for e in entries)),
        primary_missing_union_candidate002=rep(''.join(e['missing_from_candidate002']['characters'] for e in per_font.values())),
        biography_catalog=BIOCAT,biography_catalog_sha256=hashes[BIOCAT],biography_plan=PLAN,biography_plan_sha256=hashes[PLAN],
        biography_profiles=biography_profiles,biography_units=biography_units,
        combined_SIMPLE=simple_combined,standalone_ORNATE003=ornate_comparison,
        unresolved=prior_unresolved,unresolved_entries=copy.deepcopy(unresolved),
        unresolved_membership_only=unknown_membership,
        limits=[
            '426 is the exact current primary catalog, not a product selection. There are413 proven conditional consumer records and13 unresolved, plus separate9 biographies/119 logical units. Newly authored37 ordinary/NC instructions and combo alternative remain outside this scope.',
            'All372 audit010 entries are retained verbatim, including names002 and miniseries002 supersession, token meanings, conditions and unknown later writers. New54 consumers are joined through instruction001. Source action tokens create icons and are not literal font demand.',
            'Current SIMPLE supplies remain incomplete. Deduplicated combined shortage125 is the union of old25 and new117 with17 overlap, and zero biography shortage. Do not add deficits without taking this intersection.',
            '653/675 occupied append cells and22 remaining is a static geometric projection after retaining all528 existing biography candidate cells and adding125 missing glyphs. No pruning, glyph build, UV layout, raster fit, atlas edit, integration, actual text fit or runtime approval is established.',
            'Biography demand is recomputed from current119 exact prose units and joined reversibly to plan005 rows/styles. Control declarations are not counted as prose glyphs. The layout plan remains a proposal; SCROLLY constraints are not transferred to INSTRUCTION.',
            'Existing ORNATE003 covers this unchanged219-record ORNATE demand statically, with287/756 cells used and469 free. Its512x2048 GPU acceptance, deep lower-half rendering and actual peak allocation remain unverified; original textures topped out at1024.',
            'Unresolved13 retain unknown family/control state and are not allocated to any appendix. Membership comparisons are not evidence of the consuming font. No release/full-game or new37 coverage claim.',
            'No UI, emulator, input, window or process-state manipulation. No fonts, prose, sources, INF, JAM, ISO or prior reports changed. Only new audit011 generator/tests/reports are created.',
        ],source_hashes=dict(sorted(hashes.items())),source_disc_slices=copy.deepcopy(old['source_disc_slices']),
        preservation=dict(prior372_entries_unchanged=True,unresolved13_unchanged=True,all_input_files_rehashed=True,
            full_iso_rehash=False,new_fonts_built=False,prior_reports_replaced=False))
    recheck(result)
    return result


def recheck(result):
    for p,h in result['source_hashes'].items():
        assert sha((ROOT/p).read_bytes())==h,p
    for region in result['source_disc_slices']:
        with (ROOT/region['path']).open('rb') as f:
            f.seek(region['offset'])
            raw=f.read(region['size_bytes'])
        assert sha(raw)==region['sha256']


def encoded(r):
    c=r['combined_SIMPLE'];s=c['standalone_biography001'];o=r['standalone_ORNATE003']
    lines=['# Font requirements011: current426 plus separate biographies','',
        'Exact current primary catalog010:426 candidates,413 proven conditional family records,13 unresolved. Separate biographies:9 profiles/119 logical units. No approval, product selection, font build or runtime verification.','',
        '## Key result','',
        f"Combined SIMPLE demand is{c['deduplicated_union']['count']} codepoints/{c['deduplicated_union']['hangul_count']} Hangul across188 primary records and119 biography units. The standalone biography candidate misses **125** unique characters: **25 + 117 − 17 = 125**, with no biography-only deficit. Retaining528 existing appendix cells and adding125 would occupy **653/675**, leaving **22**. This is geometry, not a completed font or layout pass.",'',
        '## Current primary family demand','']
    for family,p in r['per_font_requirements'].items():
        d=p['demand'];m=p['missing_from_candidate002'];a=p['capacity']
        lines += [f"- {family}: {p['primary_record_count']} records; {d['count']} codepoints/{d['hangul_count']} Hangul; unchanged candidate002 missing{m['count']}."]
        if a['append_capacity'] is not None:
            lines += [f"  Candidate002 appendix{a['retained_used_append_cells']}/{a['append_capacity']}; after this primary-only shortage, free{a['free_after_missing_addition']}, shortfall{a['geometric_shortfall']}."]
    lines += ['', '## Deduplicated SIMPLE union','',
        f"- Old134 SIMPLE demand:{c['old134_primary_demand']['count']} codepoints; new54 instruction/lock demand:{c['new54_primary_demand']['count']}; deduplicated188 primary demand:{c['primary188_demand']['count']}.",
        f"- Biography demand:{c['biography_demand']['count']}; overlap with primary:{c['primary_biography_overlap']['count']}; combined:{c['deduplicated_union']['count']}.",
        '- Missing from old134 against biography candidate: '+s['old134_missing']['characters'],
        '- Missing from new54 against biography candidate: '+s['new54_missing']['characters'],
        '- Shared17 deficits: '+s['missing_overlap']['characters'],
        '- Combined125 missing characters: '+s['combined_missing']['characters'],
        '- The same combined demand against unchanged SIMPLE002 needs392 additions to261 retained cells, also653/675. Exact current supplies are incomplete; no fallback counts as coverage.',
        '- All119 current biography prose units match their exact draft/review and plan005 rows. Superseded wording is not unioned. Biography controls and instruction action icons are not literal text-font glyphs.','',
        '## Existing ORNATE003 comparison','',
        '- Its219-record,300-codepoint ORNATE demand is unchanged from audit010. Missing0;287/756 appendix cells used,469 free. All candidate payload hashes and its independent verification report are pinned and rechecked.',
        '- This is a separate existing512×2048 static candidate, not integrated or runtime-approved. SourceV/4 endpoint preservation remains static evidence. Original textures did not exceed1024; GPU acceptance, deep lower-half visibility and actual peak memory are still unknown.','',
        '## Unknown and excluded scope','',
        '- All13 unresolved records remain verbatim, without a family or interpreted difficulty-prefix assignment. Membership-only comparisons do not allocate them to a font.',
        '- Newly authored37 ordinary/NC instructions, the combo alternative and any future prose are excluded. The22 remaining SIMPLE cells are not a promise that these future inputs fit.',
        '- Instruction001 retains literal newline/action tokens, initial/pause style differences, no-copy pointer ownership, explicit row geometry and missing-glyph layout blockers. Its18-unit hypothetical layout scenario is not used to fabricate this actual glyph supply comparison.','',
        '## Reproduce','',
        '`python -B workspace/scripts/analyze_ui_font_requirements_011.py --check`','',
        '`python -B tests/test_ui_font_requirements_011.py`','',
        f"The generator recomputes audit010 and instruction001, joins426 exact catalog rows and119 biography units, then checks{len(r['source_hashes'])} input files plus the prior bounded objects.txt disc slice. No fullISO rehash is claimed. Default/check do not write; --write refuses existing output.",'',
        '## Limits','']
    lines += ['- '+v for v in r['limits']]
    return (json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode(), ('\n'.join(lines)+'\n').encode()


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    g=parser.add_mutually_exclusive_group()
    g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if args.write and any((ROOT/p).exists() for p in [OUT,DOC]):
        raise FileExistsError('Existing reports are immutable')
    r=build();raws=encoded(r)
    if args.write:
        for p,raw in zip([OUT,DOC],raws):
            with (ROOT/p).open('xb') as f:f.write(raw)
    if args.check or args.write:
        for p,raw in zip([OUT,DOC],raws):assert (ROOT/p).read_bytes()==raw
    recheck(r)
    print(json.dumps(dict(records=426,known=413,unresolved=13,biography_units=119,
        combined_SIMPLE_glyphs=r['combined_SIMPLE']['deduplicated_union']['count'],
        combined_SIMPLE_missing=125,projected_append_used=653,capacity=675,free=22,
        ornate003_missing=0,source_hashes=len(r['source_hashes']),
        output_sha256=[sha(raw) for raw in raws]),indent=2))


if __name__=='__main__':main()
