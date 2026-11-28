"""Context-only view over the existing long-text baseline. No prose translation.

File I/O only. The authoritative extractor-owned JSON is never rewritten.
Run once to create version 001; use --check for a read-only verification.
"""
import copy
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
BASELINE = 'workspace/text/source/frontend_en_longtext_001.json'
BASELINE_SHA = 'd69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f'
OUTPUT = 'work/analysis/character_bio_context_001.json'
DOC = 'docs/character_bio_context_001.md'
NAMES = ('specialcasttextang.inf', 'specialcasttextspa.inf', 'specialcasttextluc.inf')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def enc(text):
    return text.encode('utf-16le', errors='surrogatepass')


def readj(path):
    return json.loads((ROOT / path).read_text('utf-8'))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def file_ref(path):
    raw = (ROOT / path).read_bytes()
    return dict(path=path, sha256=sha(raw), size=len(raw))


def load_inputs():
    baseline_raw = (ROOT / BASELINE).read_bytes()
    check(sha(baseline_raw) == BASELINE_SHA, 'Protected extraction baseline changed')
    baseline = json.loads(baseline_raw)
    containers = {c['container']: c for c in readj('work/analysis/jam_containers.json')['containers']}
    manifest = {m['member']: m for m in readj('work/analysis/extraction_manifest.json')['files']}
    verified = {}
    for lang in ('en', 'fr', 'de'):
        name = f'front_end_{lang}.group'
        raw = (ROOT / 'extracted/disc' / name).read_bytes()
        c = containers[name]
        check(sha(raw) == c['sha256'] == manifest[name]['sha256'], 'Container identity mismatch: ' + name)
        verified[lang] = (c, raw)
    return baseline, verified


def verify_member(verified, lang, name):
    container, payload = verified[lang]
    member = next(m for m in container['members'] if m['name'] == name)
    path = f'extracted/jam/front_end_{lang}/{name}'
    raw = (ROOT / path).read_bytes()
    check(len(raw) == member['size'], 'Member size mismatch: ' + path)
    check(sha(raw) == member['sha256'], 'Member hash mismatch: ' + path)
    check(raw == payload[member['offset']:member['offset'] + member['size']], 'Container/member mismatch: ' + path)
    return raw, dict(path=path, sha256=sha(raw), size=len(raw), container=container['container'],
                     container_sha256=container['sha256'], container_offset=member['offset'],
                     jam_record_offset=member['record_offset'])


def copied_asset(baseline, verified, name):
    original = next(a for a in baseline['assets'] if a['name'] == name)
    asset = copy.deepcopy(original)
    raw, ref = verify_member(verified, 'en', name)
    rebuilt = bytes.fromhex(asset['bom_hex']) + b''.join(bytes.fromhex(r['raw_hex']) for r in asset['rows'])
    check(raw == rebuilt and sha(raw) == asset['sha256'], 'Asset round-trip mismatch')
    cursor = 2
    for i, row in enumerate(asset['rows']):
        check(row['id'] == f'front_end_en/{name}@{cursor:08x}', 'Stable ID mismatch')
        check(row['order'] == i and row['offset'] == cursor, 'Row order mismatch')
        data = bytes.fromhex(row['raw_hex'])
        check(len(data) == row['size'] and data == enc(row['source_text'] + row['line_ending']), 'Row raw/text mismatch')
        check(row['line_ending'] == '\r\n', 'Unexpected row delimiter')
        check(b''.join(bytes.fromhex(s['raw_hex']) for s in row['segments']) == data, 'Segment round-trip mismatch')
        pos = cursor
        for segment in row['segments']:
            check(segment['offset'] == pos and segment['size'] == len(bytes.fromhex(segment['raw_hex'])), 'Segment bounds mismatch')
            check(enc(segment['decoded']) == bytes.fromhex(segment['raw_hex']), 'Segment text mismatch')
            pos += segment['size']
        cursor += row['size']
    check(cursor == len(raw), 'Asset extent mismatch')
    check(asset == original, 'Protected snapshot differs from baseline')
    return dict(source_file=ref, protected_asset_snapshot=asset, full_raw_hex=raw.hex())


