# xemu RSP static contract 001

## Decision and limits

The pinned installed xemu contains the exact official i386-32bit.xml feature. Its pinned source constructs target.xml using a DOCTYPE and xi:include, rather than inline registers. Frozen client002 must reject this expected shape. Its fixture passes remain valid within their original offline scope; they do not establish xemu compatibility.

Three live-semantics hazards also change the next design: opening the RSP transport pauses the VM; `?` returns synthetic T05 and removes breakpoints; `D` removes breakpoints and can resume execution. Discovery cannot be called noninterfering merely because no explicit pause packet is sent.

This is a bounded static/source pass, not a captured negotiation. No xemu executable was launched, endpoint connected, process/UI queried, BIOS/HDD/EEPROM/config opened, software installed, game asset read/transferred/modified, or cloud bundle requested. All new files are in this independent directory. The two preceding frozen packages were verified unchanged before and after inspection.

## Identity and provenance

- Host shell identified DESKTOP-43R97KL. Inspected executable: H:\xemu-win-release\xemu.exe.
- Size: 22,258,780 bytes. PE machine 0x8664 describes the host executable, not guest register width. Windows FileVersion: 0.8.136.
- SHA256: 7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7.
- Embedded commit: fc24584ce88f0915ad7f04775bb7712c2e3f49ee, at three recorded byte offsets. Identity was checked before interpreting binary bytes.
- Eight official public source files were retrieved from raw.githubusercontent.com/xemu-project/xemu at that exact commit, not from an unpinned branch. Full files, upstream copyright notices, URLs, byte counts and SHA256 values are preserved in official_source and source_retrieval.json. One obsolete root gdbstub.c path returned 404; the actual gdbstub/gdbstub.c was already successfully retrieved. No authentication or restriction bypass occurred.
- The 7,372-byte XML beginning at executable offset 0xEE92A8 exactly matches pinned official gdb-xml/i386-32bit.xml, SHA256 79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a. The independently extracted copy is embedded_i386-32bit.xml.

Full byte offsets, map and comparison results are in static_evidence.json. String evidence alone is not treated as a successful negotiated response or complete control-flow proof of the executable.

## Source-derived expected description

gdbstub/gdbstub.c 354–409 constructs a per-process document with an XML declaration, exact `<!DOCTYPE target SYSTEM "gdb-target.dtd">`, `<target>`, architecture callback, then `<xi:include href="..."/>` for every registered feature. It does not put an xmlns binding on the target root. Annex reads return registered feature XML, not arbitrary host files.

For the source's 32-bit system-emulation path, the illustrative document is:

```xml
<?xml version="1.0"?><!DOCTYPE target SYSTEM "gdb-target.dtd"><target><architecture>i386</architecture><xi:include href="i386-32bit.xml"/></target>
```

This literal is source-derived, not observed from a socket. target/i386/cpu.c 7805–7812 and 10163–10168 select i386 and i386-32bit.xml when TARGET_X86_64 is not defined. configs/targets/i386-softmmu.mak selects TARGET_ARCH=i386, TARGET_LONG_BITS=32 and the same XML. gdbstub/gdbstub.c 583–600 registers the core feature. The only additional feature registration in target/i386/gdbstub.c is guarded by CONFIG_LINUX_USER; this Xbox system-emulation path does not justify requesting the Linux-user annex.

The pinned i386-32bit.xml contains one active feature, org.gnu.gdb.i386.core, with comments, a DOCTYPE, flag/vector/union type declarations and register declarations. A commented-out second feature marker is not a real feature. There are no nested includes. For the next bounded parser, the only source-established annex allowlist entry is i386-32bit.xml. Unknown annexes or nested includes should fail closed for separate review, rather than being fetched by URL/path or added automatically.

Never fetch gdb-target.dtd or resolve external entities. Any future parser adjustment should recognize only the reviewed inert DOCTYPE form, the exact known unbound xi include convention, and the whitelisted annex name. Preserve resource/byte/chunk bounds and the distinction between XML type declarations, comments and real registers. Do not enable general XML XInclude resolution or network/file entity handling.

## Register layout

The embedded/source document has 50 sequential registers totaling 344 bytes (688 hexadecimal characters) if this feature is the selected full g response map. The JSON records every name, ordinal, bit width and byte offset. Important groups:

| Ordinals | Registers | Width each | Byte offsets |
|---|---|---|---|
|0–9|eax, ecx, edx, ebx, esp, ebp, esi, edi, eip, eflags|32|0–36, stride4|
|10–15|cs, ss, ds, es, fs, gs|32|40–60, stride4|
|16–18|fs_base, gs_base, k_gs_base|32|64,68,72|
|19–24|cr0, cr2, cr3, cr4, cr8, efer|32|76–96, stride4|
|25–32|st0–st7|80|100–170, stride10|
|33–40|fctrl, fstat, ftag, fiseg, fioff, foseg, fooff, fop|32|180–208, stride4|
|41–48|xmm0–xmm7|128|212–324, stride16|
|49|mxcsr|32|340|

In particular EBX is ordinal 3 at byte 12, ESP ordinal 4 at byte 16, EBP ordinal 5 at byte 20, and EIP ordinal 8 at byte 32. Do not use x86-64 ordering or an older generic i386 41-register layout. Ordinals after eax use implicit sequential numbering; commented-out segment cache registers must not count.

target/i386/gdbstub.c 32–240 defines the corresponding order/read widths. The 32-bit path returns 4-byte general, IP, flags, segment/base/control values, 10-byte x87 values and 16-byte XMM values. include/gdbstub/helpers.h 46–54 serializes the 32-bit value in guest byte order, little-endian for this i386 target. Some exported registers are synthetic zeros on this path, including k_gs_base and several x87 metadata fields; their presence does not establish additional live guest facts. gdbstub/gdbstub.c 1335–1352 concatenates the selected core register reads. No actual register packet was obtained.

