# nc_intro file lookup and size consumer preflight

## Result
PASS for the bounded game-level location/size reference question. The existing movie path opens a generated filename through the filesystem, queries that handle's current file size, and bounds decoder reads using that queried size. No separate nc_intro sector/old-size table is required on this established path. This is sufficient to remove that particular speculative insertion blocker; it is not a claim that every possible executable path or arbitrary byte pattern has been proved absent.

## Connected source evidence
- Existing work/video_subtitle_path_001/REPORT.md connects storydemo.fes filename video\\nc_intro to VIDEO initialization and movie initializer 0x1D0140. That evidence binds the relevant caller, rather than assuming a string match identifies consumption.
- 0x1D0140 constructs %s%s_%s.wmv (literal VA0x2D9560), probes filesystem attributes through 0x1D5469, retries another language, then fallback en (VA0x2E482C). It passes the resulting path as argument1 to factory0x285E81. These probe return values choose existence/fallback; they are not source-video size constants.
- Factory0x285E81 creates the decoder using constructor0x285D81. Constructor initializes decoder+0xC callback to zero. Since the filename is non-null, factory calls reader-open0x285444 with decoder+0x388. Movie call arguments provide no custom read callback and no old file size or source sector.
- Reader-open0x285444 passes that filename, read access0x80000000, share1, creation disposition3 and flags0x68000080 to wrapper0x1D643E. Wrapper constructs object attributes from the supplied string and calls kernel import[0x2D2CEC], on-disk ordinal190. It returns the opened file handle stored at reader+0.
- 0x28546D..0x285480 calls0x1D6D19(handle, null), then stores the returned current file size at reader+4. 0x1D6D19 calls0x1D6CDB, which requests information class0x22 and buffer length0x38 through kernel import[0x2D2CF0], ordinal211. It returns the 64-bit field at buffer+0x28; wrapper returns its low DWORD (the file is below4GiB). This is the normal handle-based size query structure, not an nc_intro-specific table.
- Decoder read dispatch0x285B21 selects0x28596E on decoder+0x388 when callback+0xC is zero. Reader0x28596E checks requested offset against reader+4 at0x2859BF..0x2859C7, and request length against remaining file size at0x2859CD..0x2859D2. Prefetch iteration also stops against reader+4 at0x285A3F. The cached fast path instead bounds against actual cached bytes via0x2853B4.
- Reader block request0x28553C aligns a file-relative offset to64KiB, uses the stored handle and invokes0x1D68AB. That wrapper passes the handle, buffer, requested count and file-relative offset to kernel import[0x2D2CC4], ordinal219. It handles returned byte count and EOF/error status; it does not compute disc sectors. The filesystem owns the location mapping.

The exact import ordinals and instruction bytes are recorded, so this evidence does not rely on guessed API names. The observed wrappers correspond to open, query-file-information and read-file behavior regardless of labels.

## Reproduction and bounds
Run from project root: python -B work/nc_intro_insertion_preflight_001/loader/collect.py --check

Source default.xbe SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Eleven bounded ranges are fully instruction-decoded with every byte accounted for, raw bytes, offsets and hashes. All ranges have zero overlap with cumulative011 expected writes. This is an expected-write nonintersection check, not an independent hash of the full011 ISO.

An auxiliary whole-XBE LE/BE DWORD search for old size5448871, sector1695613 and byte offset3472615424 is recorded only as an audit. Absence alone is not the closure argument; the connected dynamic filename/handle/size/read chain is.

## Consequence for insertion
Keep the filename and starting sector unchanged. Change the XDVDFS logical file length to the candidate length, and replace only the candidate-sized prefix of its existing extent. The decoder will query the new logical length. Preserve the old tail rather than claiming it is new padding. No game-level length/sector write is indicated by this path. Parent preflight still owns secondary-filesystem analysis, full atomic write plan, protected ranges and source identity.

This is not media adoption, a lossless claim, Xbox decoder compatibility, or runtime success. ASF container correctness and actual playback/EOF/skip behavior remain separate diagnostics. No ISO, media, existing report, current selection, runtime, UI, HDD, EEPROM or title asset was changed. Only this new loader evidence directory was written. No denied or uncertain external action occurred.
