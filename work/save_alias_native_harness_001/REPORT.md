# Save-alias native host harness 001

## Result

PASS: 5,692 bounded synthetic fixtures, each under four arithmetic-flag/DF patterns, produced 22,768 native x86 executions of the exact 195-byte research payload at its original VA 0x15AEAF..0x15AF72. No relocation and no payload mutation. Latest full run took about 5.3 seconds. A deliberately incorrect expected stage was also rejected by the observed row-byte checker. This is synthetic Windows/WOW64 host evidence, NOT Xbox runtime or product integration evidence.

The original game, emulator, UI, windows, input, actual saves, system/security configuration, installed software and product assets were not executed or changed. Every new file is confined to this work folder. The only native executable is a self-authored console test compiled with the existing Microsoft .NET Framework x86 compiler. Original XBE bytes are hashed as provenance but never loaded for execution.

## Fixed inputs and reproducibility

- Exact payload SHA-256: 8934d2be5da6d1ea507a7f711dd6afe47ab7dc41a6a59cf1a755eabf19f660d8.
- Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Authored Korean alias file SHA-256: 05ff0976b99d94ee467212cfde56cfc916596630e0a363cff50aee10df1e1b97.
- Harness executable SHA-256: 00265cc6cdd1c6ff1ff4f912204ee90567200e3e2b627f36a2626c876d8e369f.
- `pins.json` binds the design, source assembly, static verification, reviewed alias registry, source XBE, authored alias file, compiler and generated fixtures/source/executable. `run.py` fails on a mismatch before launching its child.
- `prepare.py` documents deterministic fixture generation and assembly of ONLY the synthetic wrapper/stubs. The existing 195-byte payload is read verbatim and its known digest asserted. Capstone independently decodes every wrapper/stub byte at final placement; complete source, bytes and disassembly are in `assembly.json`. The earlier 71-instruction payload disassembly/verification remains authoritative and is pinned.

From project root, rerun the frozen artifact with:

    python -X utf8 -B work/save_alias_native_harness_001/run.py smoke
    python -X utf8 -B work/save_alias_native_harness_001/run.py full
    python -X utf8 -B work/save_alias_native_harness_001/negative_control.py

The compiler invocation was:

    C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe /nologo /platform:x86 /target:exe /out:work/save_alias_native_harness_001/Harness.exe work/save_alias_native_harness_001/Harness.cs

Rebuilding is a tooling build, not a product build. Compiler outputs may have nondeterministic metadata; do not silently rebaseline pins or treat a new executable as the frozen tested executable. `prepare.py` and `finalize_pins.py` are construction records, not the frozen check path; they regenerate/rebaseline research files and must not be used to disguise a changed input. No original-source modification is part of either path.

## Model, mapping and helper ABI

The executable checks IntPtr.Size == 4 and runs under Windows WOW64 with flat DS/ES. The target patch profile remains Pentium III IA-32, 32-bit protected-mode defaults, using legacy integer/string instructions only. Native host execution is not Pentium III timing, complete ISA-profile conformance or Xbox privilege-state verification. No SSE/x87/MMX state-preservation claim is tested.

VirtualAlloc reserves private no-access ranges, then commits only declared pages. Original addresses are mandatory; allocation failure stops rather than relocating. Code is populated while writable and made read/execute before invocation. No executable-and-writable page is retained. FlushInstructionCache succeeds before calls.

- Payload page: 0x15A000, exact payload 0x15AEAF..0x15AF72. Continuation capture starts at 0x15AF72, outside the payload, instead of executing game continuation instructions.
- Lookup stub: 0x136A20; free stub: 0x208331. All other bytes of these committed code pages are INT3 padding.
- Global synthetic pointer: [0x38D6E0] = 0x10007000.
- Menu page: 0x10007000; menu+0x7C = row-array base 0x10005000; menu+0x68 = synthetic dictionary token 0x55667788.
- Row: 0x10005010, reached using entry EBP=0x10. Row+0x0C points at synthetic enumerated record; stage/mode begin at diagnostic sentinels -7/-9, deliberately not valid product defaults, to reveal missed writes even for pair 0/0.
- Name starts at 0x10009F00 and occupies exactly 256 bytes through the end of its committed read-only page. The next page is reserved no-access. Enumerated base = Name-0x244, and its path region and all surrounding bytes are poisoned and read-only.
- Packed table ends exactly at 0x1000C000, followed by a no-access page. The union contains 2,572 bytes including terminal word; each test table uses its own exact end placement and read-only page. The minimal matcher still has no independent table-extent bound.
- Dedicated synthetic stack: writable page 0x10001000..0x10002000 with adjacent no-access pages. Initial ESP=0x10002000. Control/capture page=0x10003000; wrapper=0x1000D000. Row/menu/Name/table/control pages are separated by no-access pages.