def logical_view(asset, profile='shao', film_end=44, content_rows=32, total_rows=48):
    # Analysis-unit IDs never replace the original row IDs or consumer boundaries.
    groups = [
        ('display_name', 'heading', 7, 7, None),
        ('age_label', 'label', 9, 9, 'age_value'),
        ('age_value', 'value', 10, 10, 'age_label'),
        ('born_label', 'label', 12, 12, 'born_value'),
        ('born_value', 'value', 13, 13, 'born_label'),
        ('sign_label', 'label', 15, 15, 'sign_value'),
        ('sign_value', 'value', 16, 16, 'sign_label'),
        ('hobbies_label', 'label', 18, 18, 'hobbies_value'),
        ('hobbies_value', 'value', 19, 20, 'hobbies_label'),
        ('possession_label', 'label', 22, 22, 'possession_value'),
        ('possession_value', 'value', 23, 24, 'possession_label'),
        ('film_history_label', 'label', 26, 26, 'film_history_value'),
        ('film_history_value', 'paragraph', 27, film_end, 'film_history_label'),
    ]
    units = []
    for key, kind, first, last, partner in groups:
        rows = asset['rows'][first:last + 1]
        raw = b''.join(bytes.fromhex(r['raw_hex']) for r in rows)
        units.append(dict(
            context_unit_id=profile + '_bio_context_001/' + key, kind=kind,
            related_context_unit_id=profile + '_bio_context_001/' + partner if partner else None,
            original_row_orders=[r['order'] for r in rows], original_row_ids=[r['id'] for r in rows],
            source_offset=rows[0]['offset'], source_size=len(raw), raw_hex=raw.hex(), raw_sha256=sha(raw),
            source_with_controls_and_exact_crlf=raw.decode('utf-16le'),
            source_text_candidate_parts=[dict(original_row_id=r['id'], **copy.deepcopy(s)) for r in rows for s in r['segments'] if s['kind'] == 'text_candidate'],
            brace_candidate_parts=[dict(original_row_id=r['id'], **copy.deepcopy(s)) for r in rows for s in r['segments'] if s['kind'] == 'brace_control_candidate'],
            boundary_status='Translator-facing semantic grouping only; not an adopted renderer/reinsertion boundary',
            translation_state='untranslated', translation_eligible=False, distribution_eligible=False))
    occupied = {i for u in units for i in u['original_row_orders']}
    check(len(occupied) == content_rows, 'Unexpected content-row count')
    structural = [dict(original_row_id=r['id'], original_row_order=r['order'], raw_hex=r['raw_hex'],
                       kind='style_declaration_candidate' if r['order'] < 3 else 'blank_spacing_row')
                  for r in asset['rows'] if r['order'] not in occupied]
    check(len(occupied) + len(structural) == total_rows, 'Incomplete logical-view coverage')
    return units, structural


def excerpt(verified, lang, name, first, last):
    raw, ref = verify_member(verified, lang, name)
    check(raw.startswith(b'\xff\xfe') and len(raw) % 2 == 0, 'Unexpected text encoding')
    text = raw[2:].decode('utf-16le')
    check('\r' not in text.replace('\r\n', '') and '\n' not in text.replace('\r\n', ''), 'Unexpected line endings')
    lines = text.splitlines(keepends=True)
    selected = ''.join(lines[first:last + 1])
    offset = 2 + len(enc(''.join(lines[:first])))
    data = enc(selected)
    check(data == raw[offset:offset + len(data)], 'Evidence excerpt mismatch')
    return dict(source=ref, row_orders_zero_based=[first, last], byte_offset=offset, size=len(data),
                raw_hex=data.hex(), raw_sha256=sha(data), exact_text=selected,
                identity_kind='Evidence byte range only; not a replacement extraction ID')


def source_rows(asset, first, last=None):
    return [r['id'] for r in asset['rows'][first:(first if last is None else last) + 1]]


