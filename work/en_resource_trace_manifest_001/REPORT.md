# EN resource trace: concrete first-capture preparation

Status: FILE ONLY. NOT RUNTIME READY. No EN trace was performed. The new output is limited to this directory. No source ISO/XBE, existing package, live connector, HDD, EEPROM, configuration, save, input, audio, process or transport was changed or opened beyond authorized source analysis reads.

## Result and usable deliverable

manifest.json contains the source-pinned event/read plan, exact EN identity requirements, read order, sizes, phase guards, rejected-candidate policy and blocked frame/drain continuation. decode_capture.py is a pure decoder, not a debugger framework. test_decode.py runs 26 focused synthetic valid/invalid fixtures. TEST_RESULTS.json records their passing results. source_evidence.json preserves 12 bounded source listings, independently rechecked against the actual017 XBE slice in the selected ISO.

The ISO was not fully rehashed. Its pinned SHA256 remains 36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4. The actual XBE slice was rehashed as 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. All eight original event instruction patterns were freshly checked in that slice. These are file checks, not live memory observations.

The prior entry trial did observe entry identity and acknowledged removal in a real transport run. Its pure identity validator's observed_unattested label must not erase that transport provenance or turn it into an EN trace. Both outcome files match 9db5ecbb8bdabdfe9fc5f4c9894b5031183b7808bbe06fd47ef5ebaea31a3250. The accepted natural-T05 path, not retained raw stop text, is its stop evidence. No prior instance is reusable. Whole ISO runtime identity and Xbox guest-thread identity remain unproved.

## Why the full plan cannot safely execute yet

The existing resource names and shape describe which object to seek, not where arbitrary live pointers may safely be read. Actual source evidence establishes:

- Job enumeration starts EBP=0x3824C0, advances 0x54 and uses count at 0x382478. A live count is not the allocation-capacity bound of the static job array. No hard capacity was established in these bounded sources.
- Group+0x220/+0x224 provide descriptor count/base and descriptor stride is 0x1C. Consumers do not prove a captured group's allocation bounds or lifetime.
- Wrapper creation calls [0x3937C0] with a runtime plugin-adjusted size. Fields through +0x54 establish at least 0x58 bytes, not a safe global pointer domain.
- Raster creation also uses a runtime size. Plugin registration requests 0x18 bytes and saves its returned offset at 0x393670. That offset does not by itself bound the whole raster.
- Native allocation requests a 0x14-byte header from 0x1D8DAC; texture backing is separately allocated through 0x2D2CA8. The physical-address mask used for texels is not a readable virtual-address range for native headers. No texel pointers or buffers need be captured.
- Stack offsets are source-proven, but the existing memory-reader validates numeric range/length, not whether this exact stopped guest address belongs to ordinary stack RAM rather than MMIO. No kernel/FS guess was used to paper over this gap.

Consequently the active first capture is REGISTER ONLY. Sparse stack decoding is implemented only for synthetic fixtures, and real-capture inputs with that mode fail closed. Dynamic job/group/descriptor/wrapper/raster/native/owner/queue dereferencing is disabled. This is an intentional smaller discriminating capture, not a claim that the original EN-to-frame plan is ready.

## Next concrete sequence, once separately reviewed and authorized

