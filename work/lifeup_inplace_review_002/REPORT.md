# LIFE UP in-place independent review 002

## Result

The six-byte overflow is removable without dropping any saved register or weakening the original decision semantics. Candidate A assembles to exactly **102 bytes** in the original owned interval [198B03,198B69): producer59 + V writer13 + common-draw wrapper30. The additional five-byte draw call replaces exactly [131325,13132A), not additional storage. Nothing is installed. Fit and local ABI correctness are established; final supported-state entry/writer assessment is recorded below.

Two concrete alternatives only were considered. A is the exact-fill candidate. B uses the same logic but loads EDX=3F800000 directly in the wrapper instead of loading ECX then copying it, saving another2 bytes (100 total). B is not adopted or padded. No further cave, instruction-golf, or boundary expansion search occurred.

## What removes six bytes

1. Producer `push 0; pop eax` is3 bytes instead of `mov eax,0`5 bytes. PUSH/POP preserve the actual decision TEST flags used by the following JE. It does not introduce an XOR flag clobber. It uses only the existing scratch stack and does not change net ESP.
2. Draw wrapper `mov ebx,ecx` is2 bytes instead of loading owner+10 then sprite+50 (6 bytes). Source13128F already establishes ECX=geometry. Independent Capstone registers-access checks find no ECX definition or control transfer until131325. ECX is still live: source13132A stores Z to [ECX+8]. PUSHAD saves it and POPAD restores it. This is reuse of an established live pointer, not an assumption that a temporary is dead.

All formerly saved GPRs remain saved. No U store, new field, new section, unexplained padding, x87/SSE instruction, rule reread, resource binding change, or gameplay shortcut is used.

## Exact layout and branches

- [198B03,198B3E): producer59.
- [198B3E,198B4B): V writer13.
- [198B4B,198B69): draw wrapper30.
- [131325,13132A): CALL198B4B replaces original `A110DA3800`.

All helper bytes replace known executed source instructions. Producer always branches around helper bodies. Writer and wrapper terminate with RET. There is no fallthrough into helpers.

Short JE198B2C→198B32 has displacement4; JE198B3A→198BA1 has displacement101; JMP198B3C→198B69 has displacement43; JE198B50→198B62 has displacement16. These are truly within signed8-bit range. Calls retain5-byte relative encodings. `disassembly.txt` and `evidence.json` contain assembled bytes, exact placement and complete independent gap-free disassembly. The old near-fit model already had short branches, so no fictitious branch-size saving is counted.

## State and semantic audit

Producer reads [rules+64] exactly once into AL. The first TEST controls atlas half selection. PUSHAD saves the original EAX including AL. Four integer V stores run; POPAD restores it; the second TEST uses the saved AL, not memory. Thus the actual effect branch remains latched even if settings later change. Zero→top, nonzero→bottom. Label placement in the atlas remains unadopted.

At the effect continuation ECX=3F800000 is genuinely live: energy clamp198B93 and life notification198BCE use it. EDI is the actor on both branches. EBX/EBP preserve caller ABI. EAX and EDX are overwritten before meaningful use on both paths, and ESI is eventually restored from the original stack, but the candidate nevertheless retains exact source GPR values at continuation. No risky savings rely on these dead values. Arithmetic flags at the branch come from the same TEST of identical AL; AF is undefined for TEST in both. Non-arithmetic flags are unchanged.

At the draw hook ECX and EDX are both live for13132A; ESI is live for131330. PUSHAD/POPAD preserves all of them plus every other GPR, then replays EAX=[38DA10]. The subsequent sequence MOV/MOV/MOV/MOV/MOV/INC/POP/POP/ADD/RET has no consumer of incoming arithmetic flags. ADD establishes arithmetic flags before return. New code introduces no FPU control/status/depth requirement.

Stack depths relative to original producer replacement entry S: selector reaches S-28; PUSHAD plus writer call reaches S-36. The new PUSH0/POP temporary also reaches S-36, not deeper. The draw CALL+PUSHAD+writer CALL reaches original draw ESP-40. These require a valid supported stack; abandoned stack slots are not preserved as persistent memory. No arbitrary memory-fault equivalence is claimed. Original dead dimension local slots S+8/S+C are not reproduced, as previously established.

