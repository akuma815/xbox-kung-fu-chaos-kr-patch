import sys
sys.dont_write_bytecode=True
import verify006 as q
from pathlib import Path
asset=q.j(q.HERE/'asset_acceptance.json');supp=q.j(q.HERE/'supplemental_acceptance.json');demand=q.j(q.HERE/'demand/metrics.json')
q.req(demand['pins']['work/sound_title_proposals_review_001/review.json']=='753f8a5a0e939b88bd3ca429b53bc2f055ddf063c46d3e6c2f36230fdb8814c0','Reviewed wording binding')
q.req(demand['units']==12 and demand['profile_count']==19 and not demand['all_missing_glyphs'],'Demand closure')
for n,h in q.j(q.HERE/'accepted_pins.json').items():q.req(q.sha((q.ROOT/n).read_bytes())==h,'Final producer pins')
reports={n:q.sha((q.HERE/n).read_bytes()) for n in ('asset_acceptance.json','supplemental_acceptance.json','demand/metrics.json','accepted_pins.json','verify006.py','verify_supplemental.py','demand/verify_metrics.py')}
q.emit('acceptance.json',dict(status='PASS_STATIC_SIX_GLYPH_SUPPLY_AND_BOUND_DEMAND_ONLY',baseline_acceptance_sha256='cb4f8664398e402d58cb6dfec5a1ea17adb6d2553099ef4ce732471111ea8bb8',demand_review_sha256='753f8a5a0e939b88bd3ca429b53bc2f055ddf063c46d3e6c2f36230fdb8814c0',report_pins=reports,families=asset['families'],inherited_full_rgba_samples=1600,original_records_per_family=225,uint16_lookup_checks=131072,actual_sheet_source_decoded_tiles=12,independent_mutation_rejections=len(asset['mutations'])+len(supp['mutation_rejections'])+len(demand['mutation_rejections']),producer_exact_replay_outputs=16,demand_exact_strings=12,demand_style_profiles=19,missing_glyphs=[],protected_asset_files=asset['protected_files'],protected_dictionary_resource_and_producer_files=supp['protected_files'],human_approved=False,selected_for_build=False,runtime_verified=False,release_ready=False,visual_inspection='Six source/decoded tiles viewed; identities match ppeu, gon, deo, rae, en, ko. Pixel equivalence mechanically checked independently. No design/readability approval.',limits=asset['limits']+demand['limits']+['Current005 font dictionary and995 resources were not modified; isolated006 assets are not integrated.','Both512x2048 atlases and single-mip native profiles retained. Full inherited sampling support compared; no nearest-sampling assumption.','Full binary reconstruction is independent of producer code. Shared Pillow/FreeType rasterization and BC3 encoding dependency is explicitly pinned; all16-output producer replay is complementary, not the independent oracle.']))
print('acceptance.json '+q.sha((q.HERE/'acceptance.json').read_bytes()))
print('accepted_pins.json '+q.sha((q.HERE/'accepted_pins.json').read_bytes()))
print('supplemental_acceptance.json '+q.sha((q.HERE/'supplemental_acceptance.json').read_bytes()))
print('protected files '+str(supp['protected_files']))
