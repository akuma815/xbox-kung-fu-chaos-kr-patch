# Header relocation host model: structurally consistent, adoption blocked

## Outcome

The proposed insertion is representable without changing an old section VA or raw extent. The host-only model passes for both immutable source and actual009. It is **not a proved safe placement**. No game XBE/ISO or payload file was written. A temporary Python bytearray holds only the modeled header and is discarded.

Run `python work/video_subtitle_offline_harness_001/header_model.py --check`. It verifies source/current hashes, 41 object records, 52 relocation fields, all 15 original raw-section digests, exact metadata contents, section descriptor invariants, and exact inverse restoration. The section-table hash is intentionally different between source/009 due to the existing .text digest. Old raw sections are read-only and untouched. Proposed file0x37C000, VA0x3A3000, size0x2000, image size0x395000; flags0x07 remain an unadopted proposal. The synthetic zero-payload digest tests format arithmetic only, not machine code.

The graph covers fixed header, certificate extent (hash only; no certificate keys exported), old descriptors, 15 names, 14 unique shared page-refcount WORDs, eight library-version entries and kernel/XAPI aliases, debug strings including basename alias, logo, TLS directory with its virtual-only BSS index, preserved DOS/PE region, and two untyped metadata gaps. The actual DOS MZ begins at0xB80; NT PE signature is0xC70. Their complete region to header end remains exact. TLS start/end/callback addresses are zero, TLS index0x37B1AC belongs to .data virtual-only extent. No unsupported raw read is made for BSS.

Each old name/head/tail-refcount pointer plus seven fixed-header pointers is increased by0x38. All old sharing relationships and WORD contents remain exact. Moved metadata ends0xAEE. The experiment places a six-byte name at0xAF0 and separate WORDs at0xAF6/0xAF8 only inside its hypothetical bytearray. These bytes are not adopted free space. New-page initial/refcount semantics are not certified by retaining zero WORDs. Old refcount relationships are proved; new loader behavior is not.

## Exact remaining reference gate

`header_evidence.json` enumerates every unaligned uint32 whose numeric value lies in0x106B4..0x10B7F, for both source and009. There are52 declared pointer fields and499 unclassified numeric matches. File0x494 is separately identified as D3D raw size0x10880, not a pointer, and is deliberately not relocated. A numeric match is not automatically a reference.

The additional reproducible `header_operand_audit.py --check` performs a linear-sweep Capstone operand audit of executable-flagged raw sections. It finds no immediate or base-free absolute memory operand to this interval. Its sole matching operand is `mov cl, byte ptr [ebx + 0x10b18]` atVA0x25C802 (DSOUND; surrounding bytes appear data-like). That displacement does not resolve to0x10B18 without knowing EBX, and linear sweep is not a verified function graph. It is left unresolved rather than rewritten or called a proven consumer. The13 raw numeric candidates into residual0x10AEE..0x10B7F remain enumerated. Indirect header-base accesses, computed references, and untyped gap ownership have not been excluded. This bounded audit therefore does not meet full reference completeness. No padding is adopted from zero bytes alone.

## Actual target loader, not a substitute emulator

The local target documented by `docs/background_runtime_2026-11-07.md` is xemu0.8.136, commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee. `work/cloud_runtime_input_plan_003/REPORT.md` identifies the BIOS file as H:\xemu-win-release\bios_retail_4627.bin and already states its name does not establish modification/debug policy. This assignment did not access or change that BIOS.

Primary source read on2026-11-08:
- https://raw.githubusercontent.com/xemu-project/xemu/v0.8.136/xemu-xbe.c
- https://raw.githubusercontent.com/xemu-project/xemu/v0.8.136/xemu-xbe.h
- https://xemu.app/docs/required-files/

xemu-xbe.c is a reader of already mapped guest memory, not an XBE loader. Its `xemu_get_xbe_info` checks guest mapping, magic, a header-size cap of eight target pages, and the certificate's upper bound. The unchanged0x1000 header and unchanged certificate satisfy those specific inspection bounds only. They cannot prove loading a16th section, flags0x07, page sharing/protection or signature policy. The official required-files documentation confirms BIOS dependence. Actual executable loading and verification run in the guest BIOS/kernel. No verified public primary source for this exact configured BIOS's loader was established. Cxbx behavior would not prove this BIOS accepts it, so no equivalent-parser search was used to manufacture a pass.

The original256-byte RSA signature is retained, never regenerated. Changed section-count, image-size, metadata pointers and descriptors invalidate its original authenticated relationship. Existing009 already changes its .text digest; that is not proof that arbitrary new section/header changes are accepted. SizeOfHeaders remains0x1000; SizeOfImageHeader0x180 is fixed-header structure length, not permission to ignore signatures or a proven signed-length bound. The exact target loader's authenticated span and permitted unsigned/modified-header behavior are **unverified**, as are new-section page counter initialization and memory protection semantics.

## Stop and smaller diagnostic

Status: STRUCTURAL_MODEL_PASS_ADOPTION_BLOCKED. The exact blocked action is adoption/emission of a new loadable preload section and relocated header for the configured guest BIOS, because both loader acceptance and exhaustive metadata/residual consumer exclusion are unsupported. No action was denied or partially executed. Continue CPU/lifecycle/timer host diagnostics only. Even a lifecycle-only game hook requires independently accepted executable placement; removing text draw does not fix this loader gate. Do not emit a game artifact from this model or relabel it as runtime-only uncertainty.
