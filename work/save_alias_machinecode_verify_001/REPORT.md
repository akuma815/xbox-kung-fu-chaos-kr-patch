# Save-alias machine-code verification 001

## Result

Static verification strengthened; emitted-block execution remains blocked because no suitable installed non-UI x86 execution engine was found. No installation was attempted or denied. No XBE/ISO, fonts, strings, catalog, canonical or live documentation changed. No actual saves, process manipulation, emulator window, or UI was used. The only binary output is an isolated 195-byte synthetic research payload, not a playable artifact.

## Reproducible artifacts

- `verify.py`: final-placement assembly, independent Capstone decode, per-instruction reassembly, CFG/stack and source operand/raw-reference checks. Use `python verify.py --check` to compare without rewriting.
- `synthetic_payload.bin`: exact proposed VA 0x15AEAF..0x15AF72 placement, 182 instruction bytes + 7 explicit NOP bytes + ASCII KRSC1 NUL (6 bytes).
- `verification.json`: hashes, complete 71-instruction listing, operands, groups, branch edges, generated-instruction roundtrip results, stack evidence and bounded reference denominator.
- `disassembly.txt`: readable final-placed instructions; padding and key are intentionally excluded from code decoding.

Inputs are the preserved compatibility_design_002 documents/source and immutable original XBE SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Input hashes and unchanged-byte checks are in the verifier. New outputs are created exclusively; --check verifies exact bytes. Existing analyze.py --check and additional_checks.py --check also reproduced without changes.

## Available tools / precise blocker

Python 3.12 has Keystone 0.9.2 and Capstone 5.0.7, but neither Unicorn nor iced-x86. The second installed interpreter, Python 3.14.6 under the user's uv installation, has none of these four modules. PATH probes found no qemu-i386, qemu-system-i386, llvm-objdump, objdump or ndisasm. Common Program Files LLVM/Git/NASM/qemu and C:\msys64 tool locations yielded no matching available tool. This is a scoped installed-tool discovery, not an exhaustive search of every disk. No machine-code execution occurred. Additional execution-engine installation requires parent approval; no request was made because the instructed fallback was static verification.

Keystone and Capstone provide separate assembly/disassembly implementations. There is no second installed independent decoder in the inspected locations. Generated-instruction semantic reassembly passed for all 71 instructions; this is not independent execution and not whole-ISA validation.

## Declared ISA and static results

Target profile: Intel Pentium III IA-32, 32-bit protected-mode defaults, flat equivalent DS/ES. Generated instructions are legacy integer/string instructions, with operand-size override for CMPSW. No emitted MMX, SSE, x87, privileged or later-extension operation is needed. The validator fails for an unexpected generated mnemonic and checks final byte decode coverage. This deliberately verifies only the emitted subset; it does not certify every valid instruction/mode in the complete Pentium III ISA and does not satisfy the skill's exhaustive ISA-conformance gate.

- All 182 code bytes decode to 71 complete instructions at final addresses. The code hash exactly equals the earlier design hash.
- Every direct branch lands on a code instruction or continuation 0x15AF72. Calls target only lookup 0x136A20 and free 0x208331. No modeled CFG edge reaches NOP padding or inline key.
- All 71 instructions are CFG-reachable in the conservative branch graph. Every stack merge is consistent. Continuation restores the entry ESP; maximum own stack use is 56 bytes including lookup return address, excluding helper internals. The loop has no accumulating stack effect. This is abstract stack dataflow, not CPU emulation.
- Only two explicit non-stack write sites exist: 0x15AF50 writes [EBP+0x20], and 0x15AF53 writes [EBP+0x24]. All other own writes are stack operations. There are no explicit stores to Name, path, or sort. This does not observe or constrain helper side effects or prove unique-match dynamic behavior.
- PUSHAD/POPAD restore EAX, ECX, EDX, EBX, original EBP, ESI and EDI; POPAD skips the saved ESP word and stack balance restores ESP. CLD occurs before string comparisons. PUSHFD/POPFD supports ordinary arithmetic flags and DF preservation under the assumed valid stack/helper ABI, including initial DF=0 or DF=1 in static reasoning. Neither initial DF state was executed.
- Do not claim literally every architectural EFLAGS bit is preserved: PUSHFD clears RF/VM in its saved image; POPFD has privilege-dependent behavior for IF/IOPL and other special fields. No segment or x87/SSE instruction is emitted, but helper effects and target privilege state are unverified. Helpers must obey DF=0 on return for the subsequent comparison; the proposal's final POPFD restores caller DF only under the stated ordinary-state contract.

