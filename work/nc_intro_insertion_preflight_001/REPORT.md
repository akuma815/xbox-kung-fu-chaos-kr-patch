# nc_intro bounded insertion preflight

## Result
PASS for the source-first diagnostic insertion reference design. No ISO was created or modified. This closes the previously open secondary-filesystem and game filename/size-reference questions for an in-place, shorter nc_intro replacement. It does not adopt the media quality, establish Xbox decoder compatibility, or authorize release/runtime activity.

## Actual source filesystem
The entire immutable original ISO was hashed during the read-only streaming pass: 3,478,323,200 bytes, SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.

The source ISO9660 descriptor sequence is primary descriptor at sector16 (0x8000), then descriptor terminator at sector17. There is no supplementary/enhanced descriptor in this sequence. PVD root-directory record bytes156..189 are all zero, and path-table size/location fields132..155 are all zero. Both endian volume-space values equal1698400 sectors, the original image length. Sectors18..31 are zero. Thus this revision has an ancillary PVD but no populated ISO9660 directory/path-table reference to update. This is actual header evidence, not an inference from XDVDFS alone. Descriptor bytes/hashes are retained in descriptor_bytes.json and evidence.json. Preserve the descriptor exactly; existing cumulative011 append geometry limitations remain unchanged.

The nc_intro XDVDFS node was freshly reread at3292424584: sector1695613, original size5448871. The earlier independent full walk (work/nc_intro_blacktail_independent_001/REPORT.md and evidence.json) enumerated423 entries, exactly one using this extent, and no overlap; it is reused against the freshly verified exact original hash. Source video bytes were freshly hashed to4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91.

## Actual loader references
See loader/REPORT.md and loader/evidence.json for instruction bytes, coordinates, complete decoded spans, and unchanged011 code checks. The established VIDEO route constructs a language-suffixed WMV filename. Decoder initialization opens that filename through the file wrapper and kernel import, queries its file size, and stores the result in its reader. The reader compares offset/count with that dynamic file size and reads using the opened handle. This path does not require rewriting an nc_intro-specific absolute location or cached original size. The filesystem length change supplies the new boundary. This is a bounded positive consumer trace, not an unbounded claim that every arbitrary integer/address in the game was audited.

## Exact proposed source-first construction
proposed_insertion_plan.json is the machine-readable proposed plan, not an executed build.

Replay all2297 original-prefix writers and both append payloads from the frozen011 expected_writes.json (SHA-256 39c3e623815ace83b0933634e328ea6c68f139badca9224b13c3a0a21895290f). Every expected original byte was checked, all writers were checked for disjoint bounds, and a read-only virtual reconstruction exactly reproduced011 SHA-256 5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56. Append payloads were independently hash-checked; their paths and exact ranges are in the plan.

Add exactly these two disjoint writes:
- [3292424592,3292424596): original a7245300 -> cd454200, the32-bit little-endian XDVDFS length5448871 ->4343245.
- [3472615424,3476958669): candidate_blacktail.wmv, SHA-256 5e7f3c46b2d615fecb1654f898bbfb7bc0fc810388616a2a715921baea8bc7ba. Expected original bytes over this exact prefix hash to b45749e2a3a85969ae2e0290d72bd55fdabd0bd8f294ee297c1b6e1492fb837c.

Keep sector1695613 and the remainder of the directory node unchanged. Preserve old file tail [3476958669,3478064295) and allocation slack [3478064295,3478065152) byte-for-byte. Do not zero, pad, relocate, or reclaim them. Candidate4343245 bytes fits2121 sectors inside old2661-sector allocation. The plan lists the full complement of all original-prefix writers as protected ranges. Existing011 append payloads also remain exact. All unrelated source media, title assets and all011 changes remain unchanged.

The complete virtual proposed stream, including unchanged011 appends, is3,482,644,480 bytes and SHA-256 96df8781b19690f68dfe736adbd5ccfabddae728daca5f8f7e2d41fca5a893c3. This hash was computed without writing an ISO. A future authorized build must enforce source/payload pins, exact before bytes, full final stream comparison, independent directory reparse/extraction by the new length, unchanged non-target entries/files, protected-range comparison and cumulative011 preservation. Expected final hashes are not substitutes for independent final readback.

## Scope and remaining gates
Reference preflight is complete for a diagnostic build. No actual insertion, current-selection change, runtime, emulator/UI/input/focus operation, live HDD/EEPROM access, upload or title-asset operation occurred. Only this new directory was written. No access denial or uncertain external action occurred. An initial report-JSON read used the wrong local text encoding; it was corrected to UTF-8 before the successful evidence run.

Standalone evidence remains limited: first546 candidate frames match the frozen recompressed baseline, not lossless original pixels; the caption 라이트! at[1,3) seconds is artificial and not dialogue alignment. The147 new black frames and preserved audio do not prove game wall-clock completion/audio drain. Actual WMV2/ASF decoder acceptance, late audio, natural transition, skip/re-entry and unaffected routes still need a separately authorized integrated runtime test. Human re-encoding quality/scope choice remains open.

Reproduce filesystem/source/virtual-stream evidence with python -B work/nc_intro_insertion_preflight_001/preflight.py; it only rewrites evidence inside this directory. make_plan.py emits the proposed plan only. Loader evidence has its own collector. artifact_manifest.json pins the final deliverables.
