# Guarded native INF count micro-harness 001

## Result

PASS within a synthetic Windows x86 host scope. Two independent launches each completed 3,351 fixtures under four flag/DF patterns, totaling 13,404 candidate executions per full run (26,808 full-run executions). The first took 16.599 seconds, the second 16.575 seconds. A preliminary two-fixture/eight-execution smoke run also passed.

Both actual executable-defect negative controls were detected:

- Replacing the three-byte INC [EBX+4] with three NOPs failed the exact dictionary-page comparison at byte 132 on one CRLF pair. Exit status 1; captured assertion retained.
- Replacing the initial JAE with JA allowed start==last on a one-word CR input. The child printed its invocation marker and terminated with status 3221225477 (0xC0000005, access violation), as expected when its second-word read hits the adjacent no-access page. No instruction-pointer/fault-address trace was collected, so that detailed fault attribution rests on the controlled one-byte change and fixture, not a captured exception address.

All compiler/test children used captured pipes, CREATE_NO_WINDOW, native error-box suppression inherited before CLR startup and repeated in the child, and fixed timeouts (60 seconds for compilation, 90 seconds for tests). There were no failed startup reservations or timeouts in these launches. Failed negative-control launches are preserved, not retried or overwritten. No foreground/UI/input/emulator operation occurred.

Only the exact 37-byte research count correction and newly authored wrapper/capture instructions were executed. No original XBE/parser/helper instruction, real game process, save, product image or original file was executed or modified. Original XBE bytes were only hashed. This is not full-parser, Xbox, ISA-conformance, loader, lifetime, sorting or release evidence.

## Fixed candidate and files

Candidate SHA-256: a531ccdadecd1555f4342a79be1fb09638accab26f673b09db5c03ceb946a963.

Candidate bytes:

31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9

The sequence contains only internal relative branches and a relative branch to its immediately following continuation. It runs at offset 256 of a fresh dynamically allocated code region. No original VA reservation is needed. Internal offsets and the continuation offset remain identical to the reviewed source placement. It is copied exactly from the approved-for-testing research byte specification; the harness checks all 37 bytes both on loading the template and after each wrapper relocation, before deliberate negative-control mutation if selected.

- prepare.py: deterministic fixture and self-authored wrapper preparation, not original-game execution.
- Harness.cs / Harness.exe: self-authored x86 console tooling, compiled with existing C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe, no installation.
- template.bin / assembly.json / relocations.tsv: wrapper, candidate and capture bytes; setup/capture source, subset disassembly and explicit immediate relocation list.
- cases.tsv / fixtures.json: full fixtures, independent adjacent-CRLF expected counts, 12 resource form provenance and hashes.
- prior_pins.json: hashes of all files in supplied design, independent review, loader and allocator evidence directories; six resource inputs, original XBE and authored alias source.
- pins.json: frozen compiler, executable, source, fixture and template hashes checked before native launches.
- compile_result.json, smoke_result.json, full_result.json, second_full_result.json: complete captured launches.
- mutant_count_result.json / mutant_guard_result.json: complete preserved failure launches.
- run.py: pin checks and captured timeout-limited launch wrapper. Existing launch-result filenames cause an error rather than overwriting evidence.

The final manifest binds these research artifacts without changing the earlier pins. All input pins are checked before and after each native launch. Construction is separate from frozen execution: do not rerun prepare.py or rebuild to disguise drift. A later rerun must supply a fresh result basename, for example:

python -B work/save_alias_inf_bounds_native_001/run.py full third_full_result

## Private memory and no-access guards

Every region is separately reserved with no-access pages on both ends and only the middle committed. VirtualAlloc chooses addresses dynamically, avoiding the fixed-VA collision limitation of the earlier matcher harness. No existing process memory or game address is touched.

