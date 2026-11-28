# Loading-logo native preparation 001

Installed tools suffice; no software was installed. Python 3.12.10, Pillow 12.3.0 and texture2ddecoder 1.0.6 are pinned in codec_probe.json, including binary/module hashes. Eight opaque RGB-cube solids encode/decode exactly; mixed-color gradient encode is deterministic and independent decoders agree exactly on this fixture. General BC3 conversion is lossy and still needs native visual review.

build_native_candidate.py requires an inspected input path and exact SHA-256, and a new output directory beneath this isolated work directory. It rejects nonsquare, undersized, animated or transparent input rather than cropping, stretching or guessing a backdrop. Full-square LANCZOS reduction to 256 preserves composition; no creative redraw. Source TM/bar/lower area are restored through the adopted block mask. Entire protected BC3 blocks remain original bytes, and protected decoded pixels are checked. Exact native metadata, archive size, all other textures and source padding remain unchanged. Expected Writes explain every changed block against immutable source. No ISO is written.

Output preview stages distinguish full resized candidate, protected composite, and decoded native pixels. All are technical conversions of imagegen artwork, not newly authored art. Review all three and reject visible clipping, duplicate marks, layout failures or codec degradation before selection. A rejected creative input is not repaired by repainting.

Candidate01 was reported rejected by parent: imagegen moved TM and bar into editable area; native pipeline never processed it. Awaiting revision02 (logo only, black background) and visual review. No TXD/JAM or candidate image outputs have been created by this stage.

consumer_links.json records 10 exact native ranges tied to the original XBE hash: loader request/list construction and language suffix format, resident named-texture lookup, sprite creation, loading loop virtual draw and destroy/unload. Background at object+0x34 calls vtable+8 at 0x1a1576, resolving to sprite draw 0x38a70. Separate load_bar at +0x38 is drawn later. Full GPU upload/submission, all calling states, actual locale/residency and runtime behavior remain unverified.

Workflow revision002 in loading_logo_patch_001 eliminates competing mask defaults: source verifier writes raw evidence only; finalizer owns adopted policy; validator and native converter reject stale policy and block sets. Superseded scripts/report/manifest are retained with hashes. Run raw source proof, policy finalization, then native validator self-test in that order. Regenerating raw evidence alone cannot overwrite adopted policy.

Prepared invocation after revision02 review:
python work/loading_logo_native_001/build_native_candidate.py --input INPUT --input-sha256 VERIFIED_SHA --output work/loading_logo_native_001/candidate_002

This is isolated development engineering, not product selection, release approval or runtime proof.
