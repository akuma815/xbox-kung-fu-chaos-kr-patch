# Independent LOCKED BC3 review 001

Status: codec and container-verifier development checks PASS. Actual artwork/native candidate is pending. No runtime or release claim.

Read-only checks confirm the pinned dictionary007 (3607720 bytes) and resource006 (3934208 bytes) identities, unique named fe_locked payload, exact baseline member containment and no-op. The payload is found by structure at dictionary offset 884240 and dictionary member by JAM metadata at 4096; these are observed offsets, not lookup constants. Existing expanded fonts and text are covered by exact whole-container comparison.

Independent additions:
- Six scalar exhaustive 65536-pair alpha searches agree with producer optimum and lexicographic tie rule, including all-zero/all-opaque, extrema, near-extrema, ramp and seeded random cases.
- 24 seeded random RGBA blocks preserve alpha 0/255, emit c0>c1 and remain byte-identical when hidden RGB changes.
- A one-block edit is made only in memory and checked through a newly written independent TXD/JAM parser and whole-container Expected Writes reconstruction.
- Eight rejection controls cover protected block, dictionary header, group padding, missing writes, duplicate writers, stale before bytes, wrong offsets and replacing the expanded dictionary with the original.
- Producer test_codec.py was rerun read-only with bytecode writing disabled and passed its reported cases.

Numerical review: RGB distances fit signed int32, weighted sums are int64, alpha squared errors are int32 and aggregate penalized costs are int64. Alpha index packing is little endian. Color indices are four-entry BC3 regardless of endpoint order. The existing independent standards-correct decoder is used, not texture2ddecoder. Producer emitted c0>c1 also avoids the known third-party decoder bug.

Limits: weighted color fitting is heuristic and uses input alpha weights, not a joint optimal fit to quantized alpha and composite error. This is not a correctness blocker, but actual-art black/white composites, fine strokes and native-size readability must be reviewed. LANCZOS may create low-alpha ringing and slight near-zero numerical differences; alpha outside the accepted envelope must reject before protected pixels are restored. Source alpha convention/effective GPU blend and runtime reachability remain unproven.

Reproduction: python -B work/locked_label_independent_verify_001/verify.py
Candidate mode additionally takes --txd PATH --group PATH --writes PATH. Writes must be a JSON array of block, offset, before_hex, after_hex records. All candidates are opened read-only. Verification covers exact final source/protected/decoded/container writes against current pinned baselines. Reports to stdout only; no asset-writing route.

The explicitly named 3:1 full-canvas contain resize update is pending separate review. Strict 4:1 path is not assumed to authorize it. Actual artwork and final saved candidate paths are pending.

## Final preparation review: contain and persisted no-op

Independent verify_contain_noop.py PASS; evidence is contain_noop_report.json. The actual folder is current_baseline_noop_002 (underscores).

The explicit contain route accepts only exact 3:1 input, resizes the entire canvas uniformly to 96x32 and places it at (16,0) in 128x32 with 16 transparent columns per side. Native 96x32 random RGBA survives at every coordinate exactly. Code inspection confirms no crop, bounding-box selection, stretch, threshold or repaint. Float premultiplied filtering is followed by one unpremultiplication; hidden RGB cannot bleed into filtered visible color. Normal byte quantization can round sub-half-unit alpha to zero, but there is no separate alpha cleanup threshold.

Independent alpha=1 tests cover six protected positions including all four input corners, and all reject before source restoration. Constant high-resolution alpha=1 remains alpha=1 after resize and safe interior alpha=1 survives preparation. Opaque full-canvas input retains complete output coverage. Protected source RGBA is exactly restored only after the transformed-art spill check succeeds. This proves the implemented transformed-canvas gate, not that every tiny high-resolution source speck remains visible after reduction.

Both persisted current_baseline_noop_002 files were independently opened, parsed and compared with pinned dictionary007/resource006: complete byte equality, zero Expected Writes, zero changed blocks/bytes. Producer verify_final also passes on the actual persisted files and current code hashes. No artwork has been encoded or selected. Both generated candidates are rejected per parent direction.

Ready: deterministic BC3 conversion, explicit layout policy, transparent-envelope gate, current-baseline named placement, exact no-op and whole-container verification. Pending: user decision on font-rendered typography, approved artwork/identity, actual encoded small-size/composite review, source-to-runtime consumer/blend evidence and separately authorized product/runtime work. No new ISO and no release eligibility.

Review-process exception: invoking the producer test_resize_policy.py rewrote its existing resize_policy_report.json because that runner has an unconditional report writer. The emitted content matched the previously read report; pre-run raw bytes were not retained for an exact before/after hash assertion. Parent was notified. No code, source assets, persisted candidate binaries or ISO were modified. Subsequent independent checks are read-only for producer files and assets and write only reviewer evidence here.

## Final selected font candidate review (supersedes pending-art status above)

PASS: font_candidate_001 is independently verified as an isolated static development candidate. The parent directed direct font typography and selected the pinned native-size Galmuri11 artwork; contain remains unused. The font artwork was reproduced byte-exactly in memory, and its actual native output has now been examined.

Final evidence: final_font_report.json SHA-256 25825319e97ec96ddf1e0a8a0cef146e5e3aad2f13050968abf6a6b9263a92a1. Reproduce read-only with python -B work/locked_label_independent_verify_001/verify_final_font.py. The verifier writes only stdout; the report is captured in this reviewer folder.

Pinned candidate TXD: d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9.
Pinned candidate JAM: 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8.
Pinned write_plan.json: c2f18f17c41f4e5b8cdc167f3fa1d521548c316d37272393a043fcd17b2c9b90.
Pinned payload: 517cfb5f717d58f461ce22c1f6cb9b8eadd938de6402c32af17dd305c2bea2c5.

Exactly 156 allowed blocks and 2048 bytes differ from dictionary007/resource006. All 100 protected blocks and their decoded RGBA remain exact. Every other TXD/JAM byte, including expanded fonts, text, sibling textures/members, headers and padding, remains exact. The independently parsed target is still dictionary payload 884240, JAM member 4096; final placement must always be parsed rather than inferred from these observations.

The independently decoded native alpha equals the artwork exactly, with bounds [41,4,87,28). Visible RGB is exact, and composites on black, dark 24 and white have zero error. Hidden transparent RGB is not required to equal the all-white source artwork. Pillow and the standards-correct independent decoder agree exactly. Raw BC3 and PNG link exactly to the actual TXD payload. Each saved preview and each source/art/native comparison row was independently reconstructed and matched. Repeated in-memory encoding reproduces the payload and write records exactly. Viewed native-size comparison reads the intended Korean word with matching artwork/native shape and no apparent clipping.

Ready for later explicitly scoped batch integration using this immutable candidate identity and the current baseline. Still pending: final product Expected Writes/ISO placement and verification, actual game blend/consumer reachability, runtime visual and interaction testing, and release decision. No ISO was created or modified, no upload, and no runtime claim.
