# EN font acquisition observer 001

File-only implementation, 2026-11-10. No emulator launch, process access, socket,
UI, input/audio, saved HDD, EEPROM, user configuration, activation marker, product
ISO write, or modification of prior packages occurred. Fake channel tests contain
invented bytes only. No observed EN acquisition exists yet.

## Deliverable and next experiment

`probe.py` is a finite byte-level RSP controller, not a decoder-only manifest or a
generic debugger. It accepts one already-negotiated stopped byte channel at the
same fresh-instance entry boundary used by 003. It performs fixed event traps,
bounded memory reads, source-checked single-instruction rearming and dictionary
completion checks. There is no live transport, launcher, activation switch or CLI.
It cannot grant authorization or attest process ownership. Results explicitly say
UNATTESTED even when the synthetic sequence succeeds.

The smallest proposed trial is one genuine `global_en.group` / descriptor
hash 0x5EF60DA1, sector 2, type 4, preconstruction length 3607720, containing newly
returned `fe_font_simple` and its primary native texture metadata, followed by
successful completion of that dictionary invocation. It stops there. A render,
CPU drain, GPU completion or natural Release is NOT a prerequisite for this
narrow acquisition claim and is NOT established by it. None is forced.

## Preconditions still requiring separate integration and review

- Fresh exclusive owned Xbox/TCG instance, explicit `-accel tcg -S`, immutable
  017 image/executable pins and isolated disposable storage under a newly reviewed
  lifecycle. Do not reuse any consumed instance or previous approval.
- Same-channel discovery and all seven entry code reads (96 bytes) from003, exact
  negotiated50-register/344-byte XML, and acknowledged entry trap removal must
  already have succeeded. Code003 is preserved, not edited. Its run currently
  closes its channel, so it cannot simply be called and followed by this module.
  A new isolated owner integration must explicitly compose these stages without
  losing the channel or weakening003 gates. This integration does not exist yet.
- Validate PACKAGE_FREEZE.json and input_pins.json before composing any future
  runtime. No raw boolean can substitute for source/ownership evidence. The
  current module rechecks entry EIP and both event instruction sequences but does
  not independently re-prove the full prior lifecycle and96-byte identity stage.
- Owner absolute deadline remains launch+90 seconds, as003; startup readiness
  remains15 seconds. This protocol gets at most65 seconds and never beyond the
  owner's deadline minus10 seconds. Channel close is at most2 seconds; owned
  handle cleanup must use the remaining8 seconds. A timeout is unresolved, not
  permission to reconnect, extend, replay, interrupt or relaunch.
- One separately coordinated and authorized trial, with review of the practical
  source-based memory argument below. No runtime authorization is supplied here.

## Source-proven read sequence

`input_pins.json` pins existing code/listings and the source worker's new exact
actual017 XBE evidence. No guessed RAM address band or allocator oracle is used.

1. At reader0x1F5592, P=ESP before ADD ESP,12. Read P+0x2C=>0x1947E9,
   P+0x68=>0x17520A, P+4=>P+0x20 before other caller fields. Compare [P] to EDI,
   retain P+8 chunk scalar. Before any wrapper read, exact EAX=1 permits the
   active-job count/alignment and16-byte EN name prefilter described in step3.
   Other groups are rejected without reading their output/wrapper. Once a font
   is selected, later reader hits must match its saved invocation and do not
   repeat that job prefilter. Exact EAX=1 and the current dispatch
   [0x393730]=0x207220 permit reading output [P+0x20]. EAX0 never reads it.
2. Native reader0x20740E invokes wrapper_create; success writes the output at
   0x20748B, sets EAX1 at0x207490, restores preserved registers and returns.
   No destruction occurs in that tail. The same-stop new wrapper reads are
   raster+0, dictionary+4=0, refcount+0x54=1 and exact15-byte name at+0x10.
   wrapper_create0x1EFF27..42 initializes these fields. The independently checked
   setter0x1EFF80 passes a32-byte field to its copy callback; its length and final
   NUL handling confirm this15-byte bounded name extent. Callback implementation
   semantics are not independently claimed; exact observed bytes remain required.
3. Source active dispatcher0x175118..0x175205 establishes EBP as job cursor,
   [EBP] as group, signed WORD[EBP+C] as index, group+220 as count,
   group+224 as descriptor base, and EBX=base+index*1C before the same live call.
   This is the provenance for this active item, not a claim about arbitrary
   historical pointers. Job initializer0x1944B0 clears0xFC0 DWORDs from0x382480:
   16128 bytes, exactly192*0x54 slots. Require count1..192, aligned EBP cursor and
   in-count index. Job creator0x194557..0x19457B and alternate0x1945B5..0x1945DB
   copy its formatted name into job base; read only16 bytes EBP-0x40 for exact
   `global_en.group` plus NUL. Group/descriptor equality, signed index and field
   checks follow, with overflow checks. Descriptor+0x10 is never read early.
