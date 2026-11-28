# Independent ISO016 artifact verification

## Result

PASS_STATIC_DEVELOPMENT_ONLY. This is a controlled comparison-test development image, not a release candidate or a confirmed repair of the reported movie corruption.

- Artifact: build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso
- Bytes: 3,486,906,368.
- SHA-256: 9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf.
- Original source: 3,478,323,200 bytes, SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.
- Retained diagnostic ISO015: 3,494,893,568 bytes, SHA-256 bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c. Its user-reported movie corruption remains open.

## Independent procedure

New verify.py implements interval-based full composition and inverse checks and a new iterative XDVDFS parser. No producer verification code, frozen parser, or historical verifier main function was imported or executed. Expected non-video writes/assets come from the sealed, independently checked original-to015 graph. That historical provenance is explicitly reused; it is not described as newly rerunning comparisons against deleted images. The original and final016 are read directly for all composition checks. Actual retained015 is read separately for fresh metadata and complete logical-file comparison, never used as construction input.

Every one of the 5,781 fixed-prefix writes was checked for source preimage, final bytes, single ownership, bounds and protected-range exclusion. Every byte in the complementary source ranges was compared directly. Every append was checked for exact content, contiguous location and length. Inverse hashing reconstructs the exact original SHA-256. Forward hashing matches the completed016 identity. Only the introductory movie directory sector/size fields, new movie payload and its padding differ from the frozen015 graph. The two pre-existing appended groups are exact.

Fresh parses of original,015 and016 find all 423 entries: 400 files and23 directories. The new parser validates both volume signatures, directory node bounds, ordering, cycles and node ownership; rounded file/directory allocations are in bounds and disjoint. All metadata except the introductory movie reference is unchanged from015. Re-extraction hashes every byte of every file:399 files are identical to015, and only video/nc_intro_en.wmv changes. Nine files differ from original, matching the inherited cumulative scope.

global_en.group strings.inf is byte-identical to015. All1,115 stable keys remain;1,014 values differ from original and101 remain held. Complete file identity preserves the existing fonts,HUD,graphics,code and other assets, rather than relying on selected spot checks.

The original movie allocation including sector slack at [3472615424,3478065152) is untouched. ISO9660 descriptors and XDVDFS volume descriptor remain source-identical. Ancillary PVD has original empty path/root metadata and original volume-sector count in both byte orders; this intentionally retained source geometry is not a normalized optical filesystem claim. The relocated movie starts at3482644480, has4,261,025 bytes, and is followed by863 zero padding bytes. EOF is exactly3486906368.

## Media evidence binding and limits

Fresh re-extraction is saved as reextracted_nc_intro_en.wmv. Its SHA-256 is68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d, exactly the previously independently audited tail7 payload. The media audit manifest hash is0c70b8220b06ae86806ce37e726a17353c0dc39679091aa5f456fdd6b0e13845, and all manifest files and104 original media-audit pins were checked. This verification binds that existing media result to the actual final ISO; it did not rerun the encoder, decoder or visual review.

The media evidence establishes562 video packets,555 real decoded pictures and seven terminal all-skip packets at positions686..692. There are131 omitted middle duplicate positions and693 approved presentation positions conditional on picture holding. This does not claim693 physical decoded frames. Original WMA/PCM identity and all nine approved caption wording/timing selections transfer through exact payload identity.

Native corruption repair, middle holds, terminal all-skip behavior, exact EOF/blanktail timing, complete audio drain, automatic return, skip and re-entry remain NOT_RUN and unproved. The user's quality approval is not inferred from static success.

## Preservation, controls and evidence

5,902 nonretired dependencies were pinned before and after the verification; both inventories match. The final producer package was separately checked against freeze SHA-256 b3c0ec40d9473da8ce021ca8341962f9264410e09261094292ef7ff8ed41654c and rechecked. All15 explicitly retired ISO paths remained absent, with comparisons marked NOT_RERUN. No deleted ISO was regenerated.

Five negative controls exercised the new parser with in-memory overlays: corrupt signature, out-of-bounds extent, overlapping extent, directory cycle, and truncated movie extent. All were rejected. The valid final ISO was accepted by the same parser. Overlays never changed an image on disk.

Evidence: completed_identity.json, verify.py, verification.json, pins_before.json, pins_after.json, negative_and_seal_checks.py, negative_checks.json and producer_seal_checked.json. PACKAGE_FREEZE.json seals this report and the review outputs.

All new files are confined to this verification directory. No UI, emulator, playback, HDD,EEPROM,save,settings,install,upload or prior-file mutation was performed. Source and retained015 hashes were verified unchanged. The active save disk was not accessed.
