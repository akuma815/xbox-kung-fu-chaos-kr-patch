# INF allocator addendum 001

Source-only continuation of save_alias_inf_loader_context_001. The completed report and all its files remain byte-identical; their SHA-256 pins are included in evidence.json. No original XBE instructions, heap routine, game, emulator, UI, or real save was executed or changed.

## Result

Allocator padding does **not** supply a general 22/24-byte tail guarantee for the INF counter. The chain is now traced through the actual compiled heap allocator, not inferred from familiar allocator names. On the normal process-heap creation path, initialization flags do not request clearing, and no clearing of the allocation tail is guaranteed. This closes the proposed explanation that a hidden fixed allocator pad automatically makes the count loop bounded and deterministic.

This does not establish an inaccessible read or observed crash. Reads can extend into a following heap header or adjacent allocation while remaining within committed pages. Allocation selection, memory protection and actual neighboring bytes were not observed. Do not label original builds or proposed KRSC1 builds as runtime failures from this evidence alone.

## Call and storage chain

- 0x20832C redirects to 0x208315. It calls 0x208C9B with the requested size and retry flag 1.
- 0x208C9B bounds the request, invokes 0x208C74, and on failure can invoke 0x20DB2B and retry. These are not zeroing calls.
- 0x208C74 passes the original request in CRT mode 1; otherwise it rounds the request upward to 16. Zero size is changed to one. It pushes size, flags 0, obtains the process heap from 0x1D8DA6, then calls 0x1DA5DE(heap, 0, size).
- 0x1D8DA6 is exactly `mov eax,[0x38E774]; ret`, not another allocator or padding layer.
- Startup code at 0x1DBD11 constructs zeroed heap parameters and calls 0x1DA1BA with flags 2, base null, the XBE header reserve/commit values, lock null, and the parameter block. The returned heap is stored at 0x38E774. Original header reserve is 0x100000, commit is 0x1000.
- Heap creation may add flag 0x80 from a global debug bit, but forced per-allocation flags are `creation_flags & 0x6001007D` at 0x1DA4DD..0x1DA4E5. Both flags 2 and 0x82 yield zero. On this traced initialization path, a flags-zero allocator call therefore does not inherit zero-fill flag 8.

## CRT mode initialization and limits

The mode at 0x397A00 lies in the virtual-only tail of `.data`, outside its raw file bytes, as does the process-heap pointer. Under normal zero-filled loading of that tail, the mode starts at zero. This is an image/storage interpretation, not an observed runtime value or raw zero bytes read from the file.

A raw absolute-address audit of all file-backed sections found five scalar comparisons to 0x397A00 and one non-reference end-address immediate at 0x211AFC (the preceding handle-array end). No direct scalar writer to this address was found. The single direct process-heap pointer writer found is the initialization above. These are bounded discovery facts, not proof excluding computed-pointer writes, bulk memory writes, loader patches, debugger influence, or later indirect mutation. No need to assume a particular CRT mode to establish the nominal payload bound: modes 1 and non-1 converge to the same payload rounding in the next layer.

## Actual regular-block size

At 0x1DA5F9 effective flags are input flags OR heap+0x18. At 0x1DA602..0x1DA618, for positive request R:

- Total normal-block target T = (R + 31) & ~15.
- Block units = T / 16.
- The allocation stores its header at the chosen block start.
- At 0x1DABC2..0x1DABC8, returned user pointer = block start + 16.

The extra 16 bytes are the block header, not hidden tail padding. If CRT rounded the original logical size L to Q=round_up(L,16), then T=Q+16 and nominal payload extent is Q. If CRT mode 1 passes L directly, T=round_up(L,16)+16, giving the same Q.

At 0x1DA830..0x1DA854 the allocator sets the chosen block to the requested units and splits a remainder. If the remainder is exactly one 16-byte unit, 0x1DA85A..0x1DA873 absorbs it into the returned block and increases its unused-byte field by 16. Thus the physical block payload can be Q or Q+16 on this regular path. Absorption depends on the selected free block and heap state; it is not guaranteed. The spare bytes are also not an enlarged caller request or initialized-data contract.

