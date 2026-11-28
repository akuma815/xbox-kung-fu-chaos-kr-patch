# LIFE UP source-to-source in-place design 001

## Decision

**Conditional yes for shrinking the existing enum3 binding/activation; NO for adopting the complete tested in-place atlas design.** The assembled complete candidate exceeds the explicitly replaced bytes by 20 bytes. Its code-entry/UV-writer/render coverage is also incomplete. Stop here, without a new section, cave, field alias, enum, asset edit, or runtime action. This is NOT a proof that every possible optimization is impossible, and NOT permission to expand the replacement boundary.

The useful reduction is real: [198B03,198B62) is 95 executed-code bytes. Replacing it with the existing selector call, preserved actor EDI, restored rules EDX, and a short jump takes 23 bytes, provisionally freeing [198B1A,198B62), 72 bytes. This is a deliberate replacement of a known body, never a zero/padding heuristic. It is still conditional on entry/reference and concrete setter contracts below. The earlier rough 28-byte estimate unnecessarily reloaded ECX: selector already returns ECX=duration=3F800000.

## Frozen input and output scope

Fresh source SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Fresh current011 default.xbe extent SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Read only the catalogued extent in current011; whole ISO not rehashed.
Seven complete bounded source/current011 slices match: producer, generic selector, draw, UV setter, pointer setters, constructor, named binding. evidence.json records exact VA/offset/source bytes and independent Capstone decoding. Only this new analysis directory was written. Current011, original XBE, atlas, ISO, previous reports and live state were not changed.

## Exact replacement contract

Start after 198AFD `8bb7080c0000` loads ESI=[actor+C08]. Existing preconditions remain untouched: 198ADB virtual scene check, 198AE3 rejection, actor+158A check and 198AF7 rejection. Actor is EDI; ESI is feedback owner; ESP=S.

The 23-byte candidate is:

    push edi
    push 3
    pop edi
    push 0x3f800000
    call 0x131170
    pop edi
    mov edx,[0x38d9e4]
    jmp 0x198b62

Exact assembled bytes and all source bytes are in evidence.json, not pasted as a patch file. Original span begins `8b0d48832d00 8b154c832d00` and ends `c60601 c7460c03000000`.

131170's active-event guards reject enum0 behind enum1/2 or enum1 behind enum2. With EDI=3, no active byte or old enum can reject selection. Table computation 3*12 selects dimensions 2D8348/2D834C. Resource arrays select owner+20 and owner+3C. Selector writes age=0, duration=stack argument, active=1, enum=3. These are the inline writes. No new resource ownership operation occurs.

The concrete pointer setters 14E30 and 14E40 only copy their stack argument into sprite+40/+44, return EAX equal to that argument, and pop four argument bytes. They do not read EDI, adjust references or touch x87. Both original and selector call the same virtual slots in the same order. This result does not generalize to an unproved alternate dynamic vtable whose setters inspect EDI or stack-frame internals.

At continuation 198B62:
- EAX equals enum3 secondary pointer on both paths; branch replaces AL identically.
- ECX=3F800000 on both paths. It remains live for energy clamp and life-effect notification argument.
- EDX=[38D9E4] on both paths, ESI owner, EDI original actor. EBX/EBP unchanged.
- ESP restored to S. Source local slots S+8/S+C retain dimension copies; replacement does not populate them. They are dead in every decoded continuation to return. Therefore this is live-state equivalence, NOT byte-for-byte equality of abandoned stack memory.
- Source setter call depth reaches S-8. Replacement selector call reaches S-28, 20 bytes deeper. Normal valid stack space is required; no all-fault-state equivalence is claimed.
- EFLAGS differ immediately at 198B62 because selector ADD ESP changes arithmetic flags. Source next instruction MOV AL does not consume flags, then TEST AL at 198B65 defines branch flags identically before JE. No flag-consuming instruction intervenes. Source function ultimately overwrites arithmetic flags in its stack epilogue.
- No new x87/SSE instruction occurs in selector or either pointer setter. Stack contents, control/status and depth of x87 remain unchanged before the unchanged effect path. This avoids UV API14E50's x87 status changes.
- Memory order is not instruction-for-instruction identical: source fetches rules pointer at198B43 before owner activation writes, while candidate fetches it after selector activation. Under the inspected distinct owner allocation and static global-storage contract, these writes do not alias. This is NOT an equivalence claim under arbitrary corrupt aliases, asynchronous mutation or substituted setters.

Host truth-table audit: 524,288 combinations of all active bytes, prior enums0..6 plus FFFFFFFF, and all setting bytes preserve enum3 acceptance, selected pair/dimensions, duration/age/active/event and zero/nonzero effect branch. This model is explicitly not CPU emulation, a stack test or proof of unrelated writer exclusion. It is a guard/priority counterexample search grounded in the decoded instructions.

## Entry audit and its limit

Candidate expanded owned interval for the atlas experiment is [198B03,198B69), 102 bytes: the 95-byte body plus exact original decision `8a4264 84c0 7438` at198B62..198B69. Full file-backed executable-section byte audit covers E8/E9 rel32, 0F80..8F rel32, EB/70..7F and E0..E3 short branches; every source byte position with a complete encoding is tested. Whole-file unaligned absolute-u32 scan covers targets in that interval.

