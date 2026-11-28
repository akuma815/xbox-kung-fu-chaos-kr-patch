# Diagnostic interface support, plan only

## Result

The installed xemu binary contains GDB remote-stub, QMP, HMP, bounded memory-dump, and trace-control implementation/help strings. A debugger-enabled build is not obviously missing. However, no live interface has been queried, and no endpoint is known to be enabled. A complete noninterfering diagnostic session is not ready to run.

The actual inspected file is H:\xemu-win-release\xemu.exe, size 22,258,780 bytes, PE machine 0x8664, FileVersion 0.8.136. SHA256: 7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7. Embedded commit: fc24584ce88f0915ad7f04775bb7712c2e3f49ee. This agrees with the exact source version cited by existing project research.

Only this executable, existing project reports/launch metadata, PATH discovery and Python library metadata were inspected. No HDD/EEPROM contents, BIOS contents, active configuration, process state, UI, sockets or debugger session were read or changed. No xemu executable, including --help, was launched. Existing launch.json was used only to locate the installed executable, not to adopt its old PID or settings as current.

## Compiled capabilities and evidence strength

- GDB remote stub: executable help at file offset 0xEA9348 documents -gdb dev. Offset 0xEA9418 documents -s as shorthand for -gdb tcp::1234. Offset 0xEA91F8 documents -S to freeze the CPU at startup. Compiled strings name breakpoint hits, watchpoint hits, CPU stepping, qXfer:features, and qemu.sstep. This is strong static evidence of a compiled stub, not confirmation of negotiated register layout, breakpoint types, remote protocol compatibility or a listening endpoint.
- QMP: -qmp dev help at 0xEA9078, qmp_capabilities negotiation text, query-commands, query-qmp-schema and human-monitor-command names are present. These support planning runtime schema discovery instead of assuming a specific QEMU command version.
- HMP: -monitor dev and -mon mode=readline|control help is present. The register command description explicitly says CPU/vCPU, and memory commands distinguish virtual and physical memory. HMP can be bridged through the compiled human-monitor-command QMP command if that command is exposed by the actual session.
- Bounded dumps: memsave and pmemsave have embedded help for addr size file; the former is virtual, the latter physical. These create files and are not passive metadata operations. Prefer bounded register/memory reads over guest-wide dumps, and select a newly authorized output directory.
- Whole guest dumps: dump-guest-memory and query-dump-guest-memory-capability strings exist. Their presence does not establish Xbox guest OS support for every paging/format option. Full dumps are unnecessary for this question and may capture unrelated private guest state.
- Trace/logging: embedded CLI syntax includes -trace [[enable=]<pattern>][,events=<file>][,file=<file>], -d item1,..., -D logfile and -dfilter range,... . QMP trace-event-get-state/set-state names and HMP trace-events help also exist. These are emulator event/log facilities, not proof of game-function-specific tracing. No trace event matching a particular Kung Fu Chaos call is established. Broad instruction/CPU logging can be expensive and may perturb timing.

The evidence JSON records exact executable offsets and complete relevant help strings. Strings can prove included implementation/documentation, but not that a feature is registered, enabled, permitted or successful at runtime. No static-string finding is labeled a successful live test.

## Critical guest-thread distinction

QEMU GDB and HMP CPU/thread reporting describe emulator CPUs or vCPUs unless guest-aware support is independently established. They must not be used as Xbox guest thread identity. A single-vCPU Xbox can still schedule multiple guest threads. Host xemu thread identity is also not the guest thread identity.

For the planned acquisition observation, preserved EBP/EBX and exact caller return addresses can identify the audited invocation. They do not prove absence of other guest threads or reentrant callbacks. Guest-thread identification needs a separately verified Xbox scheduler/current-thread mechanism or an explicit limitation in the conclusion. Do not invent FS offsets or treat one observed non-overlapping run as universal concurrency proof.

## Existing clients

PATH discovery found Python at C:\Users\akuma\AppData\Local\Programs\Python\Python312\python.exe. Standard socket, json and struct modules are present. No gdb.exe, gdb-multiarch.exe, lldb.exe, cdb.exe, windbg.exe, ncat.exe, nc.exe or socat.exe was found on PATH. This is not a complete filesystem inventory and does not claim those clients are absent everywhere.

Seven standard locations were also checked without launching anything: MSYS64 mingw64/ucrt64/usr gdb, MinGW gdb, Windows Kits 10 x64 cdb/windbg, and LLVM lldb. None of those exact files was present. Existing .py/.ps1 files under project work, workspace and tests below 1 MB were searched for QMP negotiation, HMP bridging and GDB remote helper terms; no matching existing helper was found, excluding this new inventory. This remains a scoped search, not a complete inventory of every installed client or script.

An ordinary bounded QMP client could be written using existing Python modules without installing software. No such client was written, connected or tested here. Python availability does not supply a reliable GDB/RSP debugger automatically: packet framing, negotiation, asynchronous stops, register descriptions, memory access and error handling would need a separate reviewed implementation or an explicitly located compatible client. Do not substitute an improvised debugger for this missing verification.