## Helper contracts for a future guarded execution fixture

Lookup stub: at CALL 0x136A20, stack is return address, dictionary pointer, key pointer, flag pointer. Verify key points to KRSC1 NUL at 0x15AF6C and dictionary equals the configured synthetic value. Return EAX=table pointer, write success byte 1 through flag pointer, preserve EBP/EBX/ESI/EDI and DF=0, and RET 12. On missing key return an allocated synthetic diagnostic pointer and leave success byte zero. The proposal initializes the entire flag dword to zero before the call and pops it after return.

Free stub: at CALL 0x208331, stack is return address and missing-key diagnostic pointer. Record exactly one free of that pointer, preserve nonvolatile registers and DF=0, and RET without argument cleanup; proposal adds ESP,4. Helper internal stack and allowed flag memory writes must be distinguished from matcher writes. Instrument caller register restoration even when stub deliberately clobbers volatile registers and ordinary flags. These are documented contracts, not executed stubs; real INF parser, hash lookup, allocation/free, loader and failure behavior remain unproved.

A future execution fixture must guard a 128-word Name buffer, row/menu/global indirection and table extent; watch every read/write, not just output snapshots. Only a unique valid matching identity may write row+0x20/+0x24; helper flag and stack writes need separate allowlists. Poison Name/path/sort and surround them with guards. Assert continuation, all intended registers/flags/ESP, maximum stack, and both initial DF values. Do not treat these suggested fixtures as completed tests.

## Coverage status

Earlier host-only tests reproduced: 6,930 positive cases (42 original locale aliases and 28 synthetic Korean generation aliases across slots 1..99), 18 named negatives, maximum 127-unit names and malformed tables. Those counts remain host model evidence, not execution of these bytes. No new CPU pass count is claimed.

Emitted-code execution remains NOT RUN for every requested family: original 42 aliases across all 99 slots; historical Korean generations; invalid, ambiguous and unknown names; duplicate same-pair versus conflicting-pair entries; 127-unit boundary; non-NUL 128-word buffer; invalid matched and unmatched identity headers; invalid length headers; absent table/free behavior; both DF states; register/flag preservation and guarded read/write observations.

Static bounds reasoning: after one or two ASCII slot units, each valid record compares at most 125 UTF-16 units. With two digits, the comparison accesses Name indices 2..126 and exact-terminator check at most index 127. With one digit the maximum is index 126. The complete 128-word non-NUL buffer cannot pass the exact-NUL test for a valid table suffix. A malformed length outside 1..125 exits (zero length terminates). Identity code is validated only after an exact suffix match, so an unmatched invalid identity header is intentionally not validated at runtime. The table extent is not bounded by this block; arbitrary truncated/corrupted tables can overread and remain unsupported. These are source/disassembly arguments, not guarded observations.

## Refined source-owned-range audit

Declared linear-decoding denominator remains VA 0x15ACF0..0x15CCE0 (8,176 bytes). The new audit considers every immediate operand and memory displacement whose value is anywhere in [0x15AEAF,0x15AF72), rather than only branch/call operands. All six matches originate inside the replaced range. It records 32 indirect calls/jumps within this scope as unresolved, with exact sites in verification.json. Direct references outside this declared denominator and dynamically formed addresses are not closed.

The executable-section raw scan now uses each opcode's exact length through the final valid byte start, avoiding the earlier generic six-byte-tail exclusion. Results remain the same three external raw branch hints, at 0x15AEA2, 0x15AF74 and 0x15AFD2. Prior source-window evidence resolves them as interior immediate/ModRM bytes, not instruction starts. The absolute 32-bit raw scan now includes the owned start address 0x15AEAF as well as its interior; it still finds only file offset 0x5AA4C targeting 0x15AEF0, previously decoded as the operand of unrelated CALL 0x6AA4B -> 0x1C5940.

These stronger negative checks do not prove whole-program reference completeness, indirect entry exclusion, relocation-table/copy-source exclusion, executable-section code/data partition, or runtime generated writes. No raw scan is described as exhaustive reference proof.

## Remaining adoption gates

Actual emitted-code execution; complete target ISA/profile and source reference scope; real INF parser/loader/table lifetime; actual helper ABI/state observations; signed-header/modified-XBE target-loader acceptance; and real natural save/list/play/delete/reset/reload tests remain open. No security or loader setting was changed. Product integration and runtime/persistence remain deferred under the no-UI restriction.