Lookup checks the exact return address 0x15AEF8, dictionary token, key address 0x15AF6C and flag pointer ESP_entry-40. It records a call/error count and writes the configured success byte to the known synthetic stack slot. It returns the configured table pointer, or diagnostic pointer 0x100070C0 for missing-key mode, in EAX; it clobbers ECX/EDX and arithmetic flags, preserves nonvolatile registers, forces DF=0, and RET 12. It does NOT implement actual hash lookup, allocation, dictionary parsing or ownership.

Free checks return address 0x15AF60 and diagnostic pointer 0x100070C0, records its call/error count, clobbers volatile registers/flags, preserves nonvolatile registers and DF=0, and RET without argument cleanup. The payload performs its own ADD ESP,4. No allocator is invoked and the synthetic diagnostic is not a real allocation.

The wrapper saves the native caller state, switches to the synthetic stack, establishes patterned GP values and chosen flags, and jumps to the payload. Continuation captures PUSHFD/PUSHAD state before changing flags, sets a continuation marker, restores the original caller stack/registers/flags and returns to managed code. DF is cleared before the capture copy; original normal CLR caller flags are restored before returning. No managed code is entered while synthetic DF=1 remains active.

## Observations and denominator

5,544 fixtures cover all 42 original EN/FR/DE aliases plus the 14 independently reviewed Korean candidates, each across slots 1..99. Korean candidates remain unapproved and unselected for product integration. A further 112 fixtures cover two explicitly fictional historical Korean generations × 14 pairs × slots 1/9/10/99. These are not evidence of any actual shipped historical registry.

The remaining 36 edge fixtures include invalid slot formats, unknown/changed suffixes, exact string termination including ignored bytes after NUL, missing key/free, duplicate same-pair and conflicting-pair entries, empty table, invalid matched and unmatched identity codes, invalid lengths, maximum 125-unit suffixes at slots 1/9/10/99, a non-NUL 128-word Name, surrogate-pair matching and early NUL. `cases.tsv` contains every fixture, exact UTF-16/table bytes and independently declared expected pair. Arbitrarily truncated tables are NOT a supported/tested contract.

Each fixture executes with flag patterns 0x202, 0xAD7, 0x602, 0xED7: arithmetic bits clear/set crossed with DF clear/set. The comparison mask 0xCD5 tests CF/PF/AF/ZF/SF/OF and DF. It does not test all arithmetic-bit combinations or promise RF/VM preservation; IF/IOPL/TF and other privilege/special bits are excluded.

Every execution asserts:

- Correct continuation marker and exact synthetic helper counts/argument checks, including one free only on a missing key after a valid prefix.
- Preserved EAX/ECX/EDX/EBX/EBP/ESI/EDI and entry ESP, as captured by PUSHAD (saved ESP equals entry ESP-4 because PUSHFD preceded it).
- Arithmetic flags and caller DF match the selected initial pattern.
- Full 4,096-byte row-page snapshot equals its initial contents except exactly the expected stage/mode bytes; unrelated row bytes and neighboring synthetic records remain unchanged.
- Stack bytes below entry ESP-56 retain their poison. Maximum 56 is the design's bound including helper return address; these stubs use no additional pushes. Continuation capture fits within that bound.
- CPU protection prevents writes to Name/path, menu, packed table, global and code pages. Protected following pages enforce the tested Name/table end boundary.

`negative_control_result.json` records rejection of a deliberately wrong expected stage (row byte 48 mismatch), without changing the executed payload.

## Explicit evidence limits and remaining gates

This does not provide instruction-by-instruction memory tracing, branch coverage or observation of every read/write. Canaries/snapshots cannot detect a transient write later restored; page protection permits reads elsewhere within a committed page. No complete control-page write allowlist or exact lower read bound within the Name's page is claimed. The tested stack bound is a poison snapshot plus guards, not a hardware write trace. Protection/guard faults would fail/terminate the isolated child rather than be recovered as success. The child has a 90-second timeout, captured pipes and CREATE_NO_WINDOW, and sets Windows error mode to suppress native error boxes. A single native fault would stop that full run; it is not swallowed as a passing case.

The matcher remains dependent on intact row/menu objects, validated finite packed tables, flat DS/ES and the stated helper ABI. The host uses real Windows pages rather than Xbox memory. No actual INF parser, archive loader, hash dictionary, allocation/free implementation, XBE loader/signature, natural menu/play/delete route, reset/reload, save compatibility, glyph residency or rendered Korean title has been tested here.

The prior 32 indirect transfers remain unresolved; global reference completeness, whole-ISA assembly/disassembly conformance, actual helper state effects, final integrated Expected Writes and target-loader acceptance remain open. No product policy, alias wording, machine-code product selection, release approval or persistence claim changes merely because this host harness passes.
