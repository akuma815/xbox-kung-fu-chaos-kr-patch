"""Serialize independently authored review notes; never edits translation inputs."""
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
INPUTS = {
    'workspace/text/translation/training_wood1_draft_001.json': '1f123e3ad54fb6fc76cbc0c1ce57bbb59666e21f1a62a6839ff18b2797a5832c',
    'workspace/text/reports/training_wood1_001/context.json': '3023499eb0038e45c1d61627c3865e329b9136eabe5ba60a77c2837460120536',
    'work/analysis/training_text_consumers_002.json': 'b9ccb6d6ce90210f7d028abacbd7c445765acebe6bf0ac87bcc1e729f1fd4749',
}

def check_inputs():
    for name, sha in INPUTS.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name

check_inputs()
draft = json.loads((ROOT / next(iter(INPUTS))).read_text('utf-8'))
context = json.loads((ROOT / list(INPUTS)[1]).read_text('utf-8'))
notes = [
    ('terminology_judgment', 'Shown button, press action and practice target are retained. 목인 is a plausible martial-arts dummy term but may be less immediately clear than a descriptive label. No official Korean term or speaker identity has been established.', 'Human choice of 목인 versus a descriptive practice-target name; do not silently globalize this term.'),
    ('no_specific_semantic_issue_found', '방금 쓴 preserves the most recent combo, not a final combo. Left and top are both retained. This is source instruction fidelity, not verification of Korean HUD position.', 'Verify actual HUD position when runtime checks are permitted.'),
    ('wording_judgment', 'Ease/simple, low power and knockdown are retained. 쓰러뜨린다 can also suggest defeat in Korean, but the following quick recovery narrows it to knockdown; 넘어뜨린다 would disambiguate without changing the weak/simple contrast.', 'Human judgment on knockdown clarity and the tutorial voice.'),
    ('context_unresolved_high_impact', 'The preceding subtitle explicitly says knock down, making getting up a strong contextual hypothesis. Recover itself does not prove a get-up animation: regaining control or recovering from hit stun are still possible. Author commentary is not independent evidence. Do not translate this as health regeneration either.', 'Bind this subtitle to its combat state/animation or an applicable primary description. Until then neither the current narrow getting-up reading nor a broader alternative is approved.'),
    ('no_specific_semantic_issue_found', 'Weak and easily blocked are both preserved. Passive 막힌다 correctly refers to the combo being stopped rather than instructing the player to block.', 'Approve terminology/voice and test display before eligibility.'),
    ('no_specific_semantic_issue_found', 'Powerful, slow and cannot be blocked are distinct claims, all retained. This says unblockable, not invulnerable, unavoidable or impossible to interrupt.', 'Approve wording and test display; do not add dodge/counter rules not present here.'),
    ('context_unresolved_high_impact', '여러 적 preserves plurality and 제압 avoids asserting death or permanent removal. 한꺼번에 adds simultaneous effect more explicitly than the source multiple enemies. It is plausible for a sweeping attack, but the supplied subtitle/consumer evidence does not establish simultaneous hits.', 'Prefer removing the added simultaneity if the intended attack behavior remains unverified; human wording judgment still required.'),
    ('no_specific_semantic_issue_found', 'Power and unblockability are preserved, with the tactical condition enemy is blocking. It does not tell the player to block first; that separate condition belongs to SUB10.', 'Human approval of combat terminology and commanding tutorial voice.'),
    ('wording_judgment', 'Red, flashing, the player as subject and the unblockable-attack condition are preserved. 네가 is explicit and slightly unnatural compared with 몸이, but substituting body would add a visual localization claim not established by text alone. Do not confuse this with yellow counter trails.', 'Choose voice/subject wording and verify the visual signal later; current sentence is not an observed rendering claim.'),
    ('no_specific_semantic_issue_found', 'The enemy is the red-flashing subject; hit first before receiving the enemy hit is preserved. It is not a command to wait, block, or counter after being struck.', 'Confirm readable timing and signal in runtime later.'),
    ('wording_judgment_high_impact', 'Literal token order is f then b, as in source, while 먼저 and 부터 clearly require the BLOCK action before the counter. No physical button names are substituted. 빠른 공격 is an added action label absent from this source sentence; action index 1 alone does not prove that Korean label. A particle attached to a configurable icon also invites inconsistent spoken reading, avoidable with button phrasing.', 'Approve the action-label evidence or use an alternative without the extra fast-attack label. Preserve token order while keeping blocking-first explicit.'),
    ('no_specific_semantic_issue_found', 'Counter attacks, yellow and trails are all retained. 궤적 is distinct from the red flashing condition; the question asks the learner to notice an effect. It does not promise that every yellow effect means a counter.', 'Human approval of 반격 and 궤적; visual-effect fidelity remains unverified.'),
    ('no_specific_semantic_issue_found', 'The exact a,a,a combo is the comparison baseline, not the newly demonstrated combo. Greater power is preserved; no exact damage number is introduced. 단순한 versus SUB2 간단하지만 is a possible style choice, not a demonstrated semantic defect.', 'Keep the preceding demonstrated move context when displaying the sentence; do not invent its input array.'),
    ('no_specific_semantic_issue_found', '게다가 preserves the additive relation to SUB12. Faster is compared with the same exact a,a,a baseline. This is attack/combo speed, not enemy recovery speed; no get-up claim is introduced.', 'Keep SUB12/SUB13 context and exact baseline tokens.'),
    ('no_specific_semantic_issue_found', 'All three source combo arrays and their order are preserved: a,a,a; a,a,f; a,a,h. Repeated 그리고 is somewhat repetitive but clearly separates the three combos and does not collapse them into one nine-input sequence.', 'Keep each three-input group visually distinct without altering protected commas or controls. Layout remains unverified.'),
]
# These are individual review alternatives, not automated substitutions or selected wording.
alternatives = {
    0: ('표시된 버튼을 눌러 나무 수련 인형을 때려라!', 'Descriptive alternative to the unapproved 목인 term; longer, and neither fit nor preference is claimed.'),
    2: ('간단하지만 위력이 약한 콤보로 적을 넘어뜨린다!', 'Makes low power and temporary knockdown explicit; not an approved replacement.'),
    3: ('이 콤보에 맞아도 적은 금방 다시 움직인다!', 'Broader recovery-of-action candidate, conditional on that meaning; not an established solution and not a health-recovery claim.'),
    6: ('이 공격으로 여러 적을 제압할 수 있다!', 'Removes the added simultaneous-effect claim while preserving plurality and non-lethal-neutral take out.'),
    10: (r'\f 버튼으로 적의 공격에 반격해라! 단, 먼저 \b 버튼으로 막아야 한다!', 'Preserves f-before-b text order, explicitly states blocking first, retains enemy attack target and avoids an unproven fast-attack label and icon-bound particle.'),
}
entries = []
assert len(draft['entries']) == len(context['entries']) == len(notes) == 15
for index, (d, c, note) in enumerate(zip(draft['entries'], context['entries'], notes)):
    sid = f'global_en:IDS_TRAIN_WOOD1_SUB{index}'
    assert d['id'] == c['id'] == c['source_record']['id'] == sid
    source = c['source_record']['raw_value']
    raw_line = bytes.fromhex(c['source_record']['raw_line_hex'])
    assert hashlib.sha256(raw_line).hexdigest() == c['source_line_sha256']
    assert raw_line.decode('utf-16le') == c['source_record']['prefix'] + source + c['source_record']['suffix']
    tokens = re.findall(r'\\[A-Za-z]', source)
    groups = re.findall(r'\\[afbh](?:,\\[afbh])+', source)
    assert tokens == c['protected_tokens'] == re.findall(r'\\[A-Za-z]', d['draft_text'])
    assert groups == c['protected_combo_groups'] == re.findall(r'\\[afbh](?:,\\[afbh])+', d['draft_text'])
    entry = {'id': sid, 'source_index': index, 'reviewed_wording_id': c['wording_id'],
             'source_ref': f"workspace/text/reports/training_wood1_001/context.json#/entries/{index}/source_record",
             'source_line_sha256': c['source_line_sha256'], 'draft_ref': f"workspace/text/translation/training_wood1_draft_001.json#/entries/{index}/draft_text",
             'semantic_finding': note[0], 'assessment': note[1], 'next_decision_or_evidence': note[2],
             'protected_tokens': tokens, 'protected_combo_groups': groups, 'mechanical_review': 'PASS',
             'state': 'needs_human_review', 'human_approval': 'not_received', 'distribution_eligible': False, 'alternatives': []}
    if index in alternatives:
        text, rationale = alternatives[index]
        assert re.findall(r'\\[A-Za-z]', text) == tokens
        assert re.findall(r'\\[afbh](?:,\\[afbh])+', text) == groups
        entry['alternatives'].append({'wording_id': f'training-wood1-review-001:SUB{index}:alternative-01',
             'alternative_to_wording_id': c['wording_id'], 'applicability': sid, 'text': text, 'rationale': rationale,
             'state': 'unapproved_review_proposal', 'selected': False, 'mechanical_review': 'PASS'})
    entries.append(entry)
