# LIFE UP exact-A isolated development code component

## Result and limits

TARGET-SPECIFIC STATIC CHECKS PASSED; REQUIRED ISA-PROFILE EXHAUSTIVE VALIDATION NOT ESTABLISHED. The emitted bytes are a non-adoptable experimental code component, not an integration-approved development candidate. This is NOT a runnable standalone XBE, not a release candidate, and not a selected game build. It requires the matching 128x64 LIFE UP atlas, which is not integrated. Runtime NOT_RUN. Human presentation, deployment and actual-test coordination remain pending. No ISO, current selection, source, frozen review, UI, focus, input, emulator, HDD, EEPROM or upload operation was modified or invoked.

Artifact: `default.lifeup_code_ONLY_NOT_RUNNABLE.development.xbe`
Size: 3,653,632 bytes.
SHA256: `4ba026e87e603b846d15386a0051232b9a7cac863d9abdb7930b0e28a3d11e2d`.

## Prerequisite decision

The complete in-place review, entry audit, writer audit, and subsequent DSOUND report/evidence were read before emission. The older reference stop remains historically correct and untouched. The later positive consumer evidence classifies VA265984's apparent 00131325 as independently loaded coefficient bytes in an indexed 32-byte audio record, uploaded as MMIO data, not a host entry pointer. Thus the specific remaining raw-reference obligation is closed for the documented supported path. This does not close the independent machine-code toolchain gate below. The established finite sprite constructor/publication/selector/queue/render/destruction chain has no identified intervening V writer or bypass renderer. These entry/lifetime findings support the local design within that bounded scope, but do not authorize adoption while the ISA-profile gate is unmet; they do not claim arbitrary-address safety or rendered correctness.

All relevant source slices and DSOUND ranges were rechecked against immutable source and011. Reports/scripts/evidence are pinned in input_pins.json and verified before and after the build. No frozen analysis script is run in its original output directory.

## Exact composition

The only new code is reviewed candidate A:
- VA[198B03,198B3E): producer59 bytes.
- VA[198B3E,198B4B): four-V writer13 bytes.
- VA[198B4B,198B69): common draw wrapper30 bytes.
- VA[131325,13132A): five-byte CALL198B4B.

No new section, capacity, padding, object field, U write, FPU/SSE instruction, rule reread or gameplay change is introduced. Candidate B is not used. Original continuation/live registers and decision semantics are retained within the reviewed valid-stack/normal-object assumptions. Enum3 uses the producer-latched half; other feedback enums reset full V. Zero rule byte selects top; nonzero selects bottom. This is a code-to-atlas contract, not an adoption of finished atlas art.

Source-first construction begins with extracted immutable source, independently tied to the original disc extent. The prior current011 count-loop writer is replayed from its frozen Expected Write plan. It reconstructs current011's complete XBE exactly. Then one cumulative plan is computed with four disjoint writers: prior count-loop37 bytes, LIFE UP102 bytes, draw hook5 bytes, and one composed .text digest20 bytes. The digest is derived from all three code contributions before applying any final writes. The complete plan is persisted before artifact creation. Every expected source byte is exact; every final difference is explained by a writer. The old digest is replaced by the composed digest rather than overlapped sequential writers.

There are157 changed bytes from source,123 from011. Section headers, allocation/virtual sizes, other sections, original signature bytes, and all prior011 code modifications remain exact. Source inverse and011 inverse are byte-identical. All15 XBE section SHA1 digests validate; .text digest is e71327b413620ac01612d4f40cf76827edf7958a. Preserving original signature bytes does NOT establish signature validity after header digest changes; loader/signature acceptance remains unverified.

## Verification

ISA: little-endian IA-32,32-bit x86 protected-mode integer sequence, with no new x87/SSE instructions. Generation uses Keystone0.9.2 and decoding uses independent Capstone5.0.7 on Python3.12.10. Each generated normalized instruction is reassembled/redecoded for semantic agreement, exact frozen assembled bytes are checked, and all final placed ranges are decoded gap-free. Eight branch/call source-target pairs and helper return boundaries are checked. This is exact-target machine-code verification with full libraries, not a claim that this project's bounded interpreter implements or tests every x86 opcode.

The pinned host-check logic is rerun with its review.py side-effect removed and output redirected entirely here. It independently interprets decoded integer instructions:6,144 producer cases across every rule byte and1,024 draw cases pass. All GPRs/net ESP/branch target, single latched rule read, owner state and U/other geometry preservation are checked. Only ZF is modeled; other producer arithmetic flags follow the identical final TEST, and incoming draw flags are dead before epilogue ADD. Liveness checks confirm the ECX geometry definition and no intervening overwrite/control transfer. These are host checks, not CPU/emulator/runtime proof.

Eleven negative controls reject wrong revision, wrong expected bytes, overlap, forbidden range, out-of-range write, missing checksum writer, bad section digest, unregistered mutation, output growth, truncation, and altered branch bytes.

A second clean source-first build in clean_reproduction produces byte-identical plan, host/liveness results, final disassembly, verification report and XBE. verify_persisted.py imports no builder code and independently checks fixed final bytes, complete final decode, source-plan reconstruction,011-only change bounds, original signature preservation, all15 digests, inverse and clean-build equality. See persisted_verification.json.

Both full original ISO (3,478,323,200 bytes, SHA2563056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2) and full current011 ISO (3,482,644,480 bytes, SHA2565f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56) were hashed. Current011's catalogued XBE extent91541504/3653632 is1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Original extracted XBE is ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635 and matches the original ISO extent exactly.

## Reproduction

From this directory, `python build.py --check` recomputes all source-derived results in memory and compares persisted outputs without modifying them. For another fresh build beneath this directory use `python build.py --out clean_build_002`. Optional `--root PROJECT` supplies a different project root. Input tool versions and all pinned prerequisites must match. Existing files are never overwritten; an invalid build fails rather than supplying an artifact. Both source ISOs and pinned reports must be available. The large original/current ISO files are read-only; no distribution output is generated.

## Explicit unmet machine-code gate

Project-conventions section2.3 requires semantic bidirectional verification for every valid instruction and addressing mode in the declared ISA profile. This work verifies generated and inspected instructions, not the exhaustive full IA-32 profile. The fixed-short-byte exception does not apply: this code places new branches and an absolute-load replay. Availability of established full assembler/decoder libraries is not evidence that exhaustive profile validation ran. ISA_PROFILE_EXHAUSTIVE_VALIDATION_NOT_ESTABLISHED is therefore a real unmet prerequisite. No claim of complete ISA validation or integration readiness is made. The bounded host interpreter is explicitly not an ISA implementation. Output must remain experimental and unselected unless this gate is satisfied under the applicable conventions. The latest user fallback to a shared phrase can avoid this new-code adoption path; that product choice belongs to the parent/user.

## Remaining gates

1. Matching128x64 atlas/native-height integration and review of the actual loader/sampler path, seams/filtering and native reconstruction.
2. Cumulative source-first ISO integration with the approved matching artwork, followed by independent artifact verification. This isolated component does not change current selection.
3. Coordinated runtime on an identified clean baseline: both zero/nonzero award branches, ordinary-energy mini-series, transitions between enum3 and other feedback, visual/readability and regressions, loader acceptance.
4. Human presentation/deployment approval. No release or full localization completion claim.

No action was denied, pending execution, or left with an uncertain execution outcome. The remaining items are deliberate integration, runtime and approval gates.

