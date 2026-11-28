# Independent review of offline diagnostic client 002

Result: PASS for the pinned fixture-only implementation, not a verified live debugger or native game test.

## Evidence

- Python 3.12.10; warnings treated as errors and bytecode disabled.
- 36 named unittest tests passed, with 109 completed parameterized subtests; zero failures, errors or skips. Subtests overlap the named tests and are not additional independent proof units.
- test_results.txt records the final run. INDEPENDENT_REVIEW.json pins the exact source, test and README. Files were unchanged across that run.
- No source-module edits were made by this reviewer. All regression execution used invented in-memory bytes.

## Findings closed

The final source invalidates sessions after unrecovered RSP/QMP failures, including malformed payloads and identity mismatch, and rejects further public operations before sends. Mandatory i386 core widths are exactly 32 bits. Regex compilation is warning-free.

Independent review found duplicate T stop fields could overwrite values, and QMP exponent overflow escaped parse_constant validation. Both were fixed and tested. Review also found arbitrary commands could reach the private simulation control formatter. Its final boundary now checks command shape, explicit simulation grant, validated fixture identity, stopped state, exact breakpoint allowlist and insertion/removal transition; memory/register writes and PC/guest-call commands remain unsupported. Control state updates are inside this boundary.

Wire tests cover escaping, encoded-byte checksum, RLE, bytewise partial packets, invalid framing/checksums, bounded read-only retries, limits, timeouts and disconnects. Reader tests cover schema/XML transfer constraints, widths, exact memory/register payloads, address endpoint and identity failures. QMP tests cover greeting, exact IDs, contradictory envelopes, duplicate keys, nested nonfinite JSON, event limits and status validation. Control tests distinguish default denial from explicit fake grants, valid transitions and uncertain outcomes with no command replay.

## Limits and next step

The module has no network/process/file-backed transport, live flag or CLI connection path; exact fixture type checks and import/source inspection support that boundary. This is not a sandbox against intentionally rewritten Python. Passing finite tests does not prove exhaustive protocol correctness.

No actual target register map, guest-thread identity, breakpoint behavior, safe storage, native resource lifetime or game visibility was verified. No game, ISO, HDD, EEPROM, emulator/debugger, user process or settings were accessed. No live observation controller or cumulative capture budget exists. A real diagnostic still needs a separately reviewed and authorized live design, protected storage and target-semantics validation. No runtime success or localization completion is claimed.

Actual xemu qSupported and target.xml shape are unverified; external XML includes are deliberately unsupported. A future first handshake may fail. This is explicitly not xemu-ready.
