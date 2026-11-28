from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
paths=['work/analysis/ui_font_requirements_018.json','workspace/text/reports/draft_worklist_017.json','work/text_layout_1032_007/result.json','work/text_layout_1032_007/verification.json','work/text_layout_1032_007/credits_alpha_comparison.json','work/text_layout_1032_007/credits_spacing_options.json','work/frontend_longtext_candidate_001/verification.json','work/frontend_longtext_candidate_001/frozen_pins.json','work/expanded_text_resources_005/verification.json','work/text_layout_1017_005/credits_alpha_comparison.json']
inputs={p:sha((ROOT/p).read_bytes())for p in paths}
if '--verify'in sys.argv:
 frozen=json.loads((OUT/'current_interpretation.json').read_bytes())['inputs']
 assert inputs==frozen,'input drift'
r=json.loads((ROOT/paths[2]).read_bytes());alpha=json.loads((ROOT/paths[4]).read_bytes());spacing=json.loads((ROOT/paths[5]).read_bytes())
pairs=[[e['previous'],e['next']]for e in alpha['new_sampled_overlap_pairs']]
assert pairs==[[90,91],[93,94],[95,96],[140,141],[148,149]]
assert alpha['all_current_samples_equal_prior'] and alpha['raw_biography_warning_count']==11
assert all(e['timeout_seconds']==185 for e in spacing['results']) and spacing['changes_applied'] is False
assert r['summary']['credit_new_overlap_pairs']==0
reflow=r['summary']['biography_plan_width_overflows'];assert reflow==0
report=dict(status='CURRENT_STATIC_INTERPRETATION_WITH_UNRESOLVED_WARNINGS',inputs=inputs,script_sha256=sha(Path(__file__).read_bytes()),font_combination='SIMPLE006_ORNATE007_SYSTEM003',primary_summary=r['summary'],credits_bbox_new_pairs=0,credits_sampled_alpha_new_pairs=pairs,credits_all237_warning_pairs_resampled=True,credits_all_samples_equal_prior=True,credits_spacing_options_selected=False,credits_source_linespacing=0,credits_timeout_seconds=185,biography_raw_overwidth_units=alpha['raw_biography_width_warnings'],biography_reflowed_plan005_width_overflows=reflow,biography_plan005_selection=dict(frozen_development_artifacts=['work/frontend_longtext_candidate_001','work/expanded_text_resources_005'],human_presentation_approved=False,release_layout_selected=False,current_audit_writes_product=False),interpretation_notes=['The inherited unadopted_plan005 key and wording in initial audit reports are historical labels, not a denial that plan005 was selected in frozen development artifacts. This addendum clarifies those labels without modifying frozen records.','Raw logical biography prose has11 widths above425; zero-overflow pertains to its reflowed development-candidate row plan, not the raw prose.','No new bounding-box pairs does not mean no new sampled-alpha collisions: five new modeled alpha collision pairs remain at source linespacing0.','Pillow bilinear8x samples including shadow are a diagnostic model, not target GPU or runtime observation.','Current font supply is not a whole-screen, presentation, human or release pass.'],runtime_verified=False,human_approval=False,release_ready=False)
text="""# Current findings: catalog017 with accepted ORNATE007

Read this together with audit018 and the complete geometry result. This addendum clarifies the historical plan005 labels in the initial audit files and retains both types of credits warning.

Primary:1,032 entries,1,010 conditional known routes,22 unresolved,1,322 complete profiles and zero missing known glyph pairs. Four new unjoined labels remain unassigned with null reviewed profiles and widths. No individual nominal640x480 overflow, but no widget/full-screen/runtime pass.

Credits: zero horizontal overflows and107 adjacent bounding-box warning pairs versus130 English-source pairs; zero NEW BOUNDING-BOX pairs. Fresh8x sampled-alpha recomputation of all237 warning pairs reproduces FIVE NEW MODELED COLLISION PAIRS:90->91,93->94,95->96,140->141 and148->149. This remains a static Pillow bilinear plus shadow diagnostic, not Xbox GPU visibility. Source linespacing0 and timeout185 seconds remain unchanged. +1/+2 spacing alternatives remain unselected; their extent/speed effects are diagnostic only.

Biographies:11 raw logical units exceed425px, with widths576 to4901px. Separately, the reflowed plan005 row representation has zero width overflows and zero adjacent ink-support box overlaps in this model. Plan005 WAS SELECTED in frozen frontend_longtext_candidate_001 and expanded_text_resources_005 development artifacts. It is not human presentation-approved or selected as a release layout. The inherited unadopted_plan005 keys are historical naming and must not be read as denying those development selections. Nothing here creates or changes a product artifact.

Composition: the unaccepted/unobserved synthetic multiblock envelope remains568.2000579833984px, above480 and441.6. Twelve closing cases remain within nominal rest bounds but have unestablished reachability. Neither result proves composed-screen fit.

Catalog017 retains historical006 profiles. Audit018 and this separate geometry audit own current007 facts. Catalog017, audit017, game resources, fonts, source prose and live status documents remain unchanged.

Reproduce:
python -B workspace/scripts/analyze_ui_font_requirements_018.py --check
python -B work/text_layout_1032_007/verify.py --verify
python -B work/text_layout_1032_007/sample_alpha.py --verify
python -B work/text_layout_1032_007/simulate_spacing.py --verify
python -B work/text_layout_1032_007/summarize_current.py --verify
"""
for name,data in {'current_interpretation.json':enc(report),'CURRENT_FINDINGS.md':text.encode()}.items():
 p=OUT/name
 if '--verify'in sys.argv:assert p.read_bytes()==data,'output drift '+name
 else:
  with p.open('xb')as f:f.write(data)
print(json.dumps(dict(outputs={n:sha((OUT/n).read_bytes())for n in ['current_interpretation.json','CURRENT_FINDINGS.md']})))
