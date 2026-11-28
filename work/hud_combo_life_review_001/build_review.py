import sys,json
from pathlib import Path
O=Path(__file__).resolve().parent;sys.path.insert(0,str(O));import verify as v
j=json.loads((v.R/v.P).read_bytes());v.check(j)
notes=[
('Action-history meaning retained; not a hit counter or final-game event.','Recent-versus-last label choice and compact HUD voice require human selection.','History >0 draws label; failure state does not redefine it.'),
('Timing criticism retained; no timer magnitude or hardware diagnosis invented.','Informal direct address and exclamation require voice review.','Failure state 1; no universal QTE or exact timeout claim.'),
('Wrong-input meaning retained, not broken hardware or remapping.','Mistake framing is an adaptation, less literal than button selection; human judgment required.','Failure state 2; no player/character speaker invented.'),
('Point unit retained in number-first composition; no plural distinction needed in Korean.','Human wording selection remains pending even for short suffix.','p is protected graphic alphabet selector; %dp and all source templates unchanged.'),
('Award name preserves both +1 life and energy restoration branches. No forced one-life claim.','Loanword award name, and shared STAT_LIVES_GAINED terminology, need common human selection.','UseLongEnergyBar zero increments lives; nonzero adds/clamps energy. No scene-title inference.'),
('One remaining life, not zero or game over.','Life terminology and emphatic punctuation require human selection.','L at life=1; %dl for 2..99 is separate and remains untranslated here.'),
('One additional life preserved, not one total remaining.','Noun-style addition notice and life counter phrasing require human selection.','Mode3 guarded grade4 -> enum23; message selection is not independently proved life mutation.'),
('Two additional lives preserved with positive polarity.','Same life terminology and counter choice require shared review.','Mode3 guarded grade5 -> enum22; no mutation claim.'),
('No extra lives preserved, not zero remaining lives or elimination.','Compact absence notice requires human voice selection.','Mode3 guarded grade3 -> enum24; zero bonus is distinct from zero balance.'),
('One life loss preserved, not one remaining or a positive award.','Noun-style reduction changes grammatical voice, not identified consequence; human selection pending.','Mode3 guarded grade2 -> enum25; no mutation proof.'),
('Two-life loss preserved, not two remaining or a positive award.','Same reduction voice/terminology choice requires human selection.','Mode3 guarded grades0/1 -> enum26; not a six-level positive award scale.')]
pins=[{'path':v.P,'sha256':v.EXPECTED}]+j['inputs']
for p in ['extracted/disc/default.xbe','extracted/jam/global_en/global_en.txd','work/hud_graphics_consumer_context_001/REPORT.md','work/hud_graphics_consumer_context_addendum_001/REPORT.md','work/hud_graphics_consumer_context_addendum_002/REPORT.md','workspace/text/translation/ko_strings.json']:
 pins.append({'path':p,'sha256':v.H((v.R/p).read_bytes())})
for e in j['entries']:pins.append({'path':e['source_png'],'sha256':e['source_png_sha256']})
report={'scope':'Independent review only; no Korean wording authored or altered','fixed_inputs':pins,'confirmed_semantic_or_routing_defects':[],'human_approval':False,'distribution_eligible':False,'units':[{'id':e['id'],'proposal_verbatim':e['draft_text'],'source_verbatim':e['source_text_transcription'],'semantic_assessment':n[0],'human_review_required':n[1],'consumer_boundary':n[2],'source_image_review':'Reviewer individually viewed original PNG, native dimensions; source transcription matches. No Korean render exists.','mechanical':'Native header, immutable struct, BC3 pixels and decoded PNG equality verified; selector records and source identity preserved.','status':'No confirmed semantic/routing defect; human wording decision outstanding'} for e,n in zip(j['entries'],notes)],'tests':v.tests(j),'limits':['Semantic tests are explicit reviewer contracts, not automated natural-language certification.','Native dimensions are source geometry, not demonstrated Korean text capacity. No layout, font, mask, palette edit, runtime residency, final rendering, presentation or release approval.','Source texture.status remains historical decoded_not_visually_inspected; later visual observations are separate evidence, not an edit to immutable identity.','This review covers 11 proposals only; other HUD families, shared LIVES suffix, and unproven producers remain unresolved.','Human voice agreement cannot be replaced by reviewer agreement. Current catalogue017 and original sources are read-only.']}
(O/'review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(O/'REPORT.md').write_text('''# HUD combo/life independent review 001

Result: no confirmed source-count, polarity, semantic or routing defect in the 11 fixed proposals. This is review evidence, not human wording approval. No Korean text was drafted or rewritten.

All 11 original PNGs were individually inspected. The verifier compares each actual native header, whole texture struct, compressed BC3 bytes, independently decoded RGBA, source PNG and protected selection record against the fixed source. The source heading, error, point suffix, shared award, last-life and five movie-grade outcomes retain their distinct functions. Per-unit rationale and human voice choices are in review.json.

Important boundaries: LIFE UP remains a shared award name covering both life gain and energy recovery. PTS is a number-following p suffix and source format bytes stay unchanged. LAST COMBO is action history. WRONG BUTTON does not diagnose hardware. Movie-grade labels retain signed quantities, and no-extra means no bonus rather than no lives remaining. Banner selection does not prove life mutation. Last-life=1 does not close the separate numeric LIVES suffix.

Reproduce from project root:

    python work/hud_combo_life_review_001/verify.py

The tests reject source identity/count corruption, selector swaps, native dimension changes and unauthorized promotion. Explicit semantic-contract mutants cover hit-counter substitution, hardware-fault meaning, suffix order, loss of the energy branch, zero-life substitution and polarity reversal. Numeric boundaries cover 0/1/2/99/100 lives and negative/zero/large point compositions. These model checks are not gameplay emulation or an NLP correctness oracle.

No original, existing proposal, old report, catalogue, asset, build, UI, emulator or save changed. Only this new directory was written. Human terminology/voice selection, Korean layout/render verification and runtime consumer proof remain outstanding. No blocker or denied action occurred.
''',encoding='utf-8')
print('Review written; '+str(len(report['tests']))+' tests')