## qSupported and qXfer constraints

- gdbstub/internals.h 34 defines MAX_PACKET_LENGTH 131104, hexadecimal 20020. gdbstub/gdbstub.c 1672–1717 formats PacketSize from it, advertises qXfer:features:read+ when the CPU has a core description, and appends vContSupported+ and multiprocess+. Reverse support depends on replay state; further flags may be registered. This is not a claim that one exact complete reply was observed.
- Client002's local 4096-byte cap can remain below the advertised limit. Do not expand all budgets merely because the stub advertises a large packet.
- The same handler sets the session's multiprocess formatting only if the client advertises multiprocess+. Keep client-advertised capabilities intentional. Stub advertisement alone does not prove a guest process/thread mapping.
- qXfer handler 1719–1766 accepts ANNEX:OFFSET,LENGTH, caps a reply's source bytes at (MAX_PACKET_LENGTH-5)/2, returns m for continuation and l for the final chunk, and escapes RSP binary data. At end-of-document an l with zero bytes is valid; beyond its length is an error. Unknown annex gives E00; missing description can give an empty unsupported response. Offset progression must count decoded document bytes, not wire-escaped bytes or the m/l marker.
- Relevant target and annex retrieval must be fully bounded and completed before interpreting a g response. Actual capabilities, XML bytes, chunk sequencing and returned register length still need one authorized observation.

## Critical session side effects

1. gdbstub/system.c 85–101: CHR_EVENT_OPENED selects the first attached CPU and calls vm_stop(RUN_STATE_PAUSED). Even discovery-only attachment is a pause/timing intervention. It needs explicit ownership of a fresh disposable session and a cleanup plan. It must not target an unrelated current process.
2. gdbstub/gdbstub.c 2041–2055: `?` sends T05 with a CPU/thread token and then calls gdb_breakpoint_remove_all. It is not a passive historical stop-reason query. Do not use frozen client002 read_stop retry/polling assumptions on a live instrumented target. The safest narrowed successor omits outgoing `?` until an explicitly reviewed initial-session policy exists.
3. gdbstub/gdbstub.c 1010–1047: `D` removes process breakpoints and continues when the last attached process is detached. It is not neutral socket cleanup. Do not add implicit D on error or disconnect.
4. gdbstub/system.c 52–59 numbers vCPUs, not Xbox scheduler threads. qC also selects the first CPU of the current process, as documented by gdbstub/gdbstub.c 1571–1585. No guest-thread identity follows from these tokens.
5. Before later memory interpretation, source system.c 450–468 and 490–509 exposes a physical-memory mode. A fresh process starts its static mode at 0, but a reused session must not be assumed virtual. The read-only qqemu.PhyMemMode query can establish 0 before any approved virtual reads; a setter is unnecessary and outside discovery scope. Client002 has no such query. No memory mode was queried here.

These findings are limited to exact-source behavior plus correlated binary evidence, not an exhaustive compiled-code/accelerator audit. No breakpoint implementation claim is made.

## Smallest real observation still needed

Only after an approved isolated session, disposable input/storage provenance, explicit local transport, reviewed client and attach-pause/cleanup ownership exist:

1. Preserve actual acknowledgement/framing behavior and qSupported response with conservative caps.
2. Read target.xml in bounded qXfer chunks. Preserve raw bytes. If the reviewed i386-32bit.xml include appears, retrieve that annex through the same RSP connection with a separate bounded byte/chunk budget. Reject a changed architecture, unknown/nested include, unexpected declaration or inconsistent map rather than substituting this static fixture.
3. Validate the actual assembled schema and, only within an approved consistent stopped snapshot, the expected register response length. Log vCPU tokens only as opaque emulator identifiers. Do not infer original stop cause from initial T05.
4. If a later stage will read game virtual memory, verify address-mode 0 first and keep all game-image identity/address observations separate from interface discovery. No memory read is necessary merely to settle the XML compatibility question.
5. Stop at the first unsupported shape or budget/error condition. No breakpoint insertion, resume, interrupt, game memory dump, QMP command forwarding or automatic detach belongs to XML discovery. A connection that paused execution must follow its preapproved owner cleanup policy, not invent one after failure.

For a separately approved QMP status/discovery route, retain its greeting/capability and query-commands/query-qmp-schema gate from plan 001. QMP is not required to resolve this RSP XML question and does not substitute for instruction-event capture.

## Reproduction and artifact status

Run `python -B -W error work/xemu_rsp_static_contract_001/inspect_static_contract.py --check` from the project root. This has no network/process/transport path. It checks 8 locally stored source hashes and 22 frozen-input hashes, rechecks the executable hash, extracts and compares XML, computes the 50-register map and exercises 3 invented in-memory rejection cases against the unchanged client002:

- Exact source-shaped target: DTD/declarations forbidden.
- Synthetic DOCTYPE removed only: invalid XML due to unbound xi prefix.
- Synthetic DOCTYPE removed and namespace binding added: external register includes unsupported.

These are explanatory synthetic mutations, not recommendations to modify source XML or claims of actual received replies. The report does not rerun or extend the 36 independent client002 fixtures. Passing this package means static evidence reproduced, not live compatibility, safe instrumentation, native game behavior or localization completion.

All URLs and exact source hashes are in source_retrieval.json. Primary source base: https://github.com/xemu-project/xemu/tree/fc24584ce88f0915ad7f04775bb7712c2e3f49ee .