The virtual-allocation branch is selected only when target units exceed heap+0x1C. The normal zeroed creation parameters choose threshold 0xFF000 bytes, stored as 0xFF00 units at 0x1DA5A4..0x1DA5B0. All six source inputs and all six +KRSC1 variants are well below this threshold. Therefore page-rounding on the large virtual branch is not an applicable general explanation for these inputs under the traced default heap initialization. A later threshold mutation was not globally excluded.

## Initialization

The successful regular allocator tests effective flag 8 at 0x1DABE4. Only when set does 0x1DABEE..0x1DAC01 clear bytes, and the cleared count is precisely its request argument R, not T or the entire chosen physical block. Normal process heap creation and this flags-zero call do not request that clearing. Reuse of a free block is explicitly supported by this function, so fresh-page zeros cannot be assumed for each strings.inf allocation.

Type 7 copies exactly L member bytes to the retained allocation. It does not copy sector padding or clear the remaining payload. Consequently:

- Initialized member bytes: the exact L bytes copied from staging.
- Nominal spare payload: Q-L bytes, with no general initialization guarantee here.
- Optional absorbed unit: another 16 bytes, with no general initialization guarantee.
- Further adjacent headers/data: not part of this block, potentially readable in committed memory, content and accessibility unobserved.

The earlier zero/CRLF tail fixtures are deliberate adversarial semantic inputs, not predictions of actual heap layouts or a claim that six CRLF pairs occur in real headers.

## Original and proposed sizes remain separate

Values below are nominal tail / tail if a one-unit remainder is absorbed, in bytes. The parser reads 22 bytes beyond logical size, or 24 when the last inspected word is CR.

- Original EN: 2 / 18. With KRSC1: 14 / 30.
- Original FR: 8 / 24. With KRSC1: 4 / 20.
- Original DE: 12 / 28. With KRSC1: 8 / 24.
- expanded_text_resources_005: 0 / 16. With KRSC1: 12 / 28.
- text_ui_candidate_001: 14 / 30. With KRSC1: 10 / 26.
- ui667_resource_candidate_004: 4 / 20. With KRSC1: 0 / 16.

All nominal cases exceed their own payload extent before the count-loop read finishes. Even the optional absorbed unit is insufficient for original EN, original expanded005, original ui667_004, added FR and added ui667_004. Other absorbed cases can fit those reads inside the physical payload, but its bytes still lack an initialization guarantee. These are conditional allocation-layout deductions, not observations of which branch actually ran.

The 2,596-byte candidate line changes L modulo 16 by four, so alignment can improve or worsen depending on the input. It does not change the parser's relative 22/24-byte logical overread. Do not present it as a universal new regression or as a fix. A release tied to any exact new INF size must account for that size and actual allocator state.

## Decision and next evidence

The packed UTF-16 format itself still has no identified parsing incompatibility. Preserve U+0100, quotes, escapes and trailing spaces as previously established. No format substitution, game patch, padding write or source change was made.

The static question about guaranteed allocator tail is answered negatively for the traced normal heap path. More matcher round trips cannot close it. The remaining questions concern real allocation selection/accessibility and count sensitivity, plus the already-open lifetime and integrated-loader claims.

Lowest-cost additional file-only work, if required before runtime authorization, is an independent review of these source ranges and a bounded allocator-layout counterexample using synthetic metadata and the original size arithmetic. It can show a feasible layout whose count reads neighboring data, but still cannot establish a crash in this game. Do not widen this into a whole-heap rewrite investigation.

When execution is separately permitted, the discriminating test is the original parser and real allocation path with guarded/instrumented synthetic resources at these exact sizes and controlled surrounding memory, followed by the intended integrated artifact. A native matcher harness with stub lookup/free does not answer this question. Runtime heap/protection, loader behavior and saved-film regression must remain unclaimed meanwhile.

Teardown was not expanded: it cannot supply missing bounds/initialization for an allocation already being parsed, and the parent asked to pursue it only if relevant. Existing refcount/release caller-order uncertainty remains explicitly open; no lifetime approval is inferred.

## Reproduction and integrity

Run `python -B work/save_alias_inf_allocator_context_001/analyze.py` from the project root. It reads the original XBE and prior evidence, performs source disassembly and host arithmetic, and regenerates only this new directory's evidence.json/disassembly.txt. The evidence includes complete heap-creation and allocator code windows, exact file offsets/bytes/hashes, raw-reference audit limits, image storage facts, original/candidate size cases under both CRT modes, and SHA checks preserving every earlier report file.
