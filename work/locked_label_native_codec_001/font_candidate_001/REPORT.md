# Reviewed font-label native development candidate 001

## Result

PASS for isolated native conversion and producer-side complete-container protection. Actual native-size dark preview reads 잠김 clearly; the prepared artwork and final native decode appear identical in the three-row comparison. This is not human selection, independent final-container approval or runtime proof.

Input: work/locked_label_font_001/fe_locked_ko.png, SHA-256 e74700bef574487a2cf17355de7396fb0245eac6c07ed99ae8339cf08b3a2b21. This is the newly rendered Galmuri11 v2.403 development input supplied and reviewed by the parent, not either rejected generated image. Native 128x32 straight RGBA; no resize/contain/crop/threshold/painting. Alpha bounds [41,4,87,28). Pre-restoration nonzero-alpha spill count is zero. Exact protected source RGBA was restored only after this check.

The write plan was registered before final container buffers/files. Two independent executions of encoding in memory produced the identical plan and payload. Candidate artifacts were written create-only and read back for final verification. Dictionary007/resource006 immutable baselines were re-read and their pinned hashes checked again after output.

## Metrics

- Changed BC3 blocks: 156, all within adopted [12,4,116,28).
- Changed final JAM bytes: 2048, exactly the registered changed block bytes.
- Protected BC3 blocks: 100, native bytes and independently decoded RGBA exact.
- All non-target TXD bytes, all other JAM members, headers and padding: exact baseline.
- Alpha error versus prepared native artwork: maximum 0, mean 0.
- Black, dark gray (24) and white composites: maximum/mean error 0.
- Independent reference vs Pillow decode: maximum channel difference 0.
- Native alpha bounds: [41,4,87,28); values 0,180,181,255.
- Actual current-baseline no-op comparison: zero blocks/bytes changed, exact dictionary007/resource006 identities.

All 156 allowed blocks differ because the old lettering and permitted hidden RGB are replaced across the adopted editable area. No protected block is recompressed. Hidden RGB in transparent edited pixels is not a preservation claim; visible compositing is exact in this candidate.

## Artifacts

- global_en.txd, 3607720 bytes, SHA-256 d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9.
- global_en.group, 3934208 bytes, SHA-256 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8.
- fe_locked.bc3, 4096 bytes, SHA-256 517cfb5f717d58f461ce22c1f6cb9b8eadd938de6402c32af17dd305c2bea2c5.
- fe_locked_native.png: raw independent RGBA decode, SHA-256 456364a7ca467afc103b60e89ca98572a9910c2091f0436fd06de666fd175b6d.
- fe_locked_native_dark.png: native-size technical composite on RGB24, SHA-256 c3021e5499f71be6fec3e463d825d1614fd8539c270ac5b3c2b9398a7f1a4151.
- fe_locked_native_black.png and fe_locked_native_white.png: additional technical backgrounds. The white text vanishes against white, as expected; this is not a contrast approval for unknown game backgrounds.
- comparison_source_art_native_dark.png: top original LOCKED, middle prepared artwork, bottom native decode; each row remains actual128x32.
- write_plan.json: immutable-source identities, policy/art hashes, exact before/after block writes and implementation hashes.
- verification.json and manifest.json: final persisted evidence, metrics and artifact identities.

## Reproduction and limits

Producer: ../build_reviewed_font_candidate.py. It refuses to overwrite this output directory. Read-only verification can call prepare_current_candidate.verify_final on these exact TXD/JAM/plan files. Independent verification should use its own parser and compare against current dictionary007/resource006, not original English dictionary/container.

No ISO007 was created; ISO006 remains fixed. Original game, dictionary007 and resource006 were not changed. No files were uploaded. Remaining gates: independent final native/container review and human selection, followed by separately authorized product integration and non-interfering runtime/consumer verification. Initial sprite white/numeric blend defaults do not establish every effective blend/tint state or background.