V write order is [geometry+28,+64]=v0 and [+3C,+50]=v1. Top uses0/0.5; bottom0.5/1; nonenum3 common draw resets0/1. Every U field is untouched for arbitrary initial bit patterns. Enum3 draw retains the stored half and never reads rules. Scope applies to all actual nonzero rule-byte effects, including ordinary-energy mini-series, not merely a zero-only case.

## Independent host checks and frozen inputs

Fresh source SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635; current011 catalogued default.xbe extent SHA256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Source/current011 producer, selector, draw and setter slices match. Whole ISO was not rehashed.

`host_check.py` independently interprets the Capstone-decoded integer subset of the source and candidate, including the actual selector and concrete virtual pointer setters. It is not CPU emulation.6144 producer cases cover all256 flag bytes ×3 active samples ×8 previous enums;1024 draw cases cover8 enums ×128 unrelated register/geometry patterns. It compares all GPRs, net ESP, branch target, exact single rule read, owner fields, V results, and preservation of U/other geometry. All passed. Only ZF is modeled; other defined arithmetic flags are justified by the identical final TEST, or proven dead in draw. `liveness_check.py` independently verifies the pointer and flag-consumer assumptions.

No product XBE, ISO or atlas was emitted. Source/current011 and prior reports are read-only. No UI/playback/xemu/live HDD/EEPROM/upload/paused-title action occurred. This review is not product-patch approval or runtime/render proof. Atlas allocation/expanded-height loading, filtering/seams, rendered appearance, transitions and integrated reproducibility remain later gates.

## Independent entry and lifetime findings

`entry_audit/REPORT.md` closes the relevant producer compiler dispatch: constructor1982A3 installs vtable2DBD60; slot+54 at2DBDB4 targets198AD0; actual award dispatchA9185 calls that slot. The producer has no computed JMP/switch. Its sole raw relative candidate198AEC is inside the established MOV198AEB, not a branch. There are no absolute references into its replacement interval. Draw is directly reached from B26E7 and has no local computed JMP/switch.

A fresh additional draw-window scan finds one exact remaining data-reference classification obligation: DSOUND VA265984 contains little-endian00131325, exactly the hook start. Its surrounding dense audio-like data is not enough to dismiss it as coincidence. No actual CALL/JMP using it was found. The current audit does not establish the data consumer or a supported alternate-entry register contract. This is an unclassified address-valued word, NOT an observed unsafe branch and NOT proof the design cannot work. It blocks a complete reference gate until positively classified.

`writer_audit/REPORT.md` traces the actual sprite out through its only enumerated escape, the common-draw queue131336. Queue3A44B dispatch+08 resolves38A70; its helper slots resolve; submission391C0 sends geometry+18 as source to2BC850, whose REP MOVSD copies outward into GPU command storage. Those routines do not alter V. Constructor, pointer setters, alpha writes, age update and teardown are classified. No actual intervening V writer or bypass renderer was found. The bounded owner-return and sprite-publication chain is now explicit; the earlier generic adjusted-pointer/copy caveat must not be misrepresented as an observed unknown writer. The suspicious AA5DA+C08 indexed copy belongs to the separate camera/rumble-effects parser, not this owner. This supports full-height reset for the enumerated normal owner lifetime; it does not assert equivalence for arbitrary corrupted aliases or substituted vtables.

## Stop decision

Byte-budget blocker: **resolved**, with exact102-byte A and local state preservation. Concrete supported renderer/V-lifetime evidence: materially closed for the enumerated chain. Complete installation/reference gate: **not passed**, because the precise DSOUND data-reference candidate265984→131325 is still unclassified after the final bounded consumer search. No product patch should be emitted or described as safe merely because it fits. This bounded review stops on that specific evidence obligation, not on the old6-byte overflow or an unbounded arbitrary-memory proof requirement. No operation was denied or left uncertain.

