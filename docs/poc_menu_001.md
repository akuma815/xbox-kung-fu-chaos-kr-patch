# UI63 development ISO 001

## Result and scope

Saved image: build/poc_menu_001/KungFuChaos_UI63_Dev_001.iso

SHA-256: 26d8ab0d0c92551fc89bbc9628a0051e9108918a041ae48dadb7631252e69f7a

Size: 3,482,789,888 bytes / 1,700,581 sectors. Status: PASS_STATIC_ONLY_NON_DISTRIBUTABLE.

This is a local, non-distributable engineering image, not a release candidate, confirmed working patch or replacement runtime baseline. It makes no bootability or loader compatibility claim. The existing one-glyph PoC is immutable. No emulator, game, window, focus, input or UI operation was performed.

Exactly 63 identity-bound, unapproved draft selections are carried forward: 21 title/menu, 14 battle-flow and 28 settings. Six storage-warning drafts and Korean title-video work are excluded. Input approval fields are unchanged. Wording bindings, input hashes and independent resource audit identity are in build/poc_menu_001/verification.json.

## Write contract

The immutable original ISO is copied, the independently verified global_en.group appended, and only its original XDVDFS directory start-sector/byte-size pair changed. Original group storage remains byte-identical and inert under this mapping. No XBE, title video, audio, other file or unknown metadata is edited.

- Original bytes: 3,478,323,200; sectors: 1,698,400.
- Original SHA-256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.
- Original group: sector 112,355; byte offset 230,103,040; size 2,115,584.
- Directory entry offset: 547,196. Only bytes [547,200,547,208) are writable, as two little-endian unsigned 32-bit values.
- Original field bytes: e3b6010000482000. New bytes: 60ea190000284400. Five of the permitted eight bytes actually change.
- New group: sector 1,698,400; byte offset 3,478,323,200; size 4,466,688; exactly 2,181 sectors, no padding.
- Group SHA-256: e31b4df94f76a67ce9a8171af00573086124dca92cbc613537316fb4bfc7d681.

Protected ranges [0,547,200) and [547,208,3,478,323,200) cover every remaining original byte. expected_writes.json records the one field-pair write and complete append. There are no overlapping writers or unaccounted output bytes.

## Static evidence and media geometry caveat

The established survey_disc.py validates the complete original SHA-256 and walks the source XDVDFS. A separate iterative parser in build_ui_trial_iso.py independently reads source and output. Both source parses agree on every entry. Actual XDVDFS magic, root sector 264/root size 10,308, absolute 2,048-byte sector addressing, bounded nonoverlapping file/directory extents and target entry identity are checked. Output retains all 400 files and 23 directories.

The ancillary ISO9660 PVD at byte 32,768 has a zero 34-byte root record, so there is no populated competing ISO9660 root tree in this source. Its matching little/big-endian volume-length fields at bytes 32,848 and 32,852 retain 1,698,400 sectors. They are not changed. The appended byte interval [3,478,323,200,3,482,789,888), or sectors [1,698,400,1,700,581), lies beyond that preserved PVD length. No XDVDFS volume-length field has been adopted by this build; unproved global fields are not guessed or normalized. Acceptance of the enlarged physical image with this original PVD length by the real media/loader path remains unverified. A structurally readable XDVDFS tree does not prove an emulator or console will boot or load it.

## Reproducibility and checks

Run from the project root with Python 3.12:

    python -B -m unittest discover -s workspace/tests -p test_ui_trial_iso.py -v
    python -B workspace/scripts/build_ui_trial_iso.py --output-dir build/poc_menu_001_rebuild

The default output is build/poc_menu_001. Every existing destination is refused, including identical artifacts. Use a fresh direct child of build/ for reproduction. Source path comes from existing local configuration or --source. Configuration and source profile are unchanged.

Before writing, the builder requires the independent resource PASS_STATIC_ONLY report, pinned resource identity, development-only policy and every resource provenance hash. It validates original image identity, geometry, independent parse agreement, original field bytes and original group identity. Free space was 799,786,741,760 bytes; required space including a 16 MiB reserve was 3,499,567,104 bytes.

The complete source is hashed while copying. A separate final readback compares all 3,478,323,200 original-prefix bytes to the exact expected result, plus all 4,466,688 appended bytes. Truncation, protected mutations and extra tails fail. This is not sampling. All output directory entries are independently reparsed and compared. All 399 unchanged files pass direct byte comparison and SHA-256 hashing on both sides. The replacement equals the exact verified resource. Old group storage is preserved by full-prefix comparison.

The verified final filename is assigned only after all checks pass. A failure retains at most an explicitly named .partial diagnostic image. NON_DISTRIBUTABLE.txt accompanies the result; no distribution patch is emitted. The producer script hash, complete file hashes, geometry, input identities, wording bindings and caveats are saved in verification.json.

Fifteen synthetic tests passed. They cover valid writes, split chunks, expected-source mismatch, size mismatch, complete-prefix validation, protected mutation, append mutation, unexplained tail, truncation, bounds, collision, valid parser input, extent bounds, overlap and invalid tree pointers. The log is build/poc_menu_001/test_results.txt. These tests establish implementation contracts; current-image evidence is separate.

## Unresolved gates

Media geometry and appended XDVDFS loading remain unproved. JAM relocation, stale/hardcoded references, allocation capacity and residency are also unproved. ORNATE is 512x1024 and SIMPLE 512x512; their actual texture upload, size acceptance, rendering, filtering and baseline remain untested. The conditional SIMPLE lock-key route remains unresolved. Wrapping, clipping, state transitions, interaction and gameplay are untested. Wording and font design need human review. System/numbers fonts are unchanged. No prior runtime result is transferred to this different artifact.

All release/distribution claims are withheld. This result freezes a traceable static development artifact for later explicitly permitted runtime work.