def build():
    baseline, verified = load_inputs()
    snapshots = [copied_asset(baseline, verified, name) for name in NAMES]
    shao = snapshots[0]['protected_asset_snapshot']
    candi = snapshots[1]['protected_asset_snapshot']
    lucy = snapshots[2]['protected_asset_snapshot']
    units, structural = logical_view(shao)
    candi_units, candi_structural = logical_view(candi, 'candi', 45, 33, 49)
    comparisons = []
    def comparison(key, ranges, conclusion):
        comparisons.append(dict(id=key, purpose=conclusion, evidence=[excerpt(verified, lang, 'specialcasttextang.inf', a, b) for lang, a, b in ranges]))
    comparison('age_is_not_numeric', [('en', 9, 10), ('fr', 9, 10), ('de', 9, 10)],
               'EN gives a life-stage joke, not a number. FR narrows it to a forties crisis; DE keeps Midlife-Crisis. Do not import an exact age from FR.')
    comparison('therapy_and_award', [('en', 18, 24), ('fr', 18, 26), ('de', 18, 24)],
               'Therapy is present in all three, with no named illness. Womanizing is supported by FR coureur de jupons / DE Frauen anbaggern. FR renames the award Prix Oeil d\'or; DE retains Wandering Eye. Neither grants permission to rename the EN award automatically.')
    comparison('film_history_roles_and_titles', [('en', 26, 44), ('fr', 28, 47), ('de', 26, 44)],
               'All three distinguish the seventh-century warrior-king and his citizen-burial command inside a film synopsis. DE retains no plot whatsoever, overturned bowls and haunted wok. FR adapts some titles and adds broken crockery/arms; its wording does not replace the EN facts.')
    semantics = [
        dict(id='shao_identity', status='established_source_context', row_ids=source_rows(shao, 7),
             finding='Shao Ting is the director/person described; Ting in this filmography refers back to Shao Ting. ANG_WU/WU/ang are internal identifiers, not display aliases.',
             context_links=['docs/character_name_evidence_001.md#director-options-and-role', 'docs/deferred_character_names_001.md#nine-character-names']),
        dict(id='name_transfer_boundary', status='official_manual_evidence_not_new_approval', row_ids=source_rows(shao, 7),
             finding='The Korean manual prints 샤오 팅 with a space on printed p.2. This package preserves that exact evidence; it does not newly approve a spelling, an unspaced variant, or standalone Ting. The manual name does not rename Wu T\'ing or any film-role name.',
             context_links=['docs/deferred_character_names_001.md#nine-character-names', 'work/analysis/deferred_character_names_001.json']),
        dict(id='narrator_and_voice', status='source_structure_established_tone_inferred', row_ids=source_rows(shao, 9, 44),
             finding='This is third-person mock-biographical profile copy with labeled attributes and filmography, not spoken dialogue by Shao Ting. No addressee, quote speaker, or honorific relationship is specified. Dry catalog-style absurdity is an interpretation of the text, not an approved Korean voice rule.'),
        dict(id='two_zodiac_systems', status='established_source_context', row_ids=source_rows(shao, 12, 16),
             finding='Born: Year of the Rat and Sign: Virgo are separate attributes. Do not replace the birth-year animal with the Western sign or derive a calendar birth year.'),
        dict(id='award_joke', status='human_wordplay_decision_pending', row_ids=source_rows(shao, 18, 24),
             finding='The award is for Best Subtitle Color Selection, not best subtitles, direction, film or translation. Wandering Eye can evoke roving romantic attention beside womanizing, but an intentional cross-reference is not proven. Therapy is unspecified; add no diagnosis or provider role.'),
        dict(id='film_one', status='facts_established_wording_pending', row_ids=source_rows(shao, 27, 30),
             title='Kung-Fu Movie: The Movie of Kung-Fu', finding='A deliberately repetitive title followed by no plot whatsoever. Preserve the absolute no-plot joke; FR scenario inconsistency is weaker than EN and must not govern.'),
        dict(id='film_two', status='facts_established_wording_pending', row_ids=source_rows(shao, 30, 36),
             title='Screaming Fist: The Legend of History', finding='The epic dramatizes the rise and fall of a seventh-century warrior-king, Wu T\'ing. His command that all his citizens be buried with him ensured his empire\'s downfall. Seventh-century dates the king, not a burial lasting seven centuries. The text does not say buried alive, name a historical dynasty, date the command to his death, or say Shao Ting played the king. Do not convert this film story into Shao Ting\'s own life.'),
        dict(id='film_three', status='facts_established_wording_pending', row_ids=source_rows(shao, 37, 40),
             title='Broken Cane Keeps Father Home', finding='An elegant dinner party ends in violence and overturned bowls. The title gives a cane/father/home proposition, but the synopsis does not explain its causal mechanics or establish a real relationship to Shao Ting. FR broken arms/crockery is an addition, not EN source detail.'),
        dict(id='film_four', status='facts_established_wording_pending', row_ids=source_rows(shao, 40, 44),
             title='Fury with Wings of Misfire and Discipline', finding='The genre is Asian western. The principal character is a chef with a haunted wok, not a ghost chef or a haunted restaurant. No real-film allusion is identified by the consulted evidence. Preserve the title as one title spanning rows, not a list of separate works.'),
        dict(id='four_film_boundary', status='established_source_context', row_ids=source_rows(shao, 27, 44),
             finding='One complete filmography paragraph names four films. Semicolons separate the first three descriptions and and introduces the fourth. Source line wrapping is not sentence/film order. Keep this context unit intact for drafting/review even if a later renderer contract permits layout changes.'),
    ]
    fes_evidence = []
    for snap in snapshots:
        for reference in snap['protected_asset_snapshot']['references']:
            raw, ref = verify_member(verified, 'en', reference['member'])
            check(sha(raw) == reference['member_sha256'], 'Baseline FES hash changed')
            token = bytes.fromhex(reference['raw_hex'])
            offset = reference['byte_offset']
            check(raw[offset:offset + len(token)] == token, 'FES textfile reference changed')
            match = re.search(rb'<SCROLLY\b.*?</SCROLLY>', raw, re.S)
            check(match is not None, 'Missing SCROLLY declaration')
            fes_evidence.append(dict(source=ref, byte_offset=match.start(), raw_hex=match[0].hex(),
                                     exact_text=match[0].decode('ascii'),
                                     limit='Static declared attributes, not confirmed consumer geometry or runtime reachability'))
    styles = [dict(original_row_id=r['id'], **copy.deepcopy(s)) for r in shao['rows'] for s in r['segments'] if s['kind'] == 'brace_control_candidate']
    next_bio = dict(
        recommended='Candi Roll', asset='specialcasttextspa.inf', display_name_evidence='캔디 롤 (manual pp.1,10); standalone 캔디 attested in p.10 quotation',
        reason='Narrative relationships and chronology are contained in its complete biography; no unresolved branch or another actor biography is needed to identify who plays whom. Fewer linked role/title puns than Lucy.',
        independent_context=True, translation_eligible=False, distribution_eligible=False,
        cautions=[
            dict(row_ids=source_rows(candi, 27, 32), finding='Candi has acted since age five. Tammy is her role in Tiny Tammy and the Magic Mushroom, not another name for Candi. The hippy garden/magic-mushroom implication can be noted, but no ingestion, intoxication or drug use is actually stated.'),
            dict(row_ids=source_rows(candi, 33, 40), finding='Sorority Slaughterhouse is the most recent feature and was never released because of production complications. Roommates become possessed by wearing a haunted T-shirt with perpetual dampness. Do not say that possession happened to the actress off screen.'),
            dict(row_ids=source_rows(candi, 41, 45), finding='She starred in exercise and self-help videos. Hissyfitness combines hissy-fit/fitness wordplay, corroborated by Anger Management and Shapely Abs. FR says she made videos and changes the title; do not promote her to director from that adaptation.'),
            dict(row_ids=source_rows(candi, 18, 24), finding='Roller-dating and schmoozing fit her social persona; little black book conventionally suggests contacts/dates but its contents are not stated. Avoid over-specifying them.')],
        compared_candidate=dict(name='Lucy Cannon', asset='specialcasttextluc.inf', independent_context=True,
            display_name_evidence='루시 캐논 (manual pp.1,7); standalone 루시 attested in p.7 quotation',
            cautions=[
                dict(row_ids=source_rows(lucy, 24), finding='Babydoll is explicitly her shotgun, not a person.'),
                dict(row_ids=source_rows(lucy, 31, 37), finding='The women\'s-prison film contains a production called Everybody Escape during the Second Act; the actor organizes/escapes within that synopsis. Do not report her as a real prisoner.'),
                dict(row_ids=source_rows(lucy, 38, 43), finding='Stacked and Stacked 2: Double-Stacked connect to the role Lieutenant Anita Stack. FR Bien roulée / Anita Lapair suggests body-related wordplay but is an adaptation, not a Korean approval. Her role name must not become Lucy\'s display name.')]),
        contextual_comparison_evidence=[
            excerpt(verified, 'fr', 'specialcasttextspa.inf', 27, 44),
            excerpt(verified, 'de', 'specialcasttextspa.inf', 27, 44),
            excerpt(verified, 'fr', 'specialcasttextluc.inf', 37, 44)],
        decision='Recommend preparing Candi after Shao; this recommendation does not authorize free-prose drafting by this worker or confer renderer eligibility.')
    context_paths = [BASELINE, 'docs/frontend_longtext_survey_001.md', 'docs/deferred_character_names_001.md',
                     'work/analysis/deferred_character_names_001.json', 'docs/character_name_evidence_001.md',
                     'docs/inf_escape_policy_001.md', 'work/analysis/jam_containers.json', 'work/analysis/extraction_manifest.json']
    result = dict(
        schema_version=1, package_id='character-bio-context-001', date='2026-11-07',
        artifact_kind='Context-only derived view; not extraction, translation, terminology approval, or product input',
        baseline=dict(path=BASELINE, sha256=BASELINE_SHA, baseline_id=baseline['baseline_id'], source_sha256=baseline['source_sha256'],
                      container=baseline['container'], container_sha256=baseline['container_sha256']),
        primary_asset='specialcasttextang.inf',
        source_copy_contract='protected_asset_snapshot equals the existing baseline asset exactly, including IDs, raw bytes, order, segments, policies and eligibility. Never merge these copied fields back over the baseline.',
        source_snapshots=snapshots, logical_units=units, structural_rows=structural,
        additional_profiles=[dict(profile_id='candi_bio_context_001', source_asset='specialcasttextspa.inf',
                                  logical_units=candi_units, structural_rows=candi_structural,
                                  denominator=dict(physical_rows=49, bytes=1948, text_bearing_rows=33,
                                                   logical_content_units=13, labels=6, values_or_paragraphs=6,
                                                   headings=1, style_declaration_rows=3, blank_rows=13,
                                                   brace_candidates=16),
                                  boundary_status='Context grouping only, separate from Shao and from physical insertion units')],
        logical_view_denominator=dict(primary_files=1, primary_physical_rows=48, primary_bytes=1988,
                                     text_bearing_rows=32, logical_content_units=13, labels=6, values_or_paragraphs=6, headings=1,
                                     style_declaration_rows=3, blank_rows=13, brace_candidates=16,
                                     unit_count_limit='Analysis grouping only; does not replace the full-game workload or consumer-boundary denominator'),
        style_candidates=styles, fes_evidence=fes_evidence, semantic_context=semantics,
        cross_language_comparisons=comparisons, next_biography=next_bio,
        unresolved_boundaries=[
            'Actual brace parser dispatch, argument widths/termination, case sensitivity, hl/f/s/r/g/b/T meaning and scope, and t state persistence are not established by the baseline.',
            'T0 is observed at the heading, T1 at labels and T2 at values. A font/scale/color/alignment interpretation remains a hypothesis; f2 is not yet a verified font identity for this consumer.',
            'Physical CRLF and blank rows are preserved verbatim. No permission to join, rewrap, remove, move or replace them follows from semantic grouping.',
            'FES declares SCROLLY userinput=1, leftmargin=80, rightmargin=135, linespacing=4 and scrollspeed=10. Do not derive pixel widths, final height, speed units or scroll behavior from these values alone. OPTION width=300/height=600 describes the bio image, not a proved text budget.',
            'The separate global strings.inf backslash/action/prefix policy is not a brace-SCROLLY policy. Do not apply it to this INF because both files use the same extension.',
            'Observed source row lengths are not consumer capacity. Korean glyph supply, encoding, wrapping, scrolling and final visible result remain untested.',
            'No human choice of film/award title adaptation, Wu T\'ing spelling, Korean narrator voice or final biographical wording is recorded here. Do not treat interpretation notes as approved translations.'
        ],
        preservation=dict(bom_hex=shao['bom_hex'], crlf_count=48, trailing_space_row_ids=[r['id'] for r in shao['rows'] if r['source_text'].endswith(' ')],
                          trailing_blank_row_ids=source_rows(shao, 45, 47), exact_source_protection=True, token_policy_assignments_made=False),
        context_links=[file_ref(path) for path in context_paths],
        pending_external_consumer_evidence=dict(
            paths=['workspace/scripts/analyze_character_bio_consumer_001.py',
                   'work/analysis/character_bio_consumer_001.json', 'docs/character_bio_consumer_001.md'],
            status='Parent reports these artifacts are being written; not consumed or independently verified by this package',
            reported_findings_not_adopted_here=['Physical rows are stored without automatic wrapping',
                '512 row slots and 80 UTF-16-unit row region, conservative 79 plus NUL', 'FONT_SIMPLE'],
            followup='Reconcile with the finalized consumer evidence before layout/reinsertion. Keep original source rows and this semantic grouping separate.'),
        status=dict(source_preservation='verified', semantic_context='organized_with_explicit_wordplay_decisions_pending',
                    translation_state='untranslated', translation_eligible=False, distribution_eligible=False,
                    new_extraction_baseline=False, source_or_translation_files_modified=False, runtime_verified=False,
                    ui_emulator_window_input_process_controls_used=False, external_uploads=False),
        verification=dict(source_to_container_slices=True, copied_assets_equal_existing_baseline=True, exact_rows_and_segments=True,
                          all_primary_rows_covered_once=True, logical_unit_raw_roundtrip=True, relevant_fr_de_bytes_verified=True,
                          fes_reference_bytes_verified=True, json_serialize_parse_roundtrip=True,
                          scope='Three English biography snapshots and selected comparison/FES evidence only; no new ISO-wide verification'))
    return result


