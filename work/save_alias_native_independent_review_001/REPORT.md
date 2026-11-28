# Independent native saved-name alias review 001

## Finding

PASS within the declared synthetic host scope. Two independent full launches of the frozen harness each completed 5,692 fixtures / 22,768 executions (5.400 and 5.312 seconds). Independent fixture interpretation found zero expected-result mismatches. Both a wrong expected stage and an actual erroneous payload write were rejected. No original game/XBE, emulator, UI, window or input was used. All subprocesses had captured output and CREATE_NO_WINDOW.

Operational qualification: two later full launches failed before any fixture at fixed VirtualAlloc reservations 0x380000 and 0x130000, Win32 487. This is a real reproducibility limitation, not a successful test run or a matcher failure. The process correctly refused relocation. Do not promise that every host launch completes. Retain and report startup failures separately from executed-fixture outcomes.

## Retained evidence

- first_full_result.json and second_full_result.json: successful full executions, exact original executable and pin checking.
- third_full_startup_failure.json and fourth_full_startup_failure.json: failed fixed-address startup launches, zero case progress.
- independent_full_result.json: latest attempt (the fourth startup failure), intentionally not labeled as a passing rerun.
- review.json: fixture oracle, categories, original file hashes and two detected negative controls.
- negative_expectation_attempts.json and negative_write_attempts.json: final recorded control attempts; startup is distinguished from an observed row mismatch.
- review.py: independent oracle and invocation wrapper. It executes the original run.py using runpy; only Path.write_text for the original full_result.json is redirected here. Original run.py, pins and all original outputs remain byte-identical. --no-full repeats static/oracle and negative checks without repeating a full run. Construction tools prepare.py and finalize_pins.py were never executed.

Early review-script attempts exposed localized .NET error text that Python's strict UTF-8 decoding could not read. The review subprocess capture now uses replacement decoding, matching the original run.py. This was a review-wrapper capture failure, not a case pass. An early mutant launch also failed the expected-case assertion; that attempt's native stderr was not retained. It is not counted as a successful negative control. Subsequent retained controls both report the intended row mismatch.

## Independent checks

The 195-byte source literal equals synthetic_payload.bin byte-for-byte: 182 executable bytes, seven NOP bytes and KRSC1 NUL key bytes. Capstone decodes the executable span into 71 complete instructions at VA 0x15AEAF; continuation starts at 0x15AF72. The embedded synthetic wrapper and helper bytes agree with assembly.json and completely decode at their final addresses. This is generated-subset inspection, not complete IA-32 assembler/disassembler conformance.

The separate Python fixture interpreter parses the actual TSV bytes, checks bounded Name/table lengths, derives prefix and exact UTF-16 suffix matching, checks identity validity and unique pair semantics, and compares every expectation and expected lookup count. It also checks every one of the 56 registry members has slots 1..99 with its exact stored suffix and pair. This independently checks TSV versus the pinned reviewed registry; it does not independently re-extract every original-language alias from disc sources.

Population: 5,544 current/original registry positives, 112 fictional historical generation fixtures, and 36 edges. The union table is 2,572 bytes. Every Name is 256 bytes. Cases include duplicate agreement/conflict, invalid matched/unmatched codes, empty/invalid table headers, non-NUL Name, maximum-length suffixes, surrogate pairs, missing key and exact termination. Fictional historical strings are not shipped-history evidence. Invalid unmatched identity is deliberately ignored by the matcher; invalid matched identity rejects classification.

The independent actual-code negative control changes only 89 45 20 to 89 45 28 (stage store row+0x20 -> row+0x28) in a separate C# source/executable in this folder. It runs one unchanged positive fixture and fails at row byte48. This demonstrates a real executable output defect is detected, beyond merely changing the expected answer. The frozen original payload/executable was not mutated.

## State, memory and helper assessment

The wrapper establishes patterned EAX/ECX/EDX/EBX/EBP/ESI/EDI and restores the managed caller stack/state. PUSHFD then PUSHAD capture explains saved ESP = entry ESP-4. Four flag patterns cross arithmetic bits clear/set with DF clear/set; mask 0xCD5 checks CF/PF/AF/ZF/SF/OF/DF. This is not all possible flag combinations or privilege state.

Lookup stub checks call return VA, dictionary token, key pointer and result-byte pointer, writes one byte to a zero-initialized stack dword, returns configured pointer, clobbers volatile GP/flags, preserves nonvolatile GP and RET 12. Free checks return VA and diagnostic pointer, clobbers volatile state, and RETs with payload-owned cleanup. These are synthetic ABI checks, not actual hash lookup, allocation or free implementation execution. Both helpers force DF clear, not every possible helper side effect.

Code pages are RW only during setup and RX before execution; global/menu/Name/table pages are read-only during cases. Name ends at a no-access page and table is right-aligned against another. Row-page comparison detects persistent changes anywhere in that page outside intended fields. Stack poison below entry ESP-56 is checked. Name's lower page remains readable; table prefix/page padding remains readable. Stack snapshots cannot detect reads or restored transient writes. The writable control page has no complete write allowlist. No instruction-level memory trace, complete branch coverage or guarded-page-fault negative control is provided. The code uses INT3 padding but original continuation is replaced with capture code.

## Remaining gates

No real INF loader, line parser, dictionary, allocator, XBE loader, Xbox CPU execution, physical save, replay, deletion, menu route, reset/reload, glyph residency, displayed Korean title or product installation was exercised. Intact finite tables and valid object pointers are prerequisites; no arbitrary truncated-table safety claim is supported. The separate loader logical/requested overread investigation concerns another consumer and is neither proved nor fixed by these runs.

Skill machine-code requirements still leave full declared ISA conformance, integrated final placement/Expected Writes, global indirect/reference closure, actual helper effects and target runtime verification open. The 195-byte sequence was assembled with placed branches and literals; this host test is not a replacement for those gates or release approval.

## SHA-256

- Payload: 8934d2be5da6d1ea507a7f711dd6afe47ab7dc41a6a59cf1a755eabf19f660d8
- Original harness: 00265cc6cdd1c6ff1ff4f912204ee90567200e3e2b627f36a2626c876d8e369f
- Fixtures: 73f754f9ee21683880034716b5b983a727e13283ebe63df8b23ec53e4a5584d4
- Original pins: 55e57cd2ab87a34b738b5c066e5d89249a72dcd034008ac74649063a8482e249
- Negative-control payload: aa89adc7b766ac35554681d9282e24882a7da4c9587ca2c26800e7b022061c8e
- Negative-control executable: d8561a6049572461209efd6497313a8851d4d5984d5f224cfbc10cd366049f54

The negative-control executable is deliberately wrong, research-only, and must never enter a product build. Executable rebuild metadata can change its hash. manifest.json fixes this review's current files.