- Each source is right-aligned to end exactly at the committed region's end. The next byte is inaccessible, with no readable tail. Prefix page slack is poisoned, but remains readable; the exact lower source read boundary is not hardware-enforced within that page.
- Source bytes and prefix are read-only during execution. A full input snapshot is checked unchanged.
- Dictionary has a writable poisoned page, with EBX at page+128. The sole expected changed field is DWORD at page+132, corresponding to [EBX+4]. Every other byte must remain A5. Initial count is deliberately A5A5A5A5 to detect failure to initialize.
- Stack has a writable poisoned page and guards. Entry ESP is its upper boundary. The candidate has no stack instructions. Setup's flags push and continuation's PUSHFD/PUSHAD occupy the final 36 bytes; every earlier byte must retain B6.
- A separate writable control page stores caller ESP at offsets 0..3 and continuation capture at offsets 32..67. Every other control byte must retain C7.
- Code is writable only while prepared, then read/execute; FlushInstructionCache must succeed. It is not left writable/executable. The full code-page snapshot equals template plus CC padding after invocation.

No actual parser helpers, allocators, sort routines or resource lookup functions are called by native research code. Windows private allocation/protection API calls are harness infrastructure only.

## Entry, capture, and state checks

The wrapper PUSHFD/PUSHAD saves the managed caller state, stores its stack pointer, switches to the guarded private stack, establishes patterned registers and one of four flag patterns, then jumps to candidate offset 256. No managed code runs with test DF set. Immediately after candidate offset 293, self-authored capture performs PUSHFD/PUSHAD before changing flags, copies the nine DWORDs to the control page after CLD, then restores caller stack, general registers and flags before returning.

Patterns are 0x202, 0xAD7, 0x602 and 0xED7, crossing arithmetic bits clear/set and DF clear/set. Every call checks:

- EBX/ESI/EBP/EDX/EDI retain their established values.
- Captured ESP equals entry ESP-4 because PUSHFD precedes PUSHAD. The candidate introduces no net stack movement.
- ECX ends zero. EAX ends at last-word pointer when a scan occurred, or retains the supplied start pointer when the precheck skipped scanning.
- DF equals input DF. Arithmetic flags are intentionally scratch and are not required to match input. Privileged/special flags and SIMD/x87/MMX state are not claimed.
- Count equals the independently generated adjacent-CRLF oracle; dictionary/input/control/code/stack checks above pass.

Static inspection shows candidate memory writes only [EBX+4]. Protection and page snapshots support the expected effects in these executions. They do not supply instruction-by-instruction read/write traces or exclude transient writes later restored, and permitted stack/capture areas are necessarily writable. Do not label this a hardware trace proving every individual write.

## Fixture denominator

3,351 distinct fixture rows:

- Two explicit opening cases: final lone CR and one CRLF pair.
- 3,273 exhaustive short forms: lengths 1..6 over NUL/CR/LF, using starts at zero, final word and one-past-end (deduplicated starts for length one).
- 64 larger patterns: lengths 7, 31, 2,048 and 2,049, all CR/all LF/alternating CRLF/all FFFF, at four start positions. The 2,049-word cases cross page boundaries.
- Twelve complete file forms: original EN/FR/DE, expanded_text_resources_005, text_ui_candidate_001 and ui667_resource_candidate_004, each unchanged and with the same 2,596-byte KRSC1 line. Expected counts are 1,115 and 1,116. Post-header ESI is independently located at the first source CRLF following the BOM. Candidate code alone scans these private copied bytes; no original header or line parser runs.

Each fixture executes under all four patterns. No accessible tail exists in any fixture. Empty dictionaries and malformed CR sequences here test only the count unit; they do not demonstrate downstream parser/sort support. Signed-address-boundary arithmetic was covered by the prior host model, not forced via native fixed-address reservation here.

## Remaining gates

This result strengthens only the new count unit's host behavior at its established entry contract. Prior independent valid-input parser/value models remain separate evidence; this harness does not execute or validate the original parser, allocation implementation, actual dictionary sorting/hash lookup, archive loading, resource lifetime, XBE signing/loader acceptance, saved-film compatibility or Korean rendering.

Full target ISA conformance, unresolved indirect/interior-reference ownership, integrated expected-write ownership and final code placement must still be handled under the skill's product gates. Real Xbox CPU/environment and product runtime behavior remain untested. Original out-of-extent reads were not executed and their real heap accessibility/crash outcome remains unproven. No release or product adoption follows from this synthetic pass.