def document(data):
    a = data['source_snapshots'][0]['protected_asset_snapshot']
    source = bytes.fromhex(data['source_snapshots'][0]['full_raw_hex'])[2:].decode('utf-16le')
    lines = [
        '# Shao Ting biography source/context package 001', '',
        '## Result and scope', '',
        'Context only. The complete Shao Ting profile is organized into 13 reading units: one name, six labels and six values (the final value is one complete filmography paragraph). All 48 physical rows, 1,988 bytes, 16 brace candidates, CRLF endings and original stable IDs remain exact. This is not a new extraction baseline and contains no Korean prose draft.', '',
        'The context is self-contained enough to identify the director, fictional king and four film synopses. Translation and distribution eligibility remain false because the SCROLLY parser/layout contract is not yet established and wording/wordplay decisions are unapproved.', '',
        f'- Existing baseline: `{BASELINE}`; SHA-256 `{BASELINE_SHA}`.',
        f'- Primary source SHA-256: `{a["sha256"]}`.',
        '- Source filmography belongs to **Shao Ting**, the director. **Wu T\'ing** is the seventh-century warrior-king in a film synopsis, not a display alias or an explicitly stated role played by Shao Ting.',
        '- Korean manual evidence is **샤오 팅**, with a space, printed p.2. It does not automatically name Wu T\'ing or approve standalone Ting.',
        '- Next recommendation: **Candi Roll**, `specialcasttextspa.inf`. Lucy is also narratively independent but adds connected Stacked/Anita Stack title-role wordplay.', '',
        '## Logical reading view', '',
        'All row orders are zero-based. Original stable IDs remain in JSON. Logical IDs only group existing rows for reading; they are not reinsertion targets. Blank and declaration rows are separately counted, not discarded.', '',
        '| Reading unit | Original rows | Initial token |', '|---|---:|---|']
    for u in data['logical_units']:
        orders = u['original_row_orders']
        span = str(orders[0]) if len(orders) == 1 else f'{orders[0]}–{orders[-1]}'
        token = u['brace_candidate_parts'][0]['decoded']
        lines.append(f'| {u["context_unit_id"].split("/")[1]} | {span} | `{token}` |')
    lines += ['', 'The observed heading/label/value association is T0/T1/T2. The three opening declarations and the 13 later `{tn}` forms are preserved exactly. Their renderer meanings, argument boundaries and state scope are still unverified. In particular, do not treat f2 as a verified font mapping.', '',
              '## Meaning and relationship safeguards', '']
    for note in data['semantic_context']:
        title = (note.get('title') or note['id'].replace('_', ' '))
        lines.append(f'- **{title}:** {note["finding"]}')
    lines += ['', '## Focused EN/FR/DE comparisons', '',
              'Sibling languages are supporting evidence only, not a vote and not permission to replace English facts. Exact selected byte ranges and hashes are in JSON. No broad external search was needed for the resolved local facts.', '']
    for item in data['cross_language_comparisons']:
        lines.append('- ' + item['purpose'])
    lines += ['', 'The king is of the **seventh century**. The English does not say seven centuries of burial, burial alive, a historical dynasty, or that the director is the king. The causal joke is all citizens being ordered buried with him, ensuring the empire\'s downfall.', '',
              'The four film titles and award can require human adaptation choices. No specific real-film title/allusion is established by this evidence; do not invent one or import a French/German retitling as official Korean terminology.', '',
              '## Next independent biography', '', data['next_biography']['reason'], '']
    for caution in data['next_biography']['cautions']:
        lines.append('- ' + caution['finding'])
    lines += ['', 'Candi’s official printed name is **캔디 롤** and short **캔디** is independently attested. The movie role **Tammy** remains distinct. FR changes Tammy to Lili and describes her as making videos; the English has Tammy and says she starred in videos. Do not silently transfer those changes.', '',
              'Lucy’s printed name is **루시 캐논**, with short **루시** attested. The biography is also self-contained, but Babydoll is her shotgun, the prisoner actions occur inside a movie, and Lieutenant Anita Stack is a film role. Its linked Stacked/Double-Stacked/Anita Stack joke needs a coordinated wording decision.', '',
              'Complete Candi and Lucy English source snapshots are included as context. Candi additionally has a separate 13-unit map under `additional_profiles`: the first 12 row ranges match Shao, while the filmography spans rows 27–45. Its 49 physical rows remain exact. Lucy has no logical-unit map in this package. Neither is added to the 13-unit Shao denominator.', '',
              '## Exact-source handling and renderer limits', '',
              '- BOM `ff fe`, all 48 CRLF pairs, 13 blank rows and the three trailing blank rows are preserved. The single trailing space after `movies ` on row 27, stable ID `front_end_en/specialcasttextang.inf@00000336`, is preserved.',
              '- Full raw bytes and the complete copied baseline asset are in JSON. Every logical unit includes original IDs, byte range, raw hex/hash and source with exact CRLF. No reconstructed, whitespace-normalized paragraph is supplied as source.',
              '- Styles are hypotheses from observed placement, not a new token policy. Existing null policies and false eligibility states are untouched.',
              '- `specialcasttextwu.fes` directly references the INF. Its SCROLLY block is preserved as evidence. Static margins/spacing/speed do not establish text capacity or runtime behavior; the image OPTION dimensions must not be reused as a text budget.',
              '- The global `strings.inf` escape policy does not apply automatically to brace-based SCROLLY biographies.', '']
    lines += ['- ' + s for s in data['unresolved_boundaries']]
    lines += ['', '### Pending consumer evidence', '',
              'A separate analysis is being written at `docs/character_bio_consumer_001.md`, `work/analysis/character_bio_consumer_001.json` and `workspace/scripts/analyze_character_bio_consumer_001.py`. The parent reports physical-row storage without automatic wrapping, 512 row slots, an 80 UTF-16-unit region per row with a conservative 79+NUL contract, and FONT_SIMPLE. These results have not been consumed or independently verified here. Reconcile the finalized evidence before target line layout; do not turn a logical paragraph into an insertion unit. The prior baseline\'s unresolved policies/statuses remain copied exactly rather than silently promoted.', '']
    lines += ['', '## Protected source reading copy', '',
              'For reading only. JSON is the exact byte-preserving artifact; Markdown display may conceal CRLF and trailing spaces. This entire source is local project context, not a distributable asset.', '',
              '```text\n' + source + '```', '',
              '## Artifacts and verification', '',
              f'- [{OUTPUT}](../{OUTPUT}): source snapshots, logical-unit links, evidence excerpts, hashes, decisions still pending and eligibility limits.',
              '- `workspace/scripts/prepare_character_bio_context.py`: deterministic context construction and read-only `--check`; refuses to overwrite existing outputs.',
              '- `tests/test_character_bio_context.py`: positive verification plus deliberate corruption rejection.',
              '- [Existing extraction survey](frontend_longtext_survey_001.md).',
              '- [Korean manual evidence](deferred_character_names_001.md).',
              '- [Original name/role evidence](character_name_evidence_001.md).', '',
              'Verified the three selected English snapshots directly against existing baseline rows and source container slices, selected FR/DE evidence against their containers, FES references, exact source-unit coverage and JSON serialization. This does not re-hash the entire ISO, prove the whole corpus complete, establish a Hangul font path, or verify a runtime screen.', '',
              'No source, prior report, translation, build selection or extraction baseline was changed. No UI, emulator, window/input or process-control operations were used. No asset was uploaded.', '',
              'Read-only recheck: `python -B workspace/scripts/prepare_character_bio_context.py --check` and `python -B tests/test_character_bio_context.py`.', '']
    return '\n'.join(lines)


