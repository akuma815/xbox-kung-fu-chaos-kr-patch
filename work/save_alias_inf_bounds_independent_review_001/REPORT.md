# Independent review of the 37-byte INF count correction

## Verdict and scope

The proposed replacement is correct for its narrow count-loop claim under the explicit input/pointer contract below. I independently reconstructed the source and candidate effects, decoded the fixed bytes, checked local edges, and implemented separate host arithmetic and parser/value-oracle models. All checks passed. This is not approval of the whole parser, whole-program reference completeness, modified-XBE acceptance, or a release. No original or proposed game instructions were executed. No XBE, prior artifact, pin, or project baseline was changed.

Fixed range: VA [0x136722, 0x136747), exactly 37 bytes. Original XBE SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Candidate SHA-256 a531ccdadecd1555f4342a79be1fb09638accab26f673b09db5c03ceb946a963. Exact bytes and prior-file preservation pins are in evidence.json.

## Independent effect reconstruction

Original source computes EBP as the final logical UTF-16 word, skips the BOM and scans/trims the first header line. ESI then becomes the actual word after the header CRLF. EAX still holds total word count minus one; it is not reduced by the header consumption. The original owned unit zeroes dictionary+4 and tests that stale count, then reads ESI+2*ECX and conditionally the following word for all ECX below the stale count. Thus the bound belongs to the old origin while its reads use the advanced origin. The original source forms in scope permit the documented 22/24-byte extension; this does not prove those reads fault in actual heap memory.

Candidate:

1. XOR ECX,ECX; MOV [EBX+4],ECX initializes the count to zero.
2. MOV EAX,ESI; CMP EAX,EBP; JAE continuation rejects zero/one-word remaining spans before any source read.
3. The three NOPs introduce no state change and align the new loop at the existing 0x136730 boundary.
4. CMP word [EAX],13 reads the current word. Only equality triggers CMP word [EAX+2],10. Only both equal increments [EBX+4].
5. ADD EAX,2 advances one word; CMP EAX,EBP; JB loops. The loop counts adjacent CR/LF pairs, not arbitrary logical records independently of syntax.

Proof: write the non-wrapping source interval as [B, B+2N), EBP=B+2N-2, and ESI=B+2S. For aligned EAX and EBP, EAX<EBP implies EAX<=EBP-2. The first read covers EAX..EAX+1 and the conditional read covers EAX+2..EAX+3 <= EBP+1, the last source byte. Advancement cannot wrap within that interval. If ESI>=EBP, no read occurs. Unsigned comparison works across the 0x80000000 sign boundary. A wrapping interval or mismatched pointer parity breaks this reasoning and is not made safe by the replacement. The count unit also does not establish the lower bound ESI>=B; that is an entry prerequisite.

## Live state and branch ownership

Only EAX, ECX, arithmetic flags, and dictionary+4 change. EBX/ESI/EBP/EDX/EDI/ESP, DF, source bytes, call depth, and stack content are unchanged. On a scanning path EAX ends at EBP; on a skipped path it remains ESI. ECX is zero. These differ from original scratch outputs deliberately.

At continuation 0x136747, EDI loads the new count. At 0x13674A EAX is assigned count*8 before use; it is not live out of the unit. ECX is not read by the intervening allocator entry paths before assignment: the regular heap path overwrites it at 0x1DA5F9, with the inspected exception prologue not consuming incoming ECX, and allocator wrappers pop it before returning. The parser assigns it on its later paths. Arithmetic flags are not used by the next MOV/LEA/PUSH; the allocator performs its own comparisons and the parser uses ADD ESP/TEST EAX before branching. No preserved-flag claim is required.

All new branches land on boundaries: 0x13672B -> 0x136747; 0x136734 and 0x13673B -> 0x136740; 0x136745 -> 0x136730. Complete linear decoding of enclosing function [0x1366A0,0x136932) finds the four original direct edges into the owned range originate inside it. The 37-byte replacement owns their source and destinations atomically. It does not steal any adjacent instruction or move source instructions. This supports a contained source unit, not a proof of globally smallest possible patch or of absent indirect/interior entry.

Producer raw rel32/absolute-value discovery remains bounded discovery, not exhaustive reference closure. This review independently checks local decoded edges, not an exhaustive whole-image instruction graph. Computed references, alternate entry decoding, external patches and dynamically generated references remain open.