4. Only after exact EN/name/descriptor selection, extend the same-stop fresh
   construction observation to the raster's width/height/depth at+C/+10/+14,
   requiring512/2048/32. Registered extension offset0x393670 is source-used by
   native_reader0x207321 and compressed_raster_allocate0x1F2540. Registration
   0x1F147B reserves0x18 bytes. Signed-negative offsets and addition wrap fail.
   Read extension+11 format byte15, extension+14 mip count1, and extension+0 primary pointer. The latter
   is written at0x1F2582 with the successful0x2BAA10 allocation result.
5. The native allocator0x2BAA61..0x2BAAC0 allocates0x14 bytes and initializes
   its five DWORDs, freeing only on its failure path. For this source-connected
   fresh primary, read only header+0, raw DWORD+8, format+C and size+10. Never read
   native+4 backing/texel pointer or pixels. DWORD+8 is not claimed as a serial
   or generation identifier. Require regular type bits0x40000 and
   low16 reference count1..65534. Format/size are explicitly RAW metadata, not a
   fabricated native shape decoder. Secondary topology and native mip decoding
   are not established by this minimal primary-acquisition trace. The mip count
   is validated from the raster extension, not decoded from native format bits.
6. At dictionary0x1947E9, C=P+0x30, same EBX/EBP, [C+38]=0x17520A and
   EAX equals saved dictionary ESI and is nonzero. The descriptor store happens
   later at0x1947EF. No saved wrapper/raster/native is dereferenced here or after
   failed dictionary return. Completion is a source-correlated invocation result,
   not a cryptographic texel identity, guest-thread or long-term lifetime proof.

These are practical ordinary-data arguments under the unchanged known-game
model, separate from a literal observed page map. The source worker's report
explains why RSP m can access MMIO generally and why arbitrary numeric pointers
are insufficient. No mapping query is claimed. The new-object and active caller
provenance is the scoped basis for these fields. If stronger mapping proof is
required in review, stop integration and implement the separately documented
strict qRcmd mapping parser; this package deliberately has no arbitrary qRcmd.

## Control, texture loops and bounds

TCG traps are host-list Z1 entries, not guest code patches. Source commit
fc24584ce88f0915ad7f04775bb7712c2e3f49ee: gdbstub/gdbstub.c1355..1363
implements plain `s` as cpu_single_step plus gdb_continue. Addressed forms can
change PC and are forbidden. Query qqemu.sstep at1564..1568 must return0x7;
there is no setter. The default flags at75..77 are enable/noirq/notimer, masked
by supported flags. accel/tcg/cpu-exec.c321..332 explains stepping overrides
breakpoint matching;852..855 masks external interrupts. The round-robin runner
tcg-accel-ops-rr.c276 inhibits timers while stepping; gdbstub/system.c216 disables
single-step at a reported stop.

Every reader hit is covered. Before progress, reread exact83c40c, remove only
the owned reader trap with OK, send one plain s, require natural exact T05 shape,
same vCPU token, EIP1F5595, ESP=P+12 and unchanged EAX/EBX/EBP/ESI/EDI, then
reinsert reader trap with OK. The instruction is a non-branch stack adjustment;
the verified post-step and flags narrowly scope this rearm interval. This is not
natural timing or a general concurrency proof. Unrecognized/interrupted/wrong
step ends the attempt without rearm or recovery. VCPU token is never guest-thread
identity. Known source dictionary loops legitimately produce multiple textures
with the same P/ESI/EDI/EBX/EBP. Keep the selected font through later different
names, preserve every reader/step event and reject duplicate font/changed
invocation. Selected native-reader failure is terminal, not a retry opportunity.

Dictionary trap is armed only after selection, before stepping that reader. At
successful dictionary return, both owned traps are removed with OK and event code
bytes are checked. On ANY uncertain Z/z/c/s, no further removal/resume/retry is
attempted; the ledger retains uncertainty and external owned cleanup is required.
No ?, D, writes, raw interrupt, addressed continue/step or monitor commands exist.

Limits:64 reader candidates,130 stop/step events (normal maximum129),512 guest
bytes per event,16384 guest bytes overall,262144 inbound wire bytes,4096 bytes per
response. Full g packets are transient; only seven required scalars persist.
All command attempts and trap transitions are retained; failed/rejected candidate
names are not retained. Byte receive prechecks its inbound cap. These counts are
not whole bidirectional traffic. Final results preserve unknown native shape,
guest thread, render/drain/release and natural A/V timing.

## Tests and interpretation

Run `python -B -m unittest -v test_probe.py` here. Twenty-two test methods include
many fault-matrix subcases: font first/middle/last, multiple textures, exact XML,
partial sends, failed reader/output suppression, guarded sparse stack rejection,
native field mismatches/no texel reads, dictionary mismatch/failure, control NACK,
missing ACK/checksum/timeout/send uncertainty, wrong/interrupted step, duplicate
font, clock/deadline failure, close uncertainty and budgets. Independent reviewer
tests live in ../en_resource_probe_review_001 and must be rerun against the final
freeze. Tests are evidence of controller behavior, not of real EN acquisition.
