import sys,json,hashlib
sys.dont_write_bytecode=True
from pathlib import Path
import pipeline as p
O=p.O
for n in ['global_en.txd','global_en.group','write_plan.json']:
 assert (O/'candidate_001'/n).read_bytes()==(O/'reproducibility_001'/n).read_bytes()
p.check_selection(json.loads((O/'selection.json').read_text('utf8')))
(O/'FINAL_REPORT.md').write_text('''# Combo / score / kill native development candidate 001

Six fixed Galmuri replacements, current009 plus six only. Source KO remains byte-identical, not translated. Exact phrases: 최근 콤보; 너무 느려!; 버튼 실수!; 점; 킬; 슈퍼 킬!!!. Heading and errors retain the frozen two-line layout. No other family is merged into the binary. No ISO, XBE, runtime, live HDD, EEPROM, controller, UI or cloud changes were made.

## Technical result
- Retained-block no-op reproduces current009 TXD/JAM exactly. Candidate changes 1,575 blocks / 20,859 bytes under an exact byte allowlist. Full inverse restores current009. Persisted output is reread and validated; an independent second build matches the TXD, JAM and write plan byte-for-byte.
- All 67 sibling natives, including whole KO, and every target header, dimensions, mip count, protected block and protected decoded hidden RGBA remain exact. JAM tables, other 57 members, padding and chunk boundaries are unchanged. The actual named ISO009 source group extent was checked read-only, together with original locale siblings.
- All six preserve exact zero/nonzero alpha support and all input opaque pixels. Five alpha planes are exact; heading alpha maximum error is 19/255, without support loss. Visible premultiplied RGB MAE ranges 0.895–4.947/255, highest for tiny red heading. Individual fidelity metrics and dark/gray/light composites are retained.
- Canonical BC3 always uses four RGB colors, including c0<=c1. An explicit selector-3 witness and independent Pillow DXT5 decoding agree within one RGB unit. Support-preserving endpoint fitting is the outcome003 method, independently checked on these six dimensions.
- 91 mutation controls reject stale sources, duplicated writes, altered wording/art/font pins, wrong writers, target headers, protected blocks, every sibling, JAM metadata and truncation. No-op cannot masquerade as the candidate.
- 1,042 plan/source/art input pins plus the Galmuri font identity/cmap are frozen in selection.json and checked before/after. No original input was edited.

## Persisted-native visual and composition review
Opened consumer_diagnostics.png and composition_BC3.png. LAST COMBO remains 64×32 native / 96×48 consumer, with two complete lines; the red Korean syllables remain distinct after encoding. TOO SLOW and WRONG BUTTON remain 128×64 native and 67×34 rounded specimens for the approximately 67.2×33.6 descriptor. Their complete two-line syllables and exclamation marks remain visible after BC3. No glyph crop, hidden missing glyph, new shadow or blur treatment was introduced. The 75% 48×24 heading is very small and is stress evidence, not human readability approval. Error stress specimens are 50×26. All font proposal views, including anisotropic terminal views, are decoded from actual persisted payloads as both nearest and bilinear PNGs.

276 Source and 276 BC3 neighbor specimens use exact frozen recipes, action14 BC3 neighbor inputs and protected source digits/punctuation/KO. Source reproduces all 50 recorded numeric/PTS overlap cases exactly. Candidate has zero alpha>=32 overlap cases and zero new or increased pairs. This does not claim the source numeric overlap is a Korean defect or alter token advance, scoring or gameplay. KO and 킬 remain distinct. Two-line sheets retain COUNTER's leading second-line space; the 33px line origin is diagnostic, not a verified engine baseline.

## Artifacts and replay
- candidate_001/global_en.txd and global_en.group: development candidate, no ISO.
- candidate_001/*.native and *.bc3: all six native structs and payloads.
- candidate_001/write_plan.json: immutable before/after block ledger.
- review.json, supplemental_checks.json, candidate_001/verification.json: byte, pixel, mutation and fidelity evidence.
- consumer_diagnostics.png, comparison_*.png, composition_BC3.png, two_line_BC3.png and compositions/: review specimens, not gameplay.
- final_hashes.json: complete final package index, excluding itself and caches.

Use build_checked.py --output NEW_CHILD_NAME to reproduce with alpha/opaque/protected gates before writes; it is create-only. verify.py verifies the persisted candidate and final hash freeze. compositions.py regenerates only this package's composition diagnostics. freeze.py is the initial setup record, not the normal rebuild command. The selected source masks/font/art are technical proposals, not final human approval.

## Open gates
Independent external review, final human wording/style/mask/readability approval, GPU sampling/blend/timing, trigger visibility, storage-to-runtime consumer evidence and integrated-image validation remain open. This is a file-only development candidate, not a release candidate, game-state change or completed gameplay review. No action was denied.
''','utf8')
p.js(O/'final_hashes.json',{str(f.relative_to(O)):p.H(f.read_bytes()) for f in sorted(O.rglob('*')) if f.is_file() and f.name!='final_hashes.json' and '__pycache__' not in str(f)})
print('Frozen',len(json.loads((O/'final_hashes.json').read_text('utf8'))),'files')
