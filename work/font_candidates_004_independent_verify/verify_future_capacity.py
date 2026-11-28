"""Clarify safe future capacity after004 without changing frozen artifacts."""
import json,sys
from pathlib import Path
sys.dont_write_bytecode=True
import verify as v
HERE=Path(__file__).resolve().parent
def main():
    result={}
    for family,p in v.PROFILES.items():
        assets=v.ROOT/f'work/{family}_expanded_candidate_004/assets'
        abc=(assets/f'fe_font_{family}.abc').read_bytes(); rows=v.parse_abc(abc)[1]
        glyphs=v.readj(assets/'glyph_map.json'); used={g['slot'] for g in glyphs}
        supports=[v.sample_support(r)[0] for r in rows]
        total=(512//p[0])*((2048-p[5])//p[1]); blocked=[]; safe=[]
        for slot in range(total):
            if slot in used: continue
            box=v.cell_box(slot,p[0],p[1],p[5]); hits=[]
            for r,support in zip(rows,supports):
                if v.intersects(box,support): hits.append(dict(codepoint=v.record_cp(r),linear_support=list(support)))
            if hits: blocked.append(dict(slot=slot,box=list(box),sampled_by=hits))
            else: safe.append(slot)
        result[family]=dict(candidate_manifest_sha256=v.hashfile(assets/'manifest.json'),ABC_sha256=v.sha(abc),total_geometric_cells=total,occupied_cells=len(used),unoccupied_cells=total-len(used),blocked_unoccupied_cells=blocked,safe_future_cell_count=len(safe),safe_future_slots=safe,reported_pool_remaining_relative_to003=v.readj(assets/'manifest.json')['profile']['safely_appendable_free_cells'])
    v.require(result['simple']['safe_future_cell_count']==886 and result['ornate']['safe_future_cell_count']==427,'Current safe future denominator')
    v.require([e['slot'] for e in result['simple']['blocked_unoccupied_cells']]==[692,713] and [e['slot'] for e in result['ornate']['blocked_unoccupied_cells']]==[287],'Current guard exclusions')
    report=dict(status='PASS_CAPACITY_CLARIFICATION',reviewer_sha256=v.hashfile(Path(__file__)),frozen004_acceptance_sha256=v.hashfile(HERE/'acceptance.json'),artifact_verification_changed=False,candidate_assets_changed=False,explanation='The frozen004 manifest safely_appendable_free_cells and independent report unused_safe_cells count unused cells against inherited003 support. They are not a proof of future-safe capacity against all004 records. SIMPLE new U+CE49 in slot712 also samples empty713. All future writers must rederive protection from the latest complete record set. Current font supply, old pixel preservation and asset acceptance remain valid.',families=result,runtime='NOT_VERIFIED',GPU2048='NOT_VERIFIED',memory_residency='NOT_VERIFIED')
    output=HERE/'future_capacity_addendum.json'
    with output.open('x',encoding='utf-8',newline='\n') as f: json.dump(report,f,ensure_ascii=False,indent=2); f.write('\n')
    print(json.dumps(dict(path=str(output.relative_to(v.ROOT)),sha256=v.hashfile(output),simple_future_safe=886,ornate_future_safe=427)))
if __name__=='__main__': main()