Result: no absolute pointer candidates; one raw relative candidate 198AEC `7c24` ->198B12. It is inside the known instruction 198AEB `8b7c2414`, not an executed branch on the decoded path. Known entry is fallthrough from198AFD. The producer is itself indirectly dispatched (previous proof pins pointer198AD0 at2DBDB4).

This is a bounded negative reference audit, NOT complete CFG proof. It does not exclude computed indirect jumps, derived interior addresses, return-address manipulation, runtime code generation, or interior byte entry preceding the false-positive candidate. No known external direct entry exists, but the requested complete indirect-entry closure is unresolved. Thus the 72 bytes are provisionally reclaimable, not safe installed free space.

## Concrete atlas size experiment

One fully specified candidate was assembled with Keystone and independently gap-free decoded with Capstone. It is an analysis-only size model. Illustrative helper addresses198B90/198BB0 deliberately lie OUTSIDE the allowed span and collide with existing effect code: they must never be installed or treated as available space.

- Producer: 61 bytes. Calls selector, restores actor/rules, reads the actual decision byte exactly once, preserves its EAX via PUSHAD, uses original decision flags to choose top or bottom, calls full UV writer, restores GPRs, re-TESTs the saved AL and selects original198BA1 or198B69.
- Shared full UV writer: 27 bytes. Uses EBX=geometry, ECX=1.0, EAX=v0, EDX=v1, clears temporary EDI, writes eight UV fields, returns. All temporary registers are saved by callers.
- Common draw wrapper: 34 bytes. Replaces exact five-byte load at131325 `a110da3800` with CALL. It tests owner+0C against3; enum3 keeps latched UV. Others get full(0,0,1,1). It saves/restores GPRs and replays original EAX=[38DA10] before returning13132A.
- Total122 bytes, available102, overflow20. No gap outside that102 is counted. Branch displacement and bytes are for the illustrative size experiment only.

At common draw, altered arithmetic flags are dead: following instructions are MOVs and INC, then epilogue ADD ESP overwrites arithmetic flags; no branch or carry consumer occurs before it. GPRs and ESP are preserved apart from the original EAX output. Helpers contain no x87/SSE instruction. The model needs extra stack for PUSHAD/CALL. It is not an emulator-verified implementation.

The more aggressive V-only variant would save14 bytes in this writer (27 ->13), leaving108 total, still6 bytes over. The original constant-U caveat is corrected by V_ONLY_ADDENDUM_002.md: leaving U untouched preserves arbitrary U bit patterns and original U behavior. This comparison is diagnostic, not authorization to omit full-UV reset. No claim of global minimum instruction size is made.

## UV layout and writer boundary

The normalized API14E50 proves geometry pointer=[sprite+50] and fields:
- vertex0: U+24,V+28;
- vertex1: U+38,V+3C;
- vertex2: U+4C,V+50;
- vertex3: U+60,V+64.

Full U is0,0,1,1; V isv0,v1,v1,v0. Exact binary32 constants0,0.5,1 can be copied by integer stores without precision conversion or x87 side effects. Constructor descriptor0x507 lacks0x800. 14E71 checks that scaling bit, so normalized fields apply on the inspected feedback allocation. Constructor can clear bits0x30; that does not set0x800. Named binding38950 can recompute sprite+48/+4C factors only when0x800 is present, but is not itself a V writer.

Known selection paths change dimensions at geometry+10/+14 and handles at sprite+40/+44, not UV. Common draw changes alpha/position and queues the same sprite, not UV. Constructor and virtual UV API remain alternative geometry initialization/write paths. We have NOT proved that no alias, other call to UV API, copied sprite, flag mutation, or alternate renderer can intervene while enum3 is active. Nor do raw direct-call references prove all visible submissions traverse131200. Therefore integer store layout is established locally; exclusive writer/visible-consumer lifetime is not. A complete write/alias audit remains necessary even if byte size is solved.

## Atlas and resource implications remain open

128x64 with two128x32 labels is proposed only, no text/art direction selected. Reuse one native and the enum3 resource pair; no extra enum, handle, owner bytes or lifetime policy. Keep screen descriptor dimensions unchanged, then verify actual appearance. For one-mip BC3, native payload doubles4096 ->8192 bytes (+4096); host/GPU resource overhead and alignment are not implied by this arithmetic. Native height/size, TXD/member/container extents, JAM and ISO metadata, actual decoder/allocation and selected cache identity require structural verification. Existing loader acceptance of original dimensions does not prove expanded-height acceptance.

V=0/0.5/1 boundaries need sampling proof. BC3 row32 alignment does not prevent bilinear seam bleed. Half-texel convention, wrap/clamp, mip behavior and padding/gutter protection remain unresolved. Do not crop existing artwork, assume clamp isolates an internal atlas seam, or label a mockup tested.

## Next minimal step / stop

Do not implement this candidate. Preserve current011. If revisited, first provide one genuinely fitting, independently decoded replacement within the exact102-byte owned span with identical live-state/decision semantics, or explicitly reject this byte budget. Do not spend on a new section as a consequence of this failed first candidate alone. Before any installable variant, close indirect/interior entry and feedback-sprite UV/render writer lifetime proof; those are independent blockers, not waived by code-size optimization. Runtime and rendered-art checks are later gates under separate authorization.

No action was denied or left uncertain. Blocker is engineering proof and candidate size, not permissions. No UI, input, xemu, live HDD, EEPROM, uploads or paused title were touched.

