"""Read-only independent validation of preserved004 and latest005 plans."""
import hashlib
import json

from verify_biography_font_layout_plan_004 import ROOT, validate


def main():
    results = [
        validate('004','41620793e1200ecbfd0ca1282db2b32951ecdc428cb267d36aca86e5f6509f7c',487,268),
        validate('005','e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592',485,267),
    ]
    old = json.loads((ROOT/'work/analysis/biography_font_layout_plan_004.json').read_text('utf8'))
    new = json.loads((ROOT/'work/analysis/biography_font_layout_plan_005.json').read_text('utf8'))
    old_demand = set(old['demand_union']['characters'])
    new_demand = set(new['demand_union']['characters'])
    old_missing = set(old['missing_union']['characters'])
    new_missing = set(new['missing_union']['characters'])
    assert old_demand-new_demand == {'건','숙'} and not new_demand-old_demand
    assert old_missing-new_missing == {'숙'} and not new_missing-old_missing
    changed = []
    for bio in new['biographies']:
        previous = next(b for b in old['biographies'] if b['name'] == bio['name'])
        assert len(bio['entries']) == len(previous['entries'])
        for a,b in zip(previous['entries'],bio['entries']):
            assert a['original_row_ids'] == b['original_row_ids']
            if a['draft_prose'] != b['draft_prose']:
                changed.append((bio['name'],b['wording_id'].split(':')[1]))
        if bio['name'] in ('cap','chi'):
            assert bio['draft_path'].endswith('_002.json')
        else:
            assert bio['draft_path'] == previous['draft_path']
    assert changed == [('cap','film_history_value'),('chi','life_history_value')]
    revision = new['revision_vs_plan004']
    assert revision['historical_inputs_not_used_for_current_demand']
    assert len(revision['changed_prose_units']) == 2
    assert new['font_plan']['potential_appended_glyphs'] == 528
    assert new['font_plan']['potential_unused_slots'] == 147
    assert new['font_plan']['potential_records_including_fallback'] == 753
    assert new['font_plan']['potential_abc_bytes'] == 18100
    report = (ROOT/'docs/biography_font_layout_plan_005.md').read_bytes()
    assert hashlib.sha256(report).hexdigest() == '8b34596e4c633c2cae51bede3d254283e713ade9d95e0e933691131ae5df2c25'
    print(json.dumps(dict(plans=results,revision_check='PASS',changed_prose_units=changed,
                          historical_inputs_preserved=True,no_writes=True),ensure_ascii=True))


if __name__ == '__main__':
    main()
