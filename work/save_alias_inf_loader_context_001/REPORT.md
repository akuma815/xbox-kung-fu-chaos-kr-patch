# Real INF loading context 001

Status: source-bound, file-only analysis. The packed value is compatible with the decoded value parser under stated loading assumptions. This is NOT a complete loader-safety pass, execution of the original parser, product approval, or a save test.

## Findings that change the uncertainty

1. The suspected UTF-16-to-byte truncation at 0x136823 applies only to temporary **keys**, not values. KRSC1 is ASCII. Values remain pointers into the mutable retained UTF-16 member allocation. There is no per-value copy, 255-unit limit, escape decoder, Unicode-range filter, or second quote scan in the complete 0x1366A0..0x136932 function.
2. The parser seeks the first opening quote, but termination is determined by CRLF and the last non-space/tab code unit before it. That last unit is blindly overwritten with NUL, normally the closing quote. Inner French quotes and literal backslash+n therefore survive. A space inside the closing quote also survives. U+0100 is neither NUL, CR, LF, quote, nor whitespace here, and survives unchanged.
3. The 56-record original/current candidate table is 2,572 bytes; its complete `KRSC1 = "..."` CRLF line is 2,596 bytes. The existing 42-record table remains 2,192 bytes / 2,216-byte line. Host semantic parsing of the complete original EN/FR/DE files and three existing development INF inputs, with/without this candidate line and with two explicitly synthetic heap tails, preserves every table byte in all 12 added-line cases. This is stronger than splitting one line at its last quote, but remains a model.
4. A separate, pre-existing logical-extent read issue prevents promoting this to unconditional real-loader acceptance. It applies equally to the original six inputs and their added-line forms. It is not evidence that KRSC1 corrupts strings, nor proof of a physical heap violation or a crash.

## Exact logical-extent issue

Let N be the logical member byte size divided by two. At 0x1366BF..0x1366CE the parser sets end = base + 2*N - 2 and EAX = N - 1, skips the BOM, and later skips the first `[strings]` CRLF line. ESI then equals base + 24 (word index 12). EAX is not reduced by this skipped header.

At 0x136730..0x136745 the count loop visits ECX = 0..N-2, reading word[12+ECX], hence through index N+10: 22 bytes beyond the logical file extent. If that last word is CR, the conditional LF comparison reads index N+11: 24 bytes beyond the extent. The loop is independent of NUL and of value length. Exact source bytes and disassembly are in evidence.json.

These are reads beyond the logical size and allocation request, not a demonstrated inaccessible-memory read. Type-7 resources are allocated from the logical member size, not the sector-rounded staging size. The allocation wrapper 0x208C74..0x208C9B rounds to 16 bytes unless its global mode is 1, so wrapper rounding supplies at most 15 extra bytes, not a general 22/24-byte guarantee. The downstream heap allocator's actual block extent, physical accessibility, initialization, heap mode, and neighboring contents remain unproven. Calling this a confirmed runtime crash or actual allocated-block violation would exceed evidence.

With an all-zero 24-byte synthetic tail, all original/current files yield 1,115 records, or 1,116 with KRSC1. A synthetic six-CRLF tail yields six additional zero hash/null-pointer records. No tail was read from the user's game process or real heap. Those extra records do not mutate the KRSC1 value in this bounded model. Their existence demonstrates tail-sensitive record count, not actual runtime heap contents.

Appending the proposed line leaves the relative overread unchanged but changes total size, heap alignment/allocation class, and adjacency. Thus there is no new delimiter hazard from the table, but it would be unsound to infer that old runtime success establishes the new allocation's tail safety.

## Allocation, decoding, and lifetime chain