1. Use a fresh isolated instance and the existing verified entry/identity/removal foundation. Do not modify the live adapter merely by importing this package. Use existing negotiated register/stop parsing, never '?' (synthetic stop and breakpoint removal) or detach 'D'. Preserve no-retry behavior for uncertain controls. A new resource stop/resume and breakpoint-coverage controller still needs review; an entry-only success does not implement it.
2. Stop at 0x1F5592 before ADD ESP,12. Capture only EIP, ESP, EAX, EBX, EBP, ESI and EDI. Persist candidate addresses without dereferencing. This establishes observed P and possible job/descriptor/dictionary/stream addresses, not EN identity. Reader EAX=0 is counted as failure and no output slot is read. A successful first candidate is provisional.
3. If observing onward is separately supported, correlate a natural 0x1947E9 return by ESP=P+0x30 and equal EBX/EBP. EAX is the dictionary result before descriptor+0x10 is stored; nonzero must equal the reader-time ESI dictionary candidate. Guest-thread identity stays null even if the same vCPU token or stack address recurs. Failure retires all provisional pointers. If another reader hit intervenes, stop as AMBIGUOUS_ADDITIONAL_READER; the ordinary multi-texture loop itself can cause this, so it is not automatically evidence of concurrency.
4. Stop after that candidate pair, missing event, failure/gap or limit. The active decoder accepts at most 64 event records, zero guest-memory reads and no frame/release events. It can establish source-phase/address candidates and expose missing correlations; it cannot qualify EN. Rejected records are reduced to reason counters, not raw filenames or other resources' pointer dumps.
5. Review the resulting exact candidate addresses with a source-bound ordinary-memory mapping/extent method. The next smallest extension is the sparse stack whitelist, not an arbitrary RAM probe: guards P+0x2C and P+0x68 first, original argument P+4 equal P+0x20, then stream P and size P+8, and only on reader success the DWORD at P+0x20. Maximum 24 bytes; dictionary C+0x38 adds 4. Failed guards stop immediately. This extension remains blocked until its mapping evidence exists.
6. Only after live object bounds, job capacity and lifetimes are justified may the deferred EN guards run: exact global_en.group plus NUL (16 bytes), descriptor hash0x5EF60DA1/type4/sector2/original length3607720, exact fe_font_simple plus NUL (15 bytes), wrapper dictionary0/refcount1, verified callback slots, expected raster extension/primary with secondary0, regular native type0x40000/count1..65534 and source shape. Names and shape are not cryptographic proof of streamed texels. Native format/size scalar offsets are source-bound; no shape bit decoder is invented.
7. The original one-frame/index1-drain continuation remains in manifest.json with exact 0x1A163E -> 0x1A1643 at F, and 0x1833FD -> 0x183402 at Q -> Q+8. It requires actual EN qualification, safe owner/queue domains, verified guest-thread mapping and complete coverage. A shared return PC or zero queue count alone is insufficient. Only a natural matching Release at 0x1F28D5 -> 0x1F28DA (T -> T+4) may be observed. No forced destructor, unload or quit; no native dereference after Release. Absence in the bounded window is unresolved.

The full future plan retains one selected transaction, one qualified frame, max64 relevant events, max512 guest bytes/event, max32768 guest bytes TOTAL INCLUDING rejected candidates, max256 candidate hits, 120 resumed seconds and ten minutes wall time. The active fallback is narrower (max64 input records including rejections). The existing negotiated register packet is 344 bytes, not 28: 28 is the maximum selected scalar payload persisted for a reader event. Unlisted registers must be discarded, not logged. The decoder does not implement time, transport or breakpoint budgets; those are mandatory outstanding controller requirements, so no runtime-ready label is justified.

## Exact phase derivation

Let A be ESP on entry to group loader0x1947A0. Its SUB16, PUSH ESI/EDI, three stream-open arguments and four find-chunk arguments remain on stack; then PUSH stream and CALL dictionary place dictionary entry D=A-60. Dictionary SUB24/PUSH ESI/EDI and three reader arguments make the native reader entry S=D-48=A-108. After native RET, P=S+4=A-104. Thus [P+0x2C]=dictionary return0x1947E9 and [P+0x68]=group return0x17520A. Dictionary RET leaves C=D+4=P+0x30, so [C+0x38] is that same group return. Reader output argument is P+4, expected to equal P+0x20. Post-cleanup at0x1F5595 uses a different ESP; its +0x20/+0x5C guards are not interchangeable. The source listings and wrong-offset tests bind these distinctions.

## Verification and limits

Run from project root:
python -B work/en_resource_trace_manifest_001/test_decode.py

Reconstruct source manifest (authorized ISO/XBE analysis reads only):
python -B work/en_resource_trace_manifest_001/prepare_manifest.py

The fixtures cover valid register/stack candidate pairs, failed reader/dictionary, aggregate caller rejection, wrong PCs and phase offsets, output reads after failure, reads after rejected guards, arbitrary memory, pointer wrap, register type/range, sequence gaps, orphan/shared return, additional reader ambiguity, event limits and false guest-thread identity. Every accepted fixture remains UNRESOLVED, qualified_EN=false and runtime_ready=false. This is preparation, not a product build, patch installation, native-caption visibility test, concurrency proof or completed localization.