assert sum(len(e['protected_tokens']) for e in entries) == 17
report = {'schema_version': 1, 'review_id': 'training_wood1_review_001', 'review_date': '2026-11-07',
          'scope': 'Independent semantic review of fifteen existing WOOD1 drafts, ordered 0..14; not full-corpus drafting or approval.',
          'inputs_sha256': INPUTS, 'independent_review': 'completed_with_open_judgments',
          'protected_input_checks': 'PASS: pinned hashes, ordered identities, context raw-line hashes/decoding, token order and exact comma-separated groups.',
          'mechanical_denominator': {'entries': 15, 'action_tokens': 17, 'review_alternatives': 5},
          'consumer': {'style': 'STYLE_HUD_SUBTITLE', 'font': 'FONT_SIMPLE', 'nominal_scale': 0.9, 'tokens_enabled': True,
                       'nominal_rectangle': [640, 200], 'capacity_proven': False, 'automatic_wrap_proven': False,
                       'icons': 'Controller-configuration dependent; never physical button substitutions.'},
          'common_open_decisions': ['No approved official Korean terminology supplied; 목인, 반격, 콤보 and action labels remain candidates.',
              'Commanding tutorial voice is a candidate, not verified speaker identity or approved global voice.',
              'SUB3 recovery state and SUB6 simultaneity require further evidence or a human wording decision within established meaning.',
              'Glyph coverage, measured layout with icons, subtitle pacing, clipping and actual play behavior are unverified.'],
          'selected_for_build': False, 'in_iso002': False, 'human_approval': 'not_received', 'distribution_eligible': False,
          'runtime': 'NOT_RUN', 'tests_added': 0, 'aggregate_tests_run': False,
          'limits': ['Source records, draft, ledger and game artifacts are not modified.',
              'This checks pinned context bytes for self-consistency; it does not regenerate extraction from the disc. Recheck the supported source before merging/reinsertion.',
              'Ordered source indices are not proof of reachability or every normal-play route.',
              'No UI, emulator, preview, process/window inspection or inputs were used.',
              'Mechanical success and no-specific-issue findings are not human approval or release eligibility.'], 'entries': entries}
