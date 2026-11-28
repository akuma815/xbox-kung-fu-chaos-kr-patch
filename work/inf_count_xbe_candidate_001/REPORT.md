# INF count-loop development XBE 001

Status: isolated DEVELOPMENT artifact only. Not installed, launched, released, or integrated with the cumulative Korean localization build. No ISO, saved-film alias matcher, KRSC1 record, translation payload, new helper, cave, source-instruction relocation, or security/loader configuration change is included. Actual saves were not read. All work was file-only and background-safe.

## Result

- Output: default.development.xbe, 3,653,632 bytes.
- SHA-256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce.
- Original extracted/disc/default.xbe SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635; unchanged.
- Only 53 changed bytes: 33 within the owned 37-byte file range [0x126722,0x126747), and all 20 bytes of the consumed .text section digest [0x390,0x3A4).
- All other bytes, file size, section positions/sizes, certificate and original signature bytes remain identical.

## Instruction and ownership gate

Current create-kr-patch project-conventions section 2.3 explicitly permits a fixed short instruction sequence on a verified revision as an exact-byte specification when expected source bytes and an independent final-boundary/intended-effect check exist. That exception is used only for this 37-byte sequence at its already reviewed VA [0x136722,0x136747). Final placement changes none of the specified addresses, branch displacements, or literals, and no source instruction moves.

The design and independent review establish the complete local count-unit ownership, fallthrough entry, scratch EAX/ECX/flags, unchanged live preserved state, and local direct-edge audit. The independent review reconstructs intended effects and final instruction boundaries. Prior candidate-only native guarded tests support only this sequence under its entry contract. Their frozen files are hashed in artifact_verification.json; they were not rerun. The final placed bytes equal that independently reviewed candidate exactly. final_disassembly.txt checks every final boundary and all four target addresses against the fixed specification.

This is not complete target-ISA conformance, whole-program direct/indirect reference closure, whole-parser ABI correctness, or target runtime proof. Computed/interior entries and alternative decoding remain open; no such completeness claim is used to justify this bounded development experiment. No new occupied/free-space ownership assumption is introduced. General product adoption and integration remain separate gates. The authoritative source for the correction's established behavior remains save_alias_inf_bounds_design_001 and its independent review; build.py is only this isolated artifact experiment, not a competing primary localization product-build path.

## Expected Writes and verification

expected_writes.json is written before applying either write to the output buffer. Its two writers specify file coordinates, exact immutable original bytes, final bytes, and digest dependency. The final digest is derived from immutable source slices plus the exact candidate before mutation. Both writes are validated together. Wrong revision/source bytes, overlap, out-of-range/protected writes, unregistered final changes, length changes, and failed section digests reject output. No checksum postprocessing bypasses the plan.

All 15 source and final section digests verify as SHA1(uint32_le(raw_size) + raw_section_bytes). Existing save_alias_compatibility_design_002/DESIGN.md section 'XBE header and loader constraints' and additional_checks.json supply the integrity-field specification. The independent PowerShell verifier uses .NET SHA1 and reparses the final section headers, compares every source/output byte, and checks the exact final sequence without importing builder logic. Its result is independent_verification.json. The Python build was rerun in read-only --check mode and reproduced every artifact byte.

17 initial negative controls reject relevant defects. targeted_negative_controls.json adds exact rejection-reason checks for overlapping writers, altered code at the authorized address, and correct original bytes at an unauthorized address. The last closes the initial protected-range test's weaker early source-byte rejection. Additional checks import only the new Python builder and never execute machine code.

## Required producer and entry contract

The build checks all six pinned existing INF inputs from the prior source evidence, without adding or selecting any aliases. Each contains 1,115 records. The narrow producer grammar requires UTF-16LE BOM, even positive length below the signed size limit, exact [strings] header with CRLF, nonempty dictionary, ASCII alphanumeric/underscore keys, one or more spaces before '=', a space then opening quote, final closing quote immediately before CRLF, no NUL, raw embedded CR/LF, blank/comment records, missing delimiters/quotes, duplicate keys/hash collisions, and checked count*8 size. Interior quotes and literal backslash escapes remain unchanged. IDS_LOADING's observed two-space separator is accepted; no normalization occurs. No producer data is written.

An initial pre-output grammar check was too strict about one separator space and rejected IDS_LOADING. Inspection found the same two-space form in all six inputs, and the existing independently reconstructed parser explicitly trims spaces before '='. The gate was corrected to the supported one-or-more-space form before the Expected Write plan or XBE was created. This is a documented producer-gate correction, not a game-input edit.

Execution still requires an accessible writable non-wrapping source allocation, correctly represented length, aligned ESI/EBP from that same allocation, ESI at the actual post-header start, EBP at its last word, a nonaliasing valid dictionary+4, successful allocator/helper behavior, and available allocation capacity. Static file grammar does not establish those runtime prerequisites. Empty-dictionary sorting, malformed header/record scans, allocation failure, resource lifetime, sorting/hash lookup, full-parser behavior and other malformed-input defects remain open. The sequence corrects only its CRLF count bounds, not all parser reads.

## Signature and remaining gates

Changing the section digest changes the signed header and invalidates the original signature relationship. The original signature bytes are deliberately retained unchanged, not resigned. Acceptance of this modified XBE by any target loader is UNVERIFIED. No loader/security change, bypass, or target support is claimed or performed. This artifact must not be represented as bootable or release-ready.

Future cumulative integration must consume this established fixed-byte specification under the primary product build's write ownership, combine the actual selected resources, validate current producer inputs, then independently establish loader acceptance and instrumented full-parser/runtime behavior. No alias wording is selected by this experiment. Actual Korean rendering, title graphics, saved-film create/reload/play/delete compatibility, and whole-game completion remain outside its evidence.

## Reproduction and evidence

From project root: python -B work/inf_count_xbe_candidate_001/build.py --check

The read-only command verifies current immutable inputs and exact reproducibility of the persisted plan, artifact, final disassembly, and static report. It fails closed on drift. Initial creation uses the same entry point without --check in an empty corresponding experiment directory; exclusive-create files prevent overwriting prior evidence. This local full XBE must not be committed, uploaded or distributed.

Independent verification: verify_independent.ps1 (exclusive-create report; preserve existing evidence rather than overwrite it). Build and verification execute host analysis code only, never the XBE or original parser instructions. Current host dependency versions and builder hash are in artifact_verification.json. manifest.json freezes the completed experiment files.