## Independent host evidence

verify.py imports no producer model and executes no prior analysis scripts. It reconstructs the parser word loops independently, plus a separate CRLF/line grammar oracle for expected key/value bytes. The parser model preserves ordered records and value pointer offsets instead of reducing results to a hash-keyed map. Allocators, sort, actual heap layout, refcount and resource lifetime are not executed or simulated as established behavior.

- 73,809 exhaustive pointer cases: word lengths 1..7, all strings over CR/LF/NUL, every start through one-past-end, three base addresses including crossing the signed-address boundary and near the unsigned-address limit. Adjacent-pair counts agree and all reads remain inside source bounds.
- Twelve full file forms: six original/current resource inputs, each with and without the 2,596-byte KRSC1 line. Counts are 1,115 and 1,116. All ordered values, pointers and mutation offsets equal independently modeled original parsing with a zero tail. Every value separately matches the line oracle.
- Each full form was rerun with four tail conditions: CRLF pairs, FFFF, eleven zeros then CR, and no accessible tail. Corrected output and read behavior are identical across them.
- Six synthetic valid inputs use short, padded, and 1,000-word headers with one/two rows. Corrected values/counts remain valid without relying on a fixed header length.
- The 2,572-byte packed value is preserved, including internal quotes, literal escape characters and suffix spaces. Source-line splitting uses literal CRLF, not generic Unicode splitlines.

Every file in the three supplied source-context directories was SHA-256 checked before and after analysis. Evidence includes all pins. No prior report or script was rerun or overwritten.

## Input contract and adversarial boundaries

The existing full-file evidence justifies a valid-source population, not arbitrary input support. Require an accessible, writable, non-wrapping allocation of exact even-byte UTF-16LE data; length must be represented correctly by the signed size setup before this unit. Require a BOM, a nonempty valid header terminated in CRLF, and post-header ESI/last-word EBP derived from that same allocation. Dictionary object+4 must be valid writable memory and must not alias the input. Actual files are small; arbitrary huge inputs additionally require checked count*8 allocation sizing and supported allocator sizes. Local read proof alone does not establish these prerequisites.

Full parsing additionally requires nonempty dictionary, valid keys, delimiters and opening/final quotes, CRLF record termination, and supported key/hash uniqueness rules. Embedded line breaks, blank/comment-only records, absent terminators, embedded NUL affecting value/key interpretation, unsupported keys and failed allocation require their own rejection or handling. A producer gate must validate the actual intended grammar and payload, not merely check count-loop bounds.

Concrete adversarial results:

- Header ending in bare CR hits the unchanged header scanner's out-of-range guard before the replacement.
- Header-only input returns count zero in the model, but real sort receives right index -1; this review does not establish safe empty sorting.
- A final bare CR in an otherwise sole unterminated record yields count zero and drops that unsupported record. This is not a malformed-input correctness pass.
- A blank CRLF record creates one zero-key/null-pointer record in the model.
- Missing final quote in K = "abc followed by CRLF produces value "ab" because the unchanged parser blindly clears the preceding word. The count fix does not validate quotes.
- Other unchanged CR lookahead, backward trimming, invalid pointers, odd sizes, allocation failures, and lifetime remain unclosed.

## Skill compliance and next gate

Read installed reinsertion guidance and project-conventions machine-code verification. This exact fixed short sequence at fixed placement is eligible for the narrow explicit-byte-specification exception when expected source bytes and independent boundary/effect checks accompany installation. This review supplies those static checks, with x86-32 Capstone decoding and per-instruction Keystone byte reassembly. It does not claim complete ISA coverage or general reference completeness. Moving placement, relocating source instructions, or broadening the code-generation claim would require the skill's broader verification path.

Before any product adoption: atomic write ownership and expected-byte checks must cover this full 37-byte unit alongside the separate matcher range; final write/digest/loader acceptance must be verified; instrumented parser/allocator execution must be separately permitted and test counts, values, sorting, lookup, allocation bounds and lifetime against exact artifact hashes. Current source-only result is a supported bounded-count design with no identified local semantic defect, not a playable build or release gate pass.

Reproduce: python -B work/save_alias_inf_bounds_independent_review_001/verify.py
