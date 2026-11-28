"""Frozen463 current primary font demand plus119 separate biography units.

Read-only default/check. Exclusive first publication; no fonts/prose/game writes.
Preserves exact conditional routes and supersedes only the five catalog choices.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_012.py'
TEST = 'tests/test_ui_font_requirements_012.py'
OUT = 'work/analysis/ui_font_requirements_012.json'
DOC = 'docs/ui_font_requirements_012.md'
OLD = 'work/analysis/ui_font_requirements_011.json'
CAT = 'workspace/text/reports/draft_worklist_011.json'
CONSUMER = 'work/analysis/instruction_text_consumer_002.json'
HELPER = 'workspace/scripts/draft_checkpoint_003.py'
SIMPLE = 'work/simple_unified_candidate_002/assets/fe_font_simple.abc'
SIMPLEMAN = 'work/simple_unified_candidate_002/assets/manifest.json'
ORNATE = 'work/ornate_expanded_candidate_003/assets/fe_font_ornate.abc'
ORNMAN = 'work/ornate_expanded_candidate_003/assets/manifest.json'
PINS = {
    OLD:'26592c5066e6a3dfc1860c24d1762bdec52852cee2e743e3b761a04a58eb34cf',
    CAT:'e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85',
    CONSUMER:'2cd37f841f7199b9df85dcf823d7c109ffa49b460e24b43a8f770fb214328a4c',
    HELPER:'06e68686d4f3e8a8b212aadc351442f9ddafd79da53b09b9053888b5a5abdaa2',
    'workspace/scripts/analyze_ui_font_requirements_011.py':'c08f8fd0b079e4b2a72011c6d84db20a1f6080a6067cfc8f4117bd3eadecaa60',
    'workspace/scripts/analyze_instruction_text_consumer_002.py':'75ae9d4b0851b43378fdb25c388e602db3d8adfa813b5547e8ea26b3f9af65b0',
    SIMPLE:'3f80b9bafdf44452df667bb342f89a6c54f62542aa83451c169f5aec3333e105',
    SIMPLEMAN:'5ef4ea8a50081d346d6587c8a90768eb70442e8fab5fc1d1519fe3d6e60b8fcd',
    ORNATE:'49a99afaf4250de03315055a8f0f25b365284d10c824a3fe33b5dbadbc0b5e82',
    ORNMAN:'26755845fd093fbfb5d959c23a7becf74e7a9f2f798d238c726b6e878a627c14',
}


def module(name,path):
    spec = importlib.util.spec_from_file_location(name,ROOT/path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PREV = module('font_audit011','workspace/scripts/analyze_ui_font_requirements_011.py')
INST = module('instruction002','workspace/scripts/analyze_instruction_text_consumer_002.py')
BASE = PREV.INST
rep = BASE.repertoire


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def demand(entries,family):
    return set(''.join(e['rendered_glyph_repertoire']['characters'] for e in entries if family in e['required_font_families']))


def build():
    hashes = {}
    def read(p,expected=None):
        raw = (ROOT/p).read_bytes()
        h = sha(raw)
        assert expected is None or h == expected,(p,h,expected)
        assert p not in hashes or hashes[p] == h
        hashes[p] = h
        return raw
    def load(p,expected=None):
        return json.loads(read(p,expected))
    for p,h in PINS.items():
        read(p,h)
    read(SCRIPT);read(TEST)
    old,cat,consumer,simpleman,ornman = map(load,[OLD,CAT,CONSUMER,SIMPLEMAN,ORNMAN])
    rebuilt = PREV.build()
    assert PREV.encoded(rebuilt)[0] == read(OLD)
    assert INST.encoded(INST.build())[0] == read(CONSUMER)
    for report in [old,consumer]:
        for p,h in report['source_hashes'].items():
            read(p,h)
    from draft_checkpoint import Inputs
    from draft_checkpoint_003 import load_current_003
    inputs = Inputs(ROOT)
    source = load('workspace/text/source/global_en_strings.json',cat['source_baseline_sha256'])
    current = load_current_003(inputs,cat,{},source['records'],cat['source_baseline_sha256'])
    for p,h in inputs.hashes.items():
        read(p,h)
    assert len(current) == cat['authored_unique_primary_records'] == cat['independent_reviewed_primary_records'] == 463
    assert cat['human_approved_records'] == 0
    assert list(current) == [r['id'] for r in cat['records']]
    for id,r in current.items():
        stored = next(x for x in cat['records'] if x['id']==id)
        assert r == stored, ('Helper reproduction differs',id)
    assert cat['previous_catalog_sha256'] == old['catalog_sha256']
    inf = read(source['source_path'],source['source_sha256'])
    by_source = {e['id']:e for e in source['records']}
    for id,r in current.items():
        s = by_source[id]
        raw = inf[s['line_offset']:s['line_offset']+s['line_size']]
        assert raw.hex() == s['raw_line_hex'] and sha(raw) == r['source_line_sha256']
        assert r['draft_text_utf8_sha256'] == sha(r['draft_text'].encode())
        if 'context_path' in r:
            expected = r.get('context_sha256',hashes.get(r['context_path'],cat['inputs'].get(r['context_path'])))
            assert expected, ('Unbound context',r['context_path'])
            read(r['context_path'],expected)

    old_by = {e['id']:e for e in old['entries']}
    c_by = {e['id']:e for e in consumer['entries']}
    replacements = {e['id']:e for e in cat['explicit_current_wording_supersessions']}
    assert len(replacements) == 5
    assert set(current)-set(old_by) == set(c_by) and len(c_by) == 37
    assert {id for id,e in old_by.items() if e['draft_text'] != current[id]['draft_text']} == set(replacements)
    entries,revisions = [],[]
    for id,r in current.items():
        if id in old_by:
            e = copy.deepcopy(old_by[id])
            if id in replacements:
                change = replacements[id]
                assert change['prior_text'] == e['draft_text'] and change['current_text'] == r['draft_text']
                assert change['prior_wording_id'] == e['wording_id'] and change['current_wording_id'] == r['wording_id']
                assert change['source_record'] == by_source[id]
                before = copy.deepcopy(e)
                text = r['draft_text']
                if id == 'global_en:IDS_NC_TRAIN_2_TITLE':
                    assert text.startswith('<0.9>') and e['draft_text'].startswith('<0.9>')
                    assert e['initial_control_disable_flag'] == 0
                    assert text.count('\\n') == e['draft_text'].count('\\n') == 2
                    rendered = text[5:].replace('\\n','')
                else:
                    assert not re.search(r'[\\<>{}]',text), ('New syntax needs fresh evidence',id)
                    rendered = text
                e.update(wording_id=r['wording_id'],draft_path=r['draft_path'],draft_sha256=r['draft_sha256'],
                    draft_text=text,text_sha256=sha(text.encode()),raw_repertoire=rep(text),
                    rendered_glyph_repertoire=rep(rendered),independent_review_report=r['independent_review_report'],
                    independent_review_sha256=r['independent_review_sha256'],
                    current_catalog_selected_for_development_build=r['selected_for_development_build'],
                    same_ID_current_wording_supersession=copy.deepcopy(change))
                assert e['references'] == before['references'] and e['required_font_families'] == before['required_font_families']
                assert e['controls'] == before['controls']
                revisions.append(dict(id=id,prior_wording_id=before['wording_id'],current_wording_id=e['wording_id'],
                    source_line_sha256=r['source_line_sha256'],required_font_families=e['required_font_families'],
                    prior_text=before['draft_text'],current_text=text,prior_rendered=before['rendered_glyph_repertoire'],
                    current_rendered=e['rendered_glyph_repertoire'],
                    added_glyphs=rep(set(rendered)-set(before['rendered_glyph_repertoire']['characters'])),
                    removed_glyphs=rep(set(before['rendered_glyph_repertoire']['characters'])-set(rendered)),
                    consumer_route_preserved=True,control_meaning_preserved=True))
            else:
                assert (e['wording_id'],e['draft_path'],e['draft_sha256'],e['draft_text']) == (
                    r['wording_id'],r['draft_path'],r['draft_sha256'],r['draft_text'])
        else:
            c = c_by[id]
            assert (c['draft_text'],c['draft_sha256'],c['context_sha256'],c['independent_review_sha256']) == (
                r['draft_text'],r['draft_sha256'],r['context_sha256'],r['independent_review_sha256'])
            assert c['source_record']['raw_line_hex'] == by_source[id]['raw_line_hex']
            text = r['draft_text']
            tokens = BASE.tokenize(text)
            rendered = re.sub(r'\\[nhfarsjtgbx]','',text)
            assert tokens == c['draft_tokens']
            e = dict(id=id,wording_id=r['wording_id'],draft_path=r['draft_path'],draft_sha256=r['draft_sha256'],
                draft_text=text,text_sha256=sha(text.encode()),source_line_sha256=r['source_line_sha256'],
                source_record=copy.deepcopy(c['source_record']),required_font_families=['FONT_SIMPLE'],
                font_demand_scope='exact_conditional_instruction_consumer002',
                references=[dict(consumer_report=CONSUMER,consumer_sha256=hashes[CONSUMER],
                    source_pointer_joins=copy.deepcopy(c['exact_pointer_consumers']),font='FONT_SIMPLE',
                    slot=3,initial_style=23,pause_style=26,conditional=True,later_writers_exhausted=False,
                    prerequisite='Default instruction type4, mode0/3 ordinary or mode1 NC, matching numeric table coordinates and successful resource lookup. Composition and mode3 closing bypass are in consumer002.')],
                controls=tokens,initial_control_disable_flag=0,later_writers_exhausted=False,
                rendered_glyph_repertoire=rep(rendered),raw_repertoire=rep(text),
                action_icons_excluded_from_ordinary_font_demand=True,
                independent_review_report=r['independent_review_report'],independent_review_sha256=r['independent_review_sha256'],
                human_approved=False,runtime_verified=False,selected_for_iso_by_this_audit=False)
        entries.append(e)
    unchanged = [e for e in entries if e['id'] in old_by and e['id'] not in replacements]
    assert len(unchanged) == 421 and all(e==old_by[e['id']] for e in unchanged)
    unresolved = [e for e in entries if not e['required_font_families']]
    assert unresolved == old['unresolved_entries'] == consumer['unresolved_prior13'] and len(unresolved)==13
    known = [e for e in entries if e['required_font_families']]
    assert len(known)==450

    # Current candidate payloads remain immutable; all metadata and supply are
    # read from those exact bytes, never projected fallback glyphs.
    for manifest,directory in [(simpleman,'work/simple_unified_candidate_002/assets/'),
                               (ornman,'work/ornate_expanded_candidate_003/assets/')]:
        for name,h in manifest['payload_hashes'].items():
            read(directory+name,h)
    assert simpleman['audit_sha256'] == hashes[OLD]
    assert simpleman['profile']['capacity']==675 and simpleman['profile']['used_append_cells']==653
    assert ornman['profile']['capacity']==756 and ornman['profile']['used_cells']==287
    supplies = dict(FONT_SIMPLE=PREV.font_codes(read(SIMPLE)),FONT_ORNATE=PREV.font_codes(read(ORNATE)))
    candidate_paths = dict(FONT_SIMPLE=SIMPLE,FONT_ORNATE=ORNATE)
    per_font = {}
    for family,p in old['per_font_requirements'].items():
        chars = demand(entries,family)
        selected = [e for e in entries if family in e['required_font_families']]
        old_asset = p['unchanged_candidate002']
        expanded_supply = PREV.font_codes(read(old_asset['path'],old_asset['sha256']))
        if family not in supplies:
            supplies[family]=expanded_supply
            candidate_paths[family]=old_asset['path']
        supply = supplies[family]
        missing = chars-supply
        path = candidate_paths[family]
        original_count = struct.unpack_from('<I',read('extracted/jam/global_en/'+Path(path).name),24)[0]
        record_count = struct.unpack_from('<I',read(path),24)[0]
        used = record_count-original_count
        cap = (675 if family=='FONT_SIMPLE' else 756 if family=='FONT_ORNATE' else p['capacity']['append_capacity'])
        per_font[family]=dict(primary_record_count=len(selected),wording_ids=[e['wording_id'] for e in selected],
            demand=rep(chars),current_candidate=dict(path=path,sha256=hashes[path],explicit_supply=rep(supply),
                records=record_count,integrated=False,runtime_verified=False),missing=rep(missing),
            added_since_current426=rep(chars-set(p['demand']['characters'])),
            removed_since_current426=rep(set(p['demand']['characters'])-chars),
            unchanged_expanded002=dict(path=old_asset['path'],sha256=old_asset['sha256'],missing=rep(chars-expanded_supply)),
            capacity=dict(append_capacity=cap,retained_used_append_cells=used,
                current_free_cells=None if cap is None else cap-used,
                additions_needed=len(missing),used_after_all_missing_added=None if cap is None else used+len(missing),
                free_after_all_missing_added=None if cap is None else cap-used-len(missing),
                geometric_shortfall=None if cap is None else max(0,used+len(missing)-cap),
                runtime_capacity_verified=False,fonts_changed=False))
    assert {k:p['primary_record_count'] for k,p in per_font.items()} == dict(FONT_ORNATE=219,FONT_SIMPLE=225,FONT_SYSTEM=6,FONT_NUMBER=0)

    biography_units = copy.deepcopy(old['biography_units'])
    assert len(biography_units)==119 and len(old['biography_profiles'])==9
    bio = set(''.join(e['draft_prose'] for e in biography_units))
    assert rep(bio)==old['combined_SIMPLE']['biography_demand']
    simple_primary = demand(entries,'FONT_SIMPLE')
    simple_all = simple_primary|bio
    simple_supply = supplies['FONT_SIMPLE']
    simple_missing = simple_all-simple_supply
    new37 = demand([e for e in entries if e['id'] in c_by],'FONT_SIMPLE')
    revised = demand([e for e in entries if e['id'] in replacements],'FONT_SIMPLE')
    retained = demand([e for e in entries if e['id'] in old_by and e['id'] not in replacements],'FONT_SIMPLE')
    nm,rm,bm,om = new37-simple_supply,revised-simple_supply,bio-simple_supply,retained-simple_supply
    assert simple_missing == nm|rm|bm|om
    assert len(simple_all)==717 and len(simple_missing)==33
    assert len(nm)==32 and len(rm)==1 and not (nm&rm) and not bm and not om
    assert len(simple_primary)==616 and len(new37)==348
    combined = dict(scope='225 proven/conditional primary SIMPLE records plus119 separate biography units across9 profiles',
        primary_record_count=225,biography_profile_count=9,biography_logical_units=119,
        primary_demand=rep(simple_primary),new37_demand=rep(new37),revised_simple_records_demand=rep(revised),
        retained_unrevised_primary_demand=rep(retained),biography_demand=rep(bio),
        deduplicated_union=rep(simple_all),primary_biography_overlap=rep(simple_primary&bio),
        added_since_audit011_union=rep(simple_all-set(old['combined_SIMPLE']['deduplicated_union']['characters'])),
        removed_since_audit011_union=rep(set(old['combined_SIMPLE']['deduplicated_union']['characters'])-simple_all),
        actual_unified_SIMPLE002=dict(path=SIMPLE,sha256=hashes[SIMPLE],manifest=SIMPLEMAN,manifest_sha256=hashes[SIMPLEMAN],
            new37_missing=rep(nm),same_ID_revisions_missing=rep(rm),missing_overlap=rep(nm&rm),
            retained_unrevised_primary_missing=rep(om),biography_missing=rep(bm),combined_missing=rep(simple_missing),
            dedup_equation=f'{len(nm)} + {len(rm)} - {len(nm&rm)} = {len(simple_missing)}',
            retained_used_append_cells=653,capacity=675,current_free_cells=22,
            additions_needed=33,used_after_all_missing_added=686,free_after_all_missing_added=-11,
            geometric_shortfall=11,current_records=878,records_if_all_added=911,
            all_demand_supplied=False,partial_supply_accepted=False,fonts_changed=False),
        retained_supply_not_pruned=True,layout_or_runtime_pass=False,
        limit='11 is the static append-cell shortfall while retaining every current record. No repack, pruning, dimensions change or partial font build is chosen.')
    ornate = per_font['FONT_ORNATE']
    assert ornate['missing']['characters']=='롱'
    assert ornate['demand']['count']==300 and ornate['capacity']['retained_used_append_cells']==287
    ornate_extra=dict(manifest=ORNMAN,manifest_sha256=hashes[ORNMAN],profile=copy.deepcopy(ornman['profile']),
        prior_candidate_verification=copy.deepcopy(old['standalone_ORNATE003']),
        current_missing=ornate['missing'],required_additional_cells=1,used_after_all_missing_added=288,free_after_all_missing_added=468,
        dimensions=[512,2048],largest_observed_original_dimension=1024,sourceV_preservation='SourceV/4',
        gpu_dimension_acceptance=None,runtime_peak_memory_budget=None,integrated=False,runtime_verified=False,
        limit='Earlier candidate verification covers its old scope only. Current 조롱 revisions require 롱; no glyph was appended here.')

    # Actual available metrics, never a hypothetical18 advance for a missing
    # glyph. Exact row widths remain null whenever any ordinary glyph is absent.
    fh,glyphs = BASE.abc_metrics(read(SIMPLE))
    icon_advances = {a['token'][1]:sorted({v['measured_advance_at_SIMPLE_height23'] for v in a['alternatives']})
                     for a in consumer['tokens']['action_icon_evidence']['actions']}
    metric_entries = []
    for e in consumer['entries']:
        model = BASE.measure(e['draft_text'],glyphs,icon_advances,scale=1,spacing=1.2,height=fh[1])
        chars = set(re.sub(r'\\[nhfarsjtgbx]','',e['draft_text']))
        assert model['all_glyph_metrics_supplied'] == (not chars-simple_supply)
        metric_entries.append(dict(id=e['id'],wording_id=current[e['id']]['wording_id'],
            actual_candidate_metric_model=model,missing=rep(chars-simple_supply),
            geometry_source=CONSUMER,whole_screen_fit_pass=False))
    unknown = copy.deepcopy(old['unresolved'])
    unknown_membership = {}
    for family in ['FONT_SIMPLE','FONT_ORNATE']:
        unknown_membership[family] = dict(
            raw_absent=rep(set(unknown['raw_repertoire']['characters'])-supplies[family]),
            hypothetical_prose_absent=rep(set(unknown['hypothetical_command_excluded_prose_repertoire']['characters'])-supplies[family]),
            font_assigned=False,control_state_resolved=False,allocated_in_capacity=False)
    result = dict(schema_version=1,audit_id='ui_font_requirements_012',unique_draft_count=463,
        known_consumer_draft_count=450,unresolved_consumer_draft_count=13,
        biography_profile_count=9,biography_logical_unit_count=119,biographies_outside_primary_denominator=True,
        human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,
        catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_bindings=cat['records'],
        previous_audit=OLD,previous_audit_sha256=hashes[OLD],new_consumer_report=CONSUMER,new_consumer_sha256=hashes[CONSUMER],
        catalog_helper=HELPER,catalog_helper_sha256=hashes[HELPER],helper_rebuilt_all463_exactly=True,
        current_selection_accounting=copy.deepcopy(cat['selection_accounting']),
        supersession=copy.deepcopy(old['supersession']),miniseries_supersession=copy.deepcopy(old['miniseries_supersession']),
        instruction_supersession=copy.deepcopy(old['new_instruction_supersession']),current_five_supersessions=revisions,
        entries=entries,per_font_requirements=per_font,
        primary_rendered_union=rep(''.join(e['rendered_glyph_repertoire']['characters'] for e in known)),
        primary_raw_union=rep(''.join(e['draft_text'] for e in entries)),
        biography_catalog=old['biography_catalog'],biography_catalog_sha256=old['biography_catalog_sha256'],
        biography_plan=old['biography_plan'],biography_plan_sha256=old['biography_plan_sha256'],
        biography_profiles=copy.deepcopy(old['biography_profiles']),biography_units=biography_units,
        combined_SIMPLE=combined,standalone_ORNATE003=ornate_extra,
        new37_actual_metric_models=metric_entries,
        metric_summary=dict(new37_records=37,complete_individual_metric_records=sum(x['actual_candidate_metric_model']['all_glyph_metrics_supplied'] for x in metric_entries),
            incomplete_individual_metric_records=sum(not x['actual_candidate_metric_model']['all_glyph_metrics_supplied'] for x in metric_entries),
            hypothetical_missing_glyph_substitution=False,whole_composition_fit_verified=False),
        unresolved=unknown,unresolved_entries=copy.deepcopy(unresolved),unresolved_membership_only=unknown_membership,
        limits=[
            '463 is the current draft catalog, not an approved product or integrated font scope.450 records have static/conditional font evidence;13 remain unresolved. Separate biographies remain119 units across9 profiles.',
            '421 prior records are byte-for-byte identical as audit entries. Five same-ID current texts replace prior wording using unchanged source keys, routes and control meaning. Superseded strings are not unioned. Historical ISO flags inside inherited entries are lineage; current catalog selection accounting is authoritative.',
            'All37 new instruction records join consumer002 through43 pointer rows; six shared closing IDs count once in demand. Physical control words are ordinary prose; escaped action tokens are icons and do not consume these text-font glyphs.',
            'Current combined SIMPLE misses33 actual codepoints: new37 missing32 plus promoted same-ID revision missing1, with zero overlap. Retaining653 cells requires686/675,11 too many. Do not silently omit missing glyphs, repack, prune, shorten prose or claim partial coverage.',
            'ORNATE003 misses 롱 from the current 조롱 revisions. One cell fits its provisional atlas geometry, but the existing candidate does not already contain it and no build occurred.',
            'Biography prose and119 row joins are recomputed through audit011. Biography reflow remains unadopted; its SCROLLY constraints are not transferred to instruction blocks.',
            'Actual metric rows with missing glyphs have null widths; no18-unit hypothetical substitution is used. Complete individual rows do not prove combined-block, screen, neighbor, controller, blending, Wonk or runtime fit.',
            'ORNATE512x2048 sourceV/4 static evidence remains provisional: original textures topped out at1024; GPU acceptance, deep atlas visibility and runtime peak allocation remain unknown.',
            'Unresolved13 remain verbatim without font or control-state assignment. Membership-only comparisons do not allocate their characters to a font.',
            'Only new generator, tests and reports are written. No UI, emulator, process-state, font, translation, source, game resource, ISO or prior report changed.',
        ],source_hashes=dict(sorted(hashes.items())),source_disc_slices=copy.deepcopy(old['source_disc_slices']),
        preservation=dict(prior421_entries_unchanged=True,exactly_five_explicit_revisions=True,unresolved13_unchanged=True,
            all_input_files_rehashed=True,full_iso_rehash=False,new_fonts_built=False,prior_reports_replaced=False))
    recheck(result)
    return result


def recheck(r):
    for p,h in r['source_hashes'].items():
        assert sha((ROOT/p).read_bytes())==h,p
    for region in r['source_disc_slices']:
        with (ROOT/region['path']).open('rb') as f:
            f.seek(region['offset']);raw=f.read(region['size_bytes'])
        assert sha(raw)==region['sha256']


def encoded(r):
    c = r['combined_SIMPLE'];a=c['actual_unified_SIMPLE002'];o=r['standalone_ORNATE003'];m=r['metric_summary']
    lines = ['# Font requirements012: current463 plus separate biographies','',
        'Exact frozen catalog011:463 current drafts,450 proven/conditional font records and13 unresolved. Separate biography scope is9 profiles/119 logical units. No product approval, font build, integration or runtime result.','',
        '## Actual supply result','',
        f"Combined SIMPLE demand is **{c['deduplicated_union']['count']} codepoints/{c['deduplicated_union']['hangul_count']} Hangul** across225 primary records and119 biography units. Final unified SIMPLE002 misses **33**. Retaining its653 append cells would require **686/675**, an **11-cell shortfall**. Its22 free cells are not enough for the full current demand.",'',
        '- New37 instructions miss32; the promoted same-ID revisions miss1 more; overlap0. Existing unchanged primary records and biographies add no missing glyphs.',
        '- Exact missing33: '+a['combined_missing']['characters'],
        '- Revision-only missing: '+a['same_ID_revisions_missing']['characters'],
        '- Do not build a partial font, substitute fallback glyphs, prune existing supply, shorten prose, or choose another atlas size from this result. Those are separate implementation/product choices.',
        '- ORNATE003 now misses **롱** from the current 조롱 revisions. Its demand remains300 codepoints, but membership changed. One additional cell would geometrically give288/756 used and468 free; the current candidate has not been expanded.','',
        '## Exact current family demand','']
    for family,p in r['per_font_requirements'].items():
        lines.append(f"- {family}: {p['primary_record_count']} primary records, {p['demand']['count']} codepoints/{p['demand']['hangul_count']} Hangul, current candidate missing{p['missing']['count']}.")
    lines += ['', '## Supersession and deduplication','',
        'The catalog helper rebuilds all463 records from exact current drafts and reviews.421 prior entries remain unchanged;37 are appended; exactly five same-ID wordings are replaced: championship lock reference, power-up title, two training titles, and training combo length. Old wording is excluded from demand while its source consumer proof remains applicable. Names002 and earlier miniseries/instruction supersession are retained.','',
        f"SIMPLE primary demand is{c['primary_demand']['count']} codepoints; biography demand is{c['biography_demand']['count']}; overlap is{c['primary_biography_overlap']['count']}; union is{c['deduplicated_union']['count']}. New37 alone needs{c['new37_demand']['count']} unique text glyphs. Six closing IDs have two consumers but contribute once.",'',
        '## Instruction metrics and composition','',
        f"Against actual SIMPLE002 metrics, {m['complete_individual_metric_records']} of37 individual records have all required ordinary glyphs and {m['incomplete_individual_metric_records']} remain incomplete. Every row containing a missing glyph has a null actual width. No hypothetical18-unit width is assigned.",'',
        'Consumer002 supplies the initial25/25/24/23 and pause26 styles, exact conditional routes, independent combat/level selection,15-unit block gaps, decimal-only buffer distinction and per-object640×480 box. Its composition path does not perform another assembled fit check. Individual metrics are not a full-screen fit result. Mode3 closing omits combat and number; mode1 NC uses only its level text.','',
        'Escaped action tokens use source action icons and remappable controller alternatives, not text-font demand. Ordinary control words are kept as words. Current binding, dynamic icon changes, CPU/GPU filtering/blending, Wonk seed, animations and neighbor collisions remain unknown.','',
        '## Candidate and unresolved limits','',
        'All final SIMPLE002 and ORNATE003 payload hashes are checked. This audit measures their actual codepoint records; it does not repeat raster/UV support verification or extend earlier runtime claims. ORNATE remains a provisional512×2048 candidate with exact sourceV/4 preservation; original textures did not exceed1024 and actual peak memory/GPU acceptance is unknown.','',
        'All13 unresolved labels are preserved verbatim with unknown family/control state. Font-membership comparisons are diagnostic only and not allocated in either capacity. Biography plan005 remains a separate unadopted layout proposal.','',
        '## Reproduce','',
        '`python -B '+SCRIPT+' --check`','',
        '`python -B -m unittest discover -s tests -p test_ui_font_requirements_012.py`','',
        f"The generator recomputes audit011 and consumer002, verifies the frozen current catalog with load_current_003, checks{len(r['source_hashes'])} input files and bounded source-disc slices, and rehashes inputs after analysis. No full ISO hash or game execution is claimed. --write refuses either existing report.",'',
        '## Limits','']
    lines += ['- '+x for x in r['limits']]
    return (json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode(), ('\n'.join(lines)+'\n').encode()


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group()
    g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true')
    args=p.parse_args()
    if args.write and any((ROOT/p).exists() for p in [OUT,DOC]):
        raise FileExistsError('Existing reports are immutable')
    r=build();raws=encoded(r)
    if args.write:
        for p,raw in zip([OUT,DOC],raws):
            with (ROOT/p).open('xb') as f:f.write(raw)
    if args.check or args.write:
        for p,raw in zip([OUT,DOC],raws):assert (ROOT/p).read_bytes()==raw,p
    recheck(r)
    print(json.dumps(dict(records=463,known=450,unresolved=13,biography_units=119,
        SIMPLE_union=r['combined_SIMPLE']['deduplicated_union']['count'],SIMPLE_missing=33,
        required_append_cells=686,capacity=675,shortfall=11,ORNATE_missing=1,
        metric_summary=r['metric_summary'],source_hashes=len(r['source_hashes']),
        output_sha256=[sha(b) for b in raws]),indent=2))


if __name__=='__main__':main()
