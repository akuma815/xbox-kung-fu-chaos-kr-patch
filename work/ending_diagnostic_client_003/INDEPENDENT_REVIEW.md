# Independent review of offline diagnostic client 003

Verdict: PASS within the pinned, source-derived fixture scope. This is not a live-ready debugger or a game-runtime result.

## Final evidence

Python 3.12.10, warnings treated as errors, bytecode disabled. All 48 named tests passed, with 135 parameterized subtest completions and zero failures, errors or skips. Subtests overlap the named tests and are not additive proof units. The source, tests and README were unchanged across the run. Exact SHA-256 values appear in INDEPENDENT_REVIEW.json; test_results.txt records the run.

The source-shaped fixture advertises PacketSize 20020 (hex). The client retains its 4096-byte local cap and fetches the exact 7372-byte annex in eight chunks, each at most 1024 bytes. Its 50 registers total 344 bytes, tested against a 688-character hexadecimal register response. This checks an illustrative transcript derived from pinned static evidence, not an observed reply.

## Independent review and regressions

The new parser accepts only the known inert DOCTYPE and the exact source-derived unbound include spelling, followed by the SHA-bound feature annex. It does not resolve external XML. Tests reject entities, unknown declarations, annex paths/URLs, unknown annexes, duplicate/nested/cyclic includes, altered feature bytes, internal marker injection and aggregate byte/chunk exhaustion. These failures poison the session and prevent subsequent public sends.

Review found global comment removal could repair invalid markup into accepted tokens. The author fixed it: only the exact SHA-bound feature may have comments stripped; comments in target/inline XML are rejected. Malformed include, architecture and DOCTYPE token regressions pass.

Applicable 002 regressions were carried forward. Former successful queried-stop expectations were replaced with pure received-stop parsing and explicit rejection: outgoing ? and D send nothing, and retired read_stop fails closed. Wire framing, checksums, escapes/RLE, partial packets, limits, timeout/disconnect behavior, schema widths, identity mismatch, QMP envelope/numeric checks and simulation-only grants/no-replay remain tested. No module edits were made by this reviewer.

## Intervention boundary and remaining gates

Pinned source reports that debugger transport attachment pauses the VM. Its ? handler removes CPU breakpoints and returns synthetic T05, which is not a preserved historical stop cause. D can clear breakpoints and resume. Therefore a future handshake is effectful, not passive inspection. This package never attaches or sends ?/D.

No live backend or complete observation controller exists. Aggregate event/time/candidate policies, safe independent storage, live target behavior, actual game identity, guest-thread mapping, GPU/resource lifetime and visible rendering remain unverified. No network, process, UI, emulator/debugger, game, ISO, HDD, EEPROM or settings operations occurred. Fixture type checks are not a security sandbox against deliberate Python changes. Passing finite tests is not exhaustive protocol proof.

Next: freeze this offline evidence, then separately scope and authorize any live-capable diagnostic design with safe storage and explicit intervention/cleanup handling. Do not claim runtime or localization completion.