- The existing normal-group loader uses sequential directory order and record+0xC logical size. 0x175775..0x17582F rounds staging to 0x800; the transfer helper loops in chunks, not a fixed per-file size. The previous JAM report's sequential-repack constraint remains mandatory. Its evidence windows were independently re-read from this XBE, not executed.
- 0x175169..0x175237 consumes staged members and frees staging after type conversion. Type 7 dispatch data at 0x19492C points to 0x1948BD. It requests record+0xC bytes, copies exactly that number using MOVSD/MOVSB, and stores the retained pointer in record+0x10. There is no UTF conversion or content filtering in this branch.
- 0x194A60 looks up the ASCII resource name, returns its record, and does not load or copy file data. 0x1366A0 asks for strings.inf with type/category zero, takes record+0x10, and increments the word at record+0x16. No check for a missing resource was found before dereference.
- The parser assumes UTF-16LE and skips the first code unit without validating a BOM; it discards the first CRLF header line without validating its text. All inspected inputs have the expected BOM/header. No comment syntax is implemented in the function. A comment line is not safely ignored; scanning for `=`/opening quote can cross lines.
- Leading spaces, tabs and CRLF are skipped. The key ends at `=`, with preceding spaces/tabs removed. The key is temporary low-byte data, hashed using signed bytes and multiplier 129, then freed. ASCII KRSC1 hash is E08446E4; it does not collide with any of the 1,115 parsed key spellings in each of the six checked files. Repeat against final integrated keys.
- Array allocation is eight times counted CRLF rows, with 8-byte hash/value-pointer records. There is no fixed original 1,115-record cap. Allocation failure is not a safe recovery contract: subsequent code uses the returned pointer. Additional dictionary memory is normally 8 bytes for the new row, beyond its extra resource bytes and temporary overlap.
- 0x136940 sorts complete hash/pointer records with unsigned hash comparisons. 0x136A20 performs unsigned binary search and returns the retained pointer at record+4, sets the caller flag to 1, and copies no value. A hash-only collision is therefore unacceptable.
- The type-7 release dispatch at 0x194A10 points to 0x19499D, which frees record+0x10 and clears it. Refcount increment is evidence of intended retention, not proof of every caller's release ordering. This investigation does not close every group unload/reload, cache identity, language-selection, concurrent use or dictionary teardown caller. The recognizer retains no pointer beyond its immediate scan, reducing but not eliminating that integration obligation.

## Format contract and safe next direction

No format failure requiring an alternate packed representation was found. Keep the proposed full UTF-16 value, ASCII key, one physical CRLF-terminated line, opening and closing quote, and no embedded NUL/raw CR/raw LF. Preserve source backslash+n, inner quotes and suffix trailing spaces exactly. Do not escape quotes/backslashes or replace U+0100 to work around an issue that does not exist in this parser.

The parser does not actually validate closing quotes: it removes the final non-space/tab unit. Therefore require the closing quote in the producer. Do not append comments after it. Require final CRLF and no blank/comment-only records. Keep current source strings and the [strings] header unchanged except for the tracked added line. Reject final key collisions and malformed tables atomically with the eventual code/data build.

A format-only extra trailer does not solve the observed counting extent: adding bytes also increases N, and the loop still reads beyond the new end. Do not silently add padding, claim sector padding protects the retained copy, or alter the parser. If later evidence establishes a needed repair, explicit allocation slack with initialized contents outside the logical size, or a bounded count-loop correction, are separate code/loader design options requiring their own owned-write and machine-code verification. Neither is implemented or recommended for adoption here.

## Comparisons and evidence limits

Original EN/FR/DE logical sizes are 166,910 / 190,056 / 193,396 bytes. The compared development inputs are expanded_text_resources_005 (120,592), text_ui_candidate_001 (166,418), and ui667_resource_candidate_004 (131,788). Every +KRSC1 variant adds 2,596 bytes. All hashes, offsets, code bytes, read maxima and record counts are retained in evidence.json. All 42 historical raw alias lines are captured at their actual source file offsets and checked against parser-model output, including French special cases.

The host parser is independently written from the bounded instructions. External resource/allocator behavior and accessible tail contents are inputs, not emulated or proven. It models the parser's successful allocation path; it is not an ISA emulator. Sorting/lookup conclusions are static disassembly, not new machine execution. The separate 22,768-execution native matcher harness is unchanged and was not rerun; its synthetic lookup/free stubs do not test any of the real code analyzed here.

All new files are confined to work/save_alias_inf_loader_context_001. No source INF, prior artifact, game binary, build, actual save, UI, process, emulator, settings or installation was touched. Host Python and disassembly only. Input SHA checks run again at analysis completion.

## Lowest-cost next discriminating work

1. File-only: independently review the exact count-loop arithmetic and continue the allocator call chain from 0x208C74 -> 0x1D8DA6 / 0x1DA5DE, plus the global mode initialization. Establish actual usable allocation size and initialization guarantees for the six original/current sizes and their added-line sizes. This answers the new uncertainty more directly than another matcher test.
2. File-only: join reference-count and dictionary/group teardown callers to the menu's list-build lifetime, and bind the exact final sequential JAM/locale inputs. Retained-resource identity must be correct before any acceptance claim.
3. Only under later authorization: execute the unchanged original parser/helper path in an isolated instrumented harness with actual allocator contracts and controlled tails, then target the final integrated artifact in an allowed emulator session. A source-only host model cannot establish Xbox loader acceptance, complete memory feasibility, or save/create/reload behavior.

Reproduce: `python -B work/save_alias_inf_loader_context_001/analyze.py` from the project root. It regenerates only this directory's disassembly/evidence. Current Korean alias wording remains unapproved and unshipped; this report adopts no wording or product scope.
