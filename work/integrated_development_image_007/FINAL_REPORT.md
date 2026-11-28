# ISO007 static development integration

Status: PASS_STATIC_DEVELOPMENT_ONLY. Independent final-product review pending. Runtime NOT_RUN. This is a local non-distributable development image, not release or user final artwork approval.

## Artifact
- build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso
- Size: 3,482,644,480 bytes.
- SHA256: 3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f
- verification.json SHA256: a6099c157b46d15af3244c63860e5ca70ad04ea5545ab8c94476ac191dc3bc87
- expected_writes.json SHA256: 52f6835adb76239906cd3d8869e82a0399a0afe396326dcd88f1645d4c6e8b76
- frozen_pins.json SHA256: 03af6d1f153e7aa20887a969d38e199949a3e52374a3ecab2046b0bba066601a

## Construction and proof
The original ISO is the sole input image copied to the output. Frozen ISO006 prepare/verification gates are called unchanged. The registered prefix modifications, front-end append, XBE bytes and loading-logo modifications are retained. The global append is reconstructed from the original JAM and the selected member replacements, and byte-compared to the independently reviewed locked-label group. No constants or assertions of frozen producers are replaced by ISO007.

The actual ISO006 filesystem locates global_en.group. Its actual JAM table locates global_en.txd and a structured name-based native-texture parser locates fe_locked. The resulting payload address is 3,479,211,536; it was derived, not assumed. Exactly 156 allowed BC3 blocks account for 2,048 changed bytes. All 100 protected blocks and every other texture, member, font, text, header and padding byte remain exact ISO006 bytes.

Complete original-aware comparison includes all prefix bytes, protected spans, both append assets, exact output EOF, all 400 files and 23 directories. Four files differ from the original: default.xbe, front_end_en.group, global_en.group and loader_en.group. The remaining 396 files match. ISO006 filesystem metadata and total size are identical. A second full streaming comparison proves only registered locked-label bytes differ from ISO006. Inverting those changes reproduces every ISO006 byte and its full SHA256 a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b.

Selected input/evidence and code hashes are checked before construction and after final verification. Writes and append derivations are registered before output creation. Output and metadata are create-only; a failed build retains its partial for inspection rather than overwriting or deleting it.

## Fault checks
Valid native candidate accepted. In-memory faults rejected: protected block, texture header, sibling texture, final length, overlapping writers, stale source bytes and non-label ISO delta. No corruption test modified an artifact.

## Scope and remaining work
The selected new asset is source-rendered Galmuri11 잠김. Existing 1,010 selected strings, fonts, front end, spacing +2, XBE and Korean loading logo are retained exactly. No new save alias, LIVES, title video or unselected prose changes. References to loading-only changes in inherited ISO006 limitations describe that predecessor; ISO007 additionally changes fe_locked as explicitly recorded here and in its plan.

No GUI, focus, input, emulator, installation, upload or transfer was used. Original and frozen builds 005/006 and their scripts/metadata were read-only. Target loader acceptance, texture upload/residency, real display/blending, menu transitions and whole-screen presentation remain unverified. Separate independent static review is required next; runtime and human quality approval remain separate.

Recheck without writing artifacts: python -B work/integrated_development_image_007/build.py --verify