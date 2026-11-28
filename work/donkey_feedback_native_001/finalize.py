import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((O/'review.json').read_bytes());s=json.loads((O/'supplemental_checks.json').read_bytes());a=json.loads((O/'adopted_spec.json').read_bytes());v=json.loads((O/'candidate_001/verification.json').read_bytes())
report='''# DONKEY development native 001

PASS_STATIC_DEVELOPMENT_ONLY. Exact provisional DONKEY! -> 바보!.

## Authority and semantic limits

Selection: workspace/text/translation/donkey_development_selection_001.json SHA-256 11243aaac342dadf4b6eb90034a423d72fc7ece516f23e6a229caedfb1732ca4. The original individually authored proposal and independent wording review are pinned without modification. This is the parent-directed provisional development adaptation, not human approval, closed semantic QA, or distribution eligibility. Animal metaphor is replaced by generic foolishness. A recurring donkey-themed visual/audio joke remains unresolved and could require revision. Enum5 feedback has a verified life-processing selection path; no game-over-only claim, specific speaker, addressee, or accompanying audio is established.

## Presentation and protection

Source viewed before editing: exact original decoded red DONKEY!, 256x32 BC3, original native SHA-256 3bd530b306b9c2f32bb5cd4e78e5244f50baabbe36c09417c904c9d55f052e6c. Current011 target is exact original. Galmuri11 Bold24, single line, 1px black outline, no shadow; same established red gradient as the earlier feedback HUD style. Exact codepoints U+BC14, U+BCF4, U+0021 are covered by the pinned font cmap with no substitution.

Editable block-aligned envelope [56,0,200,32), containing all source visible pixels; 288 editable and224 protected BC3 blocks. Source hidden RGBA outside the envelope is retained exactly. Transparent clean reference is declared inside the envelope and source-exact outside. New text alpha bbox [100,4,156,28), with4px vertical clearance, fits without scaling. Changed glyph pixels intentionally differ from original; red tonal family is preserved, not every original glyph RGB value. Alpha-support preservation means exact selected-art to decoded-native support, not preserving the English glyph shape.

Native header92 bytes, dimensions, format, mip count, descriptor and unchanged consumer/UV semantics retained. No code or descriptor writes. All72 other native structs are exact current011, including original LIFEUP. TXD length3607720, JAM length3934208,58 members and all member coordinates unchanged.

## Verification

270 changed blocks /3741 changed bytes exclusively in hud_donkey. No-op reconstructs current011 exactly. Expected block writes validate source bytes, disjoint ownership, allowed range and final exact diff. Full inverse restores current011 TXD/JAM. Independently source-first repacking from immutable original JAM with cumulative member replacements produces the same candidate; full original JAM inverse also passes. Both original and current011 complete ISO hashes were checked before and after, with no changes. Actual011 XDVDFS was parsed freshly and global_en.group read at3478323200, size3934208.

Separate clean Python processes reproduce candidate TXD, JAM and write-plan bytes. Persisted candidate JAM was parsed and its extracted TXD/native compared to saved outputs. All72 sibling mutations, overlap, stale source, invalid range, header, container, truncation and identity negatives reject; extra controls reject alpha spill, hidden input RGB, wrong canvas, missing glyph record and dropped punctuation.

Independent Pillow BC3 decoder and reference decoder agree exactly (max delta0). Alpha is exact, no support loss/spill. Visible RGB mean error1.9328703704, max13; whole-canvas premultiplied RGB mean error0.2378336589. Protected hidden RGBA is exact. Source/art/actual decoded-native comparisons on dark/gray/light backgrounds, native/descriptor size,75% scale and half fade are saved. Producer visually inspected comparison_native.png: readable 바보!, no English remnants or clipping. Diagnostic composites are not gameplay evidence or human presentation approval.

## Artifacts and reproduction

- hud_donkey.native: integration component,8284 bytes.
- candidate_001/global_en.txd and global_en.group: independent011-based cumulative component containers, not a new ISO.
- candidate_001/write_plan.json: exact source-bound block writes.
- comparison_native.png, comparison_descriptor.png, comparison_stress75.png, comparison_half_fade.png: source / art / actual BC3 comparisons.
- adopted_spec.json, selection.json, review.json, supplemental_checks.json, extra_checks.json, final_hashes.json: detailed identities, constraints and checks.
- Read-only frozen verification: python work/donkey_feedback_native_001/verify.py
- Clean additional build: python work/donkey_feedback_native_001/pipeline.py --selection work/donkey_feedback_native_001/selection.json --output repeat_NEW (new nonexistent child directory only).

Reconstruction supplement is create-only and has already run; do not rerun it into occupied output files. setup.py is the recorded create-only bootstrap, not a normal verification command.

## Remaining gates and integration warning

Separate technical review PENDING. Human wording/presentation approval PENDING. Runtime NOT_RUN. No UI, input, focus, xemu, live HDD/EEPROM, uploads or paused-title access. No ISO or XBE created or modified. This component must be combined with the separate shared LIFE UP component by disjoint native/block writes against current011. Never replace one whole011-based candidate container with the other, which would silently drop a component. Source-first cumulative integration, independent verification and later authorized runtime remain separate steps.
'''
(O/'REPORT.md').write_text(report,'utf8')
manifest={'classification':'NON_DISTRIBUTABLE_DEVELOPMENT','runtime':'NOT_RUN','human_approved':False,'independent_review':'PENDING','literal':'\ubc14\ubcf4!','baseline_iso_sha256':s['current011_iso_sha256_before_after'],'baseline_group_sha256':s['baseline_group_sha256'],'native_sha256':s['native_sha256'],'txd_sha256':r['txd_sha256'],'jam_sha256':r['jam_sha256'],'changed_blocks':270,'changed_bytes':3741,'siblings_exact011':72,'protected_blocks':224,'negative_controls':len(r['negative_rejections'])+5,'artifact_paths':{n:str((O/n).resolve()) for n in ['hud_donkey.native','candidate_001/global_en.txd','candidate_001/global_en.group','candidate_001/write_plan.json','comparison_native.png','REPORT.md']}}
(O/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n','utf8')
(O/'final_hashes.json').write_text(json.dumps({str(p.relative_to(O)):H(p) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='final_hashes.json'},indent=2)+'\n','utf8')
print(json.dumps(manifest,ensure_ascii=True))
