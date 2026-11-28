from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads((O/'composition_repeat_verification.json').read_text('utf8'))
print('all collision totals',sum(c['all_collision_pixels']['1'] for c in r['cases']),sum(c['all_collision_pixels']['32'] for c in r['cases']))
report='''# LIVES-only native development candidate

## Result and artifact
Current artifact: `candidate_002/global_en.group` and `candidate_002/global_en.txd`. Only existing `hud_lives` pixels change against immutable current009. All 72 other natives, including LIFE UP and all life banners, remain byte-identical. No XBE, template, descriptor, advance, native header, allocation or container metadata changes. This is NOT integrated into010 and NOT a human-approved or runtime-approved release.

The selected literal is 목숨, exact existing Galmuri cream glyph pixels from life_hud_font_001. Parent-authored `workspace/text/translation/lives_numeric_suffix_proposal_001.json` is enforced by the selection pin. The historical experimental filename says prefix, but ONLY its artwork is used: `%dl` remains numeric-first, with no space token or 개 counter. No LIFE UP variant is selected.

`candidate_001` was the preliminary result before the explicit parent wording record arrived. It is superseded. Candidate002 binds that record; its native/TXD/JAM bytes are identical to001. Initial selection/pipeline/verifier snapshots are historical provenance, not current entry points.

## Verified scope
- Exactly 170 changed BC3 blocks / 2,227 changed TXD bytes. Edit rectangle [24,0,112,32]. Source envelope, native size128x32, 1 mip, payload4096 unchanged.
- Actual bounded original ISO group read equals extracted source. Source retained-block native/TXD/JAM no-op passes. Actual named009 ISO group extent equals current009 baseline; DE/FR actual extents equal unchanged extracted siblings. Current no-op has zero changed bytes.
- Enforced font SHA/cmap, literal/hash, clean-reference hash, exact artwork pins and transparent-RGBA constraints. No font001 output changed.
- Separate persisted-container decoder agrees with Pillow; protected decoded RGBA includes invisible RGB. Native alpha support and fully opaque pixels preserved; alpha maximum/mean error both0. Visible premultiplied RGB mean error1.44099; visible RGB maximum20 from BC3 quantization.
- Independent full inverse restores009 TXD and JAM. All unexplained differences rejected; all72 sibling native hashes recorded. Headers, JAM members, padding and metadata exact. 81 finite rejection controls pass, including sibling/header/protected blocks, overlap, stale plan, outside block, wrong art/wording, JAM padding and candidate-versus-no-op.
- Repeated plan/encoding is identical, and reapplication equals persisted output bytes. Fresh source/current009 executable reads verify all59 pinned slices; no executable is written.
- 27 encoded-label suffix compositions cover2,9,10,99,100,-1,-10,9999999,-999999 at unit24 and stress32/16. Original digit/minus PNGs are exact pinned source pixels, not a new runtime residency claim. Source width4/width1, advance0.8 and reverse submission modeled; zero label-neighbor collisions at alpha1 and32, and zero total collisions at actual unit24. No added token.

## Visual review and limits
Viewed native source/art/independent-decoded comparisons on dark, gray and light backgrounds, plus every encoded composition at full, half and quarter alpha. The encoded label retains complete 목숨 strokes and source cream treatment; at unit24 the label remains separated from digits by the existing generous transparent gap. Native and stress32 shapes are clear. Stress16 and quarter-alpha samples are small/faint and do not establish gameplay readability. There is no original-English residue in the editable area, clipping or label-digit collision in these bounded models.

These values are finite diagnostic specimens, NOT asserted normal gameplay values or domain coverage. Source signed-int32 reachability and eight-sprite overflow remain unresolved and unchanged. Retaining `%dl` neither fixes nor proves universal memory safety. Integer-rounded image composition is not GPU subpixel sampling, packed tint, source animation, projection, blend/background or runtime evidence. Human layout/artwork approval, source/current residency, actual display and release eligibility remain open. LIFE UP still has its separate shared life/energy branch issue.

## Reproduce / review
From project root: `python -B work/lives_label_native_001/build_checked.py fresh_output_name` creates a new child result with all current selection gates. `python -B work/lives_label_native_001/verify_independent.py` checks candidate002 without rewriting it. `python -B work/lives_label_native_001/compose_final.py` rechecks persisted/repeat bytes and executable pins and reproduces the diagnostics.

Review `independent_review_002.json`, `composition_repeat_verification.json`, `comparison_002_native.png`, `comparison_002_consumer.png`, `comparison_002_stress.png`, and `encoded_suffix_composition_fade.png`. Only this new lives_label_native_001 directory was written. No UI/input, emulator, live disk, EEPROM, upload, active004 or user state was touched. No access denial or operational blocker occurred. Further independent reviewer assessment remains pending.
'''
(O/'FINAL_REPORT.md').write_text(report,'utf8')
files={str(p.relative_to(O)):H(p.read_bytes()) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='final_hashes.json'}
(O/'final_hashes.json').write_text(json.dumps(files,indent=2),'utf8')
print('Final',len(files),'files pinned')