def validate_package(data, expected=None):
    if expected is None:
        expected = build()
    check(data == expected, 'Context artifact differs from current protected inputs or documented analysis')
    roundtrip = json.loads(json.dumps(data, ensure_ascii=False))
    check(roundtrip == data, 'JSON serialization mismatch')
    # Deliberately redundant source-slice verification of logical view.
    primary = data['source_snapshots'][0]
    raw = bytes.fromhex(primary['full_raw_hex'])
    for unit in data['logical_units']:
        a, n = unit['source_offset'], unit['source_size']
        check(raw[a:a+n] == bytes.fromhex(unit['raw_hex']) == enc(unit['source_with_controls_and_exact_crlf']), 'Unit source mismatch')
    for profile in data['additional_profiles']:
        snap = next(s for s in data['source_snapshots'] if s['protected_asset_snapshot']['name'] == profile['source_asset'])
        raw = bytes.fromhex(snap['full_raw_hex'])
        for unit in profile['logical_units']:
            a, n = unit['source_offset'], unit['source_size']
            check(raw[a:a+n] == bytes.fromhex(unit['raw_hex']) == enc(unit['source_with_controls_and_exact_crlf']), 'Additional profile source mismatch')
    return True


def main():
    data = build()
    validate_package(data, data)
    if '--check' in sys.argv:
        validate_package(readj(OUTPUT), data)
        check((ROOT / DOC).read_bytes() == document(data).encode('utf-8'), 'Context document differs from expected output')
        print('PASS: protected rows, raw bytes, container slices, logical units, comparison evidence and document')
        return
    for name in (OUTPUT, DOC):
        check(not (ROOT / name).exists(), 'Refusing to overwrite existing artifact: ' + name)
    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    validate_package(json.loads(encoded), data)
    with (ROOT / OUTPUT).open('xb') as stream:
        stream.write(encoded)
    with (ROOT / DOC).open('xb') as stream:
        stream.write(document(data).encode('utf-8'))
    print(json.dumps(dict(status='CONTEXT_ONLY', output=OUTPUT, sha256=sha(encoded), document=DOC,
                          logical_units=13, primary_rows=48, translation_eligible=False)))


if __name__ == '__main__':
    main()