## Future syntax discovery, not execution instructions

The binary itself establishes -gdb dev, -qmp dev, -monitor dev and -S syntax. It does not establish a safe process configuration or justify changing the current instance. In particular, do not use the default -s endpoint as a security policy: any future endpoint must be explicitly restricted to an approved local transport/address. No launch command is supplied.

After a separately approved session and transport exist, the QMP negotiation/query sequence would be greeting validation, qmp_capabilities, query-commands and query-qmp-schema. For example, the protocol request {"execute":"query-commands"} is a discovery query, not proof the current instance supports any particular memory operation. Review the returned schema before building memsave or human-monitor-command requests. Do not issue stop/cont, breakpoint, memory-write, reset or input commands as part of capability discovery.

The HMP embedded register syntax offers optional all/vCPU selection. The dump help gives memsave addr size file and pmemsave addr size file. Virtual addresses from 009 must not be passed to pmemsave without a verified translation. CPU register and virtual-memory reads need a consistent stopped or otherwise justified snapshot to support exact stack claims; pausing/stepping changes execution timing even if game data is not deliberately modified. Breakpoint intervention is not yet classified: the stub may implement breakpoints through host translation-block instrumentation rather than inserting guest INT3 bytes. Neither Z0/Z1 handling nor hardware breakpoint behavior has been verified for this binary. Do not claim either guest-byte mutation or a mutation-free hardware path from command names alone.

## Noninterference remains unproven

Existing docs/isolated_runtime_feasibility_001.md explains that xemu uses a real SDL/OpenGL UI, that -display none is not a verified headless route, and that inactive-desktop graphics, input, audio, errors and GPU contention are not fully isolated. Its QMP screendump source analysis also warns that the normal display surface may differ from the accelerated NV2A frame. GDB/QMP presence does not solve those isolation problems or authorize bypassing the user's restrictions.

No active configuration or original/active HDD or EEPROM was read or copied. A future isolated session would need explicitly approved independent inputs and paths. This plan does not assume permission to prepare them, restart xemu, attach a debugger, enable a port, or interact with the user's desktop.

## Configuration and independent-storage gate

The installed binary contains the exact -config_path option and xemu.toml filename, plus eeprom_path and hdd_path settings names. Existing source research pins config save opening its selected file with wb. A separate explicit configuration path is therefore a documented planning mechanism, not a guarantee that every resource/cache/log path becomes private. No active config was opened. Generic XDG_CONFIG_HOME strings are present in bundled libraries, but that does not prove they override xemu's Windows portable configuration behavior. No XEMU_ environment override was established. Do not rely on an unverified environment variable for isolation.

EEPROM-related binary strings include Failed to generate EEPROM file, Failed to open EEPROM file, and the 256-byte size error. These show a generation/error path exists; they do not establish its exact trigger, generated contents, safe destination, pairing with an HDD, or suitability for this game. HDD-related help/error strings establish an image-file input and failure to open it, not automatic creation of a formatted bootable Xbox HDD. The -snapshot help says writes go to temporary files rather than the disk image, but does not independently isolate EEPROM/config or make concurrent use of a changing base safe.

No independent, safe diagnostic HDD plus EEPROM pair has been established in this task. This is a hard preparation gate. Do not clone or open the original/active pair, assume a blank raw file will boot, or rely on EEPROM auto-generation to resolve pairing. The plan must remain blocked until an explicitly authorized independent input pair and its configuration/output destinations are specified. Static strings alone cannot certify this behavior, and no runtime probe was attempted.

## Smallest next decision

Decide whether to authorize a separately configured diagnostic session at all. If not, stop at the frozen static plan. If yes, the first technical gate is a bounded, local-only interface handshake and runtime schema/register-description discovery using an explicitly located or reviewed client, before selecting breakpoints or requesting guest dumps. This distinguishes compiled support from usable diagnostics with minimal scope.

Only after that gate can the 009 EN-load/frame-owner observation be concretely specified. The missing facts are usable transport/client, actual command/register support, safe session ownership and a valid interpretation of guest-thread/reentry evidence. These are not resolved by installing a debugger without permission, enabling a port on the current process, or adding more host graph tests.

## Reproduction

Run python -B work/ending_diagnostic_plan_001/inspect_capabilities.py --check. It performs static file reads and PATH/module discovery only. It does not launch xemu or open a network connection. A changed PATH or executable is expected to invalidate its exact evidence comparison.

Evidence SHA256: 9be306cc28899870d9eee0e988694f22490a570d8d56c36cbb8e9731784be484.

Existing source references, not freshly fetched in this pass:
- https://xemu.app/docs/cli/
- https://github.com/xemu-project/xemu/tree/fc24584ce88f0915ad7f04775bb7712c2e3f49ee
- The exact source links and isolation limits recorded in docs/isolated_runtime_feasibility_001.md.