out = ROOT / 'work/analysis/training_wood1_review_001.json'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
lines = ['# WOOD1 basic-combo subtitle independent review 001', '',
         'Review of 15 existing drafts, IDs 0..14. All wording remains unapproved and outside ISO002. No source, draft, ledger or game changes.', '',
         '## Main findings', '',
         '- SUB3: getting up is plausible after knockdown, not independently established from Recover. Keep interpretation open.',
         '- SUB6: 한꺼번에 strengthens multiple enemies into simultaneity; a narrower candidate removes it.',
         '- SUB10: current text keeps f then b while requiring block first. Alternative removes the added fast-attack label without changing token order.',
         '- 목인, 반격, 콤보 and the commanding voice require human decisions. Five individual alternatives are proposals only.',
         '- All 15 reviewed entries and five alternatives preserve controls and exact combo groups. Total original action tokens: 17.', '',
         '## Consumer and review limits', '',
         'HUD_SUBTITLE uses SIMPLE at nominal scale 0.9 with tokens enabled. Icons depend on controller configuration. The nominal 640×200 rectangle is not proven capacity. Overflow fallback/opacity is not proven automatic wrapping. No character-count limit or fit claim is made. Glyphs, metrics, timing and runtime remain unverified.', '',
         'No UI or emulator was used, and no aggregate tests were added or run. The existing 174-test snapshot is not relabeled or extended by this review. Source context raw lines were hash/decode checked, not re-extracted from disc.', '',
         '## Pinned evidence', '']
for f, sha in INPUTS.items():
    lines += [f'- {f}: {sha}']
lines += ['', '## Per-entry independent findings', '']
for e, d, c in zip(entries, draft['entries'], context['entries']):
    lines += [f"### SUB{e['source_index']} · {e['semantic_finding']}", '',
              f"ID: {e['id']}", f"Reviewed wording: {e['reviewed_wording_id']}",
              f"Source (read-only display): {c['source_record']['raw_value']}",
              f"Draft (read-only display): {d['draft_text']}", '', e['assessment'], '',
              'Decision/evidence needed: '+e['next_decision_or_evidence'], '']
    for a in e['alternatives']:
        lines += [f"Unselected alternative {a['wording_id']}: {a['text']}", a['rationale'], '']
lines += ['## Next steps', '',
          'Resolve the indicated interpretation and terminology/voice choices against this pinned baseline. Do not auto-apply alternatives. Preserve draft lineage and protected data on any approved selection. Complete actual consumer/glyph/layout and runtime evidence before distribution eligibility. This review alone neither approves wider drafting nor authorizes release.', '']
(ROOT/'docs/training_wood1_review_001.md').write_text('\n'.join(lines), encoding='utf-8')
check_inputs()
assert json.loads(out.read_text('utf-8')) == report
print('PASS: 15 entries, 17 ordered action tokens, 5 unselected alternatives; inputs unchanged; two report files read back.')
