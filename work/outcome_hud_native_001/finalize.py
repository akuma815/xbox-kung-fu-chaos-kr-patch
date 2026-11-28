import sys,json,struct
sys.dont_write_bytecode=True
import pipeline as p
O=p.O;D=O/'candidate_003';t=(D/'global_en.txd').read_bytes();ns=p.natives(t)
for n in p.N:
 a,z=ns[n];p.save(D/(n+'.native'),t[a:z])
r=json.loads((O/'review_v3.json').read_text('utf8'));v=json.loads((D/'verification.json').read_text('utf8'));c=json.loads((O/'compositions_v3.json').read_text('utf8'))
report='''# Outcome HUD native development candidate 003

Use candidate_003 only. Candidate_001 and candidate_002 are rejected/superseded diagnostic evidence, not merge inputs.

## Result

Eleven selected Galmuri outcome assets replace exactly eleven original English natives in named ISO009 global_en.txd/global_en.group. No ISO was created or modified. There were no UI, process, emulator, live HDD, EEPROM, XBE, wording, font, style or placement changes.

The exact source-snapped masks, clean reference rule, all font/art/source/wording/plan hashes and per-line gradient selection for three two-line assets were frozen in selection.json before native encoding. Other eight use the existing baseline Galmuri glyph PNGs. This is technical development adoption, not human presentation approval or release eligibility.

## Preservation and verification

- Actual ISO009 global_en.group was freshly resolved by filesystem name; embedded TXD equals the pinned current009 baseline. German/French archives equal extracted originals.
- Retained-native-block noop_003 has zero changed bytes or writes. No claim of lossless lossy re-encoding.
- Candidate retains all 62 other natives, including previous HUD16, locked label, fonts and five movie-grade assets, byte-for-byte.
- Complete 92-byte native headers, single mip, BC3 format15, dimensions, all chunks, dictionary metadata, JAM members and padding remain exact.
- Write plan validates every expected source block before any writes and rejects stale/overlapping/unlisted writes. Full inverse restores complete009 TXD/group exactly.
- 96 negative mutation checks pass, including every target header/protected region and all62 siblings, stale source/art/wording/recipe, overlap and container changes.
- Independent pure-Python BC3 decode and Pillow agree within one channel unit. Exact protected hidden RGBA, selected-art nonzero alpha support/bbox and opaque input alpha values are preserved. No source-English alpha survives outside editable masks.
- Encoder uses BC3 always-four-color interpolation. Initial first-fit loss of10 fringe support pixels was rejected. Nearest-positive-only replacement was also rejected for isolated excessive alpha error. Candidate003 refits alpha endpoints under support and0/255 constraints. Fixed artwork is unchanged.
- Repeated encoding is byte-identical. build_checked.py is the development build entry point and enforces protected RGBA, exact nonzero support, source opaque values and a24-channel-unit alpha-error ceiling before output creation. verify.py checks the persisted result independently of its PNG previews.

## Visual and consumer evidence

comparison_v3_native/base/base75/opening_half.png show source, selected art and independently decoded BC3 on dark/gray/light backgrounds. consumer_scales_review_v3.png is a compact decoded-only comparison. Full native and base/75%/opening-half images were inspected across all11; red failure/requirement, green success/completion and gold ending are retained. Boss completed notice is512x64 native to384x48 base; further75% gives288x36; half gives192x24. Opening half means half the base dimensions, not half the animation duration, and is not the smallest opening scale. The original animation starts at1/6. Banners soften at small scale; actual background, filtering, blending and timing remain runtime gates.

PASS12/13 use exactly the same fe_pass native (shared_PASS12_PASS13_v3.png), while event identities/animations remain distinct.

Five *_source_vs_candidate_v3.png comparisons use unchanged final grade natives decoded from009, source centers and actual base geometry. Under the conditional simultaneous-full-display assumption, door/lives overlap is10132 source vs7764 candidate pixels and door/boss overlap22042 vs15910. These are static diagnostics, not proof of an actual gameplay defect. Dispatch coexistence ages, GPU order and final display remain unresolved. No silent repositioning occurred. Tested PASS/grade and boss-completed/PASS/grade combinations have zero alpha overlap.

Runtime NOT_RUN. Human art approval PENDING. Do not claim production completion, gameplay pass or release readiness. This group is009+outcome11 only, not action14. Later disjoint merge must prove combined write sets and baseline identity before any ISO build.

## Reproduction and artifacts

Run python -B build_checked.py <new_child_directory> for a create-only checked build. Run python -B verify.py for frozen-artifact verification. The selected payloads are candidate_003/*.bc3; complete native structures are candidate_003/*.native. candidate_003/write_plan.json contains exact reversible block writes. Source-containing TXD/group/native outputs are private development artifacts and not a distributable patch.

'''
report+='TXD SHA256: '+v['txd_sha256']+'\n\nGroup SHA256: '+v['jam_sha256']+'\n\nChanged blocks: '+str(v['changed_blocks'])+'; changed bytes: '+str(v['changed_bytes'])+'\n\n'
report+='## Per-asset quantization\n\n|Asset|Max alpha error|Mean visible premultiplied RGB error|\n|---|---:|---:|\n'
for n,m in r['metrics'].items():report+=f"|{n}|{m['alpha_max_error']:.0f}|{m['visible_premultiplied_rgb_mean_error']:.4f}|\n"
p.save(O/'FINAL_REPORT.md',report.encode('utf8'))
p.js(O/'final_hashes.json',{str(x.relative_to(O)):p.H(x.read_bytes()) for x in sorted(O.rglob('*')) if x.is_file() and x.name!='final_hashes.json'})
print(v['txd_sha256'],v['jam_sha256'],len(r['negative_rejections']))
